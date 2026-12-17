"""Turn raw prices into data/prompts.json, the answer key the game ships with.

For each company and each period in config/periods.json:
  return   = adjusted close at the period's last trading day / adjusted close
             just before the period starts, minus 1 (dividends and splits included)
  leverage = 1x, 2x or 3x by average daily dollar volume in that period,
             ranked across every company in the game: top 25% -> 1x,
             next 35% -> 2x, bottom 40% -> 3x. Dollar volume stands in
             for "how famous is this stock" until real answer counts exist.
A company missing data for a period is left out of that period.

Output row per company: [ticker, name, aliases, {period_id: [return, leverage]}]
"""
import json, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
LEV_CUTS = (0.40, 0.75)  # quantiles of dollar volume for the 2x and 1x tiers


def load(t):
    f = ROOT / "data/raw" / f"{t}.json"
    if not f.exists():
        return None
    res = json.loads(f.read_text())["chart"]["result"]
    if not res:
        return None
    r = res[0]
    days = [datetime.datetime.fromtimestamp(x - 5 * 3600, datetime.timezone.utc).strftime("%Y-%m-%d") for x in r["timestamp"]]
    q = r["indicators"]
    return days, q["adjclose"][0]["adjclose"], q["quote"][0]["close"], q["quote"][0]["volume"]


def period_stats(d, start, end):
    days, adj, close, vol = d
    before = [i for i, x in enumerate(days) if x < start]
    inside = [i for i, x in enumerate(days) if start <= x <= end]
    if not before or not inside or adj[before[-1]] is None or adj[inside[-1]] is None:
        return None
    dollar_vol = sum((close[i] or 0) * (vol[i] or 0) for i in inside) / len(inside)
    return adj[inside[-1]] / adj[before[-1]] - 1, dollar_vol


def main():
    cats = json.loads((ROOT / "config/categories.json").read_text())
    periods = json.loads((ROOT / "config/periods.json").read_text())
    rows = []  # (cat index, company, {period: (ret, dv)})
    for k, cat in enumerate(cats):
        for c in cat["companies"]:
            d = load(c["ticker"])
            stats = {}
            if d:
                for p in periods:
                    s = period_stats(d, p["start"], p["end"])
                    if s:
                        stats[p["id"]] = s
            if not stats:
                print("no data:", c["ticker"])
            rows.append((k, c, stats))
    for p in periods:
        dv = sorted(st[p["id"]][1] for _, _, st in rows if p["id"] in st)
        lo, hi = dv[int(len(dv) * LEV_CUTS[0])], dv[int(len(dv) * LEV_CUTS[1])]
        for _, _, st in rows:
            if p["id"] in st:
                r, v = st[p["id"]]
                st[p["id"]] = [round(r, 4), 1 if v >= hi else 2 if v >= lo else 3]
    out = [{"q": cat["title"], "icon": cat["icon"], "items": [[c["ticker"], c["name"], c["aliases"], st] for kk, c, st in rows if kk == k]} for k, cat in enumerate(cats)]
    (ROOT / "data/prompts.json").write_text(json.dumps({"periods": periods, "prompts": out}, ensure_ascii=False, separators=(",", ":")))
    print("wrote data/prompts.json:", sum(len(p["items"]) for p in out), "companies,", len(periods), "periods")


if __name__ == "__main__":
    main()
