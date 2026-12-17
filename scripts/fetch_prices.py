"""Download daily price history for every ticker in config/categories.json.

Saves Yahoo Finance chart JSON to data/raw/<TICKER>.json (git-ignored).
Usage: python scripts/fetch_prices.py [--start 2020-01-01] [--end YYYY-MM-DD] [--force] [--max-fail N]
--end is exclusive and defaults to today (UTC), so the last full day is yesterday.
Each download is tried 3 times. --max-fail N exits 1 when more than N tickers fail, so the
monthly refresh stops instead of building a page with most prices missing.
"""
import argparse, json, sys, time, urllib.request, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = "https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1={a}&period2={b}&interval=1d"


def epoch(day):
    return int(datetime.datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc).timestamp())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2020-01-01")
    ap.add_argument("--end", default=datetime.datetime.now(datetime.timezone.utc).date().isoformat())  # exclusive
    ap.add_argument("--force", action="store_true", help="re-download files that already exist")
    ap.add_argument("--max-fail", type=int, default=None, help="exit 1 if more than this many tickers fail")
    args = ap.parse_args()
    cats = json.loads((ROOT / "config/categories.json").read_text())
    out = ROOT / "data/raw"
    out.mkdir(parents=True, exist_ok=True)
    tickers = sorted({c["ticker"] for cat in cats for c in cat["companies"]})
    failed = []
    for t in tickers:
        f = out / f"{t}.json"
        if f.exists() and not args.force:
            continue
        req = urllib.request.Request(URL.format(t=t, a=epoch(args.start), b=epoch(args.end)), headers={"User-Agent": "Mozilla/5.0"})
        err = None
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    f.write_bytes(r.read())
                print("ok  ", t)
                err = None
                break
            except Exception as e:  # keep going; build_data.py skips missing tickers
                err = e
                if getattr(e, "code", None) == 404:  # unknown ticker: retrying won't help
                    break
                time.sleep(2 * (attempt + 1))
        if err is not None:
            print("fail", t, err)
            failed.append(t)
        time.sleep(0.2)
    print(f"{len(failed)} failed" + (": " + " ".join(failed) if failed else ""))
    if args.max_fail is not None and len(failed) > args.max_fail:
        sys.exit(f"more than {args.max_fail} tickers failed; stopping")


if __name__ == "__main__":
    main()
