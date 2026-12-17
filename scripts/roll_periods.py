"""Rewrite config/periods.json so the periods end at the last full day before today.

Run by the monthly refresh (.github/workflows/monthly-refresh.yml) before fetching prices.
Usage: python3 scripts/roll_periods.py [--today YYYY-MM-DD]

With D = the day before today (the last full trading day the refresh can see):
  - "<year> YTD" for D's year, ending on D, unless D is 31 December (then that year is complete)
  - the 3 most recent complete calendar years
  - "5 years": the 5 most recent complete calendar years, labelled like "2021–25"
The first period is the game's default, so the YTD period leads while it exists.
In January (until the 1 February run) the newest full year leads, since YTD would be too short.
A YTD period keeps its year as its id, so "2026" is the same id before and after the year ends.
"""
import argparse, datetime, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FULL_YEARS = 3
SPAN = 5


def periods_for(today):
    d = today - datetime.timedelta(days=1)
    last_full = d.year if (d.month, d.day) == (12, 31) else d.year - 1
    out = []
    if last_full < d.year and today >= datetime.date(d.year, 2, 1):
        y = d.year
        out.append({"id": str(y), "label": f"{y} YTD", "button": str(y), "start": f"{y}-01-01", "end": d.isoformat()})
    for y in range(last_full, last_full - FULL_YEARS, -1):
        out.append({"id": str(y), "label": str(y), "button": str(y), "start": f"{y}-01-01", "end": f"{y}-12-31"})
    first = last_full - SPAN + 1
    out.append({"id": f"{SPAN}y", "label": f"{first}\u2013{last_full % 100:02d}", "button": f"{SPAN} years",
                "start": f"{first}-01-01", "end": f"{last_full}-12-31"})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--today", type=datetime.date.fromisoformat, default=datetime.date.today())
    args = ap.parse_args()
    ps = periods_for(args.today)
    # Same layout as the hand-written file: one period per line.
    text = "[\n" + ",\n".join(" " + json.dumps(p, ensure_ascii=False) for p in ps) + "\n]\n"
    (ROOT / "config/periods.json").write_text(text)
    for p in ps:
        print(f"{p['id']:>5}  {p['label']:<10} {p['start']} .. {p['end']}")


if __name__ == "__main__":
    main()
