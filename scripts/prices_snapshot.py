"""Keep the downloaded prices (data/raw/) as a pinned, checkable snapshot.

data/raw/ is git-ignored (Yahoo's raw prices, tens of MB). So that every build of the
answer key can be repeated, the prices it was built from are packed into one tarball,
stored as a release asset on a private GitHub repo, and pinned by sha256 in the
committed file data/prices.lock.json:

  {"repo": "owner/name", "tag": "prices-<sha12>", "file": "prices-<sha12>.tar.gz",
   "sha256": "...", "bytes": N, "tickers": N, "through": "YYYY-MM-DD"}

The tarball is byte-for-byte reproducible (sorted names, zeroed times and owners), so the
same prices always give the same sha256 and the same tag.

  python3 scripts/prices_snapshot.py pull    # fetch the pinned snapshot into data/raw/
  python3 scripts/prices_snapshot.py pack    # pack data/raw/ and point the lock at it
  python3 scripts/prices_snapshot.py push    # upload the packed snapshot (gh release)
  python3 scripts/prices_snapshot.py status  # does data/raw/ match the lock?

pull and push use the `gh` CLI: locally your own login, in CI the PRICES_TOKEN secret
(a fine-grained token with Contents access to the prices repo: read for checks.yml,
read and write for monthly-refresh.yml). The repo is private because the files are
Yahoo's raw prices, which the page never ships (see docs/roadmap.md "License and data
terms"). pack takes only the tickers in config/categories.json (--all for every file). pull
overwrites the snapshot's files in data/raw/ and leaves other files there
alone (it lists them); start from an empty data/raw/ for an exact copy, as CI does.
--raw DIR and --lock FILE point at other places (used by the tests of this script).
"""
import argparse, gzip, hashlib, io, json, pathlib, re, shutil, subprocess, sys, tarfile, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_REPO = "akash-akpr/stockpile-prices"
NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.\-^=_]*\.json$")  # one ticker file, no folders
MAX_FILE = 64 << 20  # refuse a member over 64 MB


def raw_files(raw, only=None):
    """Ticker files in raw, sorted; with only (a set of tickers), just those."""
    return sorted(p for p in raw.glob("*.json") if p.is_file() and NAME.match(p.name) and (only is None or p.stem in only))


def config_tickers():
    """Every ticker in config/categories.json (letter categories reuse these)."""
    cats = json.loads((ROOT / "config/categories.json").read_text())
    return {c["ticker"] for cat in cats for c in cat.get("companies", [])}


def pack_bytes(raw, only=None):
    """A reproducible .tar.gz of the ticker files in raw (see raw_files)."""
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0, compresslevel=9) as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as tar:
            for p in raw_files(raw, only):
                data = p.read_bytes()
                ti = tarfile.TarInfo(p.name)
                ti.size, ti.mtime, ti.mode, ti.uid, ti.gid, ti.uname, ti.gname = len(data), 0, 0o644, 0, 0, "", ""
                tar.addfile(ti, io.BytesIO(data))
    return buf.getvalue()


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def read_lock(lock):
    return json.loads(lock.read_text()) if lock.exists() else {}


def through():
    """The last day any period needs (config/periods.json)."""
    try:
        return max(p["end"] for p in json.loads((ROOT / "config/periods.json").read_text()))
    except (OSError, ValueError, KeyError):
        return ""


def unpack(blob, raw):
    """Write the tarball's ticker files into raw. Returns the names written."""
    names = []
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tar:
        for m in tar.getmembers():
            if not m.isfile() or not NAME.match(m.name) or m.size > MAX_FILE:
                sys.exit(f"snapshot has an unexpected entry {m.name!r}; not unpacking")
        raw.mkdir(parents=True, exist_ok=True)
        for m in tar.getmembers():
            (raw / m.name).write_bytes(tar.extractfile(m).read())
            names.append(m.name)
    return names


def gh(*args, **kw):
    if not shutil.which("gh"):
        sys.exit("needs the GitHub CLI `gh` (https://cli.github.com), logged in with access to the prices repo")
    return subprocess.run(["gh", *args], **kw)


def cmd_pack(a):
    only = None if a.all else config_tickers()
    files = raw_files(a.raw, only)
    if not files:
        sys.exit(f"{a.raw} has no ticker files; run `make prices` or `make prices-pull` first")
    missing = sorted(only - {p.stem for p in files}) if only else []
    if missing:
        print(f"note: {len(missing)} tickers in the config have no file in {a.raw}: {' '.join(missing[:20])}")
    blob = pack_bytes(a.raw, only)
    h = sha256(blob)
    out = a.out or (ROOT / "data" / f"prices-{h[:12]}.tar.gz")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(blob)
    old = read_lock(a.lock)
    lock = {"repo": a.repo or old.get("repo") or DEFAULT_REPO, "tag": f"prices-{h[:12]}", "file": f"prices-{h[:12]}.tar.gz",
            "sha256": h, "bytes": len(blob), "tickers": len(files), "through": through()}
    a.lock.write_text(json.dumps(lock, indent=2) + "\n")
    same = " (unchanged)" if old.get("sha256") == h else ""
    print(f"packed {len(files)} tickers into {out} ({len(blob) / 1e6:.1f} MB), sha256 {h[:12]}{same}")
    print(f"wrote {a.lock}; run `python3 scripts/prices_snapshot.py push` to upload it")


def cmd_push(a):
    lock = read_lock(a.lock)
    if not lock:
        sys.exit(f"no {a.lock}; run pack first")
    f = a.out or (ROOT / "data" / lock["file"])
    if not f.exists() or sha256(f.read_bytes()) != lock["sha256"]:
        sys.exit(f"{f} is missing or doesn't match the lock; run pack first")
    if gh("release", "view", lock["tag"], "-R", lock["repo"], capture_output=True).returncode == 0:
        print(f"{lock['repo']} already has {lock['tag']}; nothing to upload")
        return
    notes = f"{lock['tickers']} tickers, prices through {lock['through']}. sha256 {lock['sha256']}"
    r = gh("release", "create", lock["tag"], str(f), "-R", lock["repo"], "--title", lock["tag"], "--notes", notes)
    if r.returncode:
        sys.exit(r.returncode)
    print(f"uploaded {lock['tag']} to {lock['repo']}; commit {a.lock.relative_to(ROOT) if a.lock.is_relative_to(ROOT) else a.lock}")


def cmd_pull(a):
    lock = read_lock(a.lock)
    if not lock:
        sys.exit(f"no {a.lock}: there is no pinned snapshot yet")
    marker = a.raw / ".snapshot"
    if marker.exists() and marker.read_text().strip() == lock["sha256"] and not a.force:
        print(f"{a.raw} already holds snapshot {lock['tag']}")
        return
    if a.file:
        blob = a.file.read_bytes()
    else:
        with tempfile.TemporaryDirectory() as tmp:
            r = gh("release", "download", lock["tag"], "-R", lock["repo"], "-p", lock["file"], "-D", tmp)
            if r.returncode:
                sys.exit(f"couldn't download {lock['tag']} from {lock['repo']}: is `gh` logged in with access to it?")
            blob = (pathlib.Path(tmp) / lock["file"]).read_bytes()
    if sha256(blob) != lock["sha256"]:
        sys.exit(f"snapshot doesn't match the lock's sha256 {lock['sha256'][:12]}; not unpacking")
    names = set(unpack(blob, a.raw))
    marker.write_text(lock["sha256"] + "\n")
    extra = [p.name for p in raw_files(a.raw) if p.name not in names]
    print(f"unpacked {len(names)} tickers from {lock['tag']} (prices through {lock.get('through', '?')}) into {a.raw}")
    if extra:
        print(f"note: {len(extra)} other files in {a.raw} aren't in the snapshot: {' '.join(extra[:20])}" + (" ..." if len(extra) > 20 else ""))


def cmd_status(a):
    lock = read_lock(a.lock)
    if not lock:
        sys.exit(f"no {a.lock}")
    only = None if a.all else config_tickers()
    h = sha256(pack_bytes(a.raw, only)) if raw_files(a.raw, only) else ""
    if h == lock["sha256"]:
        print(f"{a.raw} matches {lock['tag']}")
    else:
        sys.exit(f"{a.raw} doesn't match {lock['tag']} (run pull for the pinned prices, or pack + push to pin these)")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["pack", "push", "pull", "status"])
    ap.add_argument("--raw", type=pathlib.Path, default=ROOT / "data/raw")
    ap.add_argument("--lock", type=pathlib.Path, default=ROOT / "data/prices.lock.json")
    ap.add_argument("--out", type=pathlib.Path, help="pack/push: the tarball's path (default data/prices-<sha12>.tar.gz)")
    ap.add_argument("--file", type=pathlib.Path, help="pull: unpack this local tarball instead of downloading")
    ap.add_argument("--repo", help=f"pack: the repo to pin (default: the lock's, else {DEFAULT_REPO})")
    ap.add_argument("--all", action="store_true", help="pack/status: every file in data/raw/, not only the config's tickers")
    ap.add_argument("--force", action="store_true", help="pull: unpack even if data/raw/ already holds the snapshot")
    a = ap.parse_args()
    {"pack": cmd_pack, "push": cmd_push, "pull": cmd_pull, "status": cmd_status}[a.cmd](a)


if __name__ == "__main__":
    main()
