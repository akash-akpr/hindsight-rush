"""Download daily price history for every ticker in config/categories.json.

Saves Yahoo Finance chart JSON to data/raw/<TICKER>.json (git-ignored).
Usage: python scripts/fetch_prices.py [--start 2020-01-01] [--end 2026-12-16] [--force]
"""
import argparse, json, time, urllib.request, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = "https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1={a}&period2={b}&interval=1d"


def epoch(day):
    return int(datetime.datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc).timestamp())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2020-01-01")
    ap.add_argument("--end", default="2026-12-16")  # exclusive; last full day is 2026-12-15
    ap.add_argument("--force", action="store_true", help="re-download files that already exist")
    args = ap.parse_args()
    cats = json.loads((ROOT / "config/categories.json").read_text())
    out = ROOT / "data/raw"
    out.mkdir(parents=True, exist_ok=True)
    tickers = sorted({c["ticker"] for cat in cats for c in cat["companies"]})
    for t in tickers:
        f = out / f"{t}.json"
        if f.exists() and not args.force:
            continue
        req = urllib.request.Request(URL.format(t=t, a=epoch(args.start), b=epoch(args.end)), headers={"User-Agent": "Mozilla/5.0"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                f.write_bytes(r.read())
            print("ok  ", t)
        except Exception as e:  # keep going; build_data.py skips missing tickers
            print("fail", t, e)
        time.sleep(0.2)


if __name__ == "__main__":
    main()
