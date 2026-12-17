# Hindsight Rush

A fast stock trivia game built on real returns. Each 30-second round names a category ("Restaurant chains", "Apps on your phone"). Every company you type puts $2,500 of a pretend $10,000 into that stock for the chosen period. Lesser-known stocks carry 2x or 3x leverage, and a loss is capped at $2,500 per name. After 5 rounds you get your total, every answer ranked, a shareable emoji grid and how you compare with other players.

## Layout

| Path | What it is |
| --- | --- |
| `src/index.html` | The game: one HTML file with all CSS and JS. The data goes in at the `/*__DATA__*/null` marker. |
| `config/categories.json` | Rounds, their companies, display names (brands people know) and typing aliases. |
| `config/periods.json` | Selectable time periods. The first one is the default. |
| `scripts/fetch_prices.py` | Downloads daily prices from Yahoo Finance into `data/raw/` (git-ignored). |
| `scripts/build_data.py` | Computes each company's return and leverage per period into `data/prompts.json`. |
| `scripts/build_page.py` | Inlines the data into the page and writes `dist/index.html`. |
| `dist/index.html` | The built, self-contained game. Open it in a browser or host it anywhere. |

## Build

Needs Python 3.9 or later and no packages.

```sh
make prices   # download price history (skips tickers already downloaded)
make          # build data/prompts.json and dist/index.html
```

To add a company, add it to `config/categories.json` and run `make prices && make`. To add a period, add it to `config/periods.json` (widen `--start`/`--end` in `fetch_prices.py` if needed) and run `make`.

## How scoring works

- **Return:** the adjusted close on the period's last trading day divided by the adjusted close just before it starts, minus 1. Splits and dividends are included.
- **Leverage:** average daily dollar volume in the period, ranked across every company in the game: top 25% get 1x, the next 35% get 2x and the bottom 40% get 3x. This stands in for how famous a stock is until there are real answer counts, which would allow Krillion-style rarity scoring.
- **Payout per name:** `$2,500 × return × leverage`, rounded to the dollar, with a floor of −$2,500.
- **Going broke:** your money can't go below $0. A loss larger than what you have left takes only what is left, and hitting $0 ends the run and goes straight to the results. Simulated players follow the same rule.
- **Name matching:** ticker, display name or alias, ignoring case, punctuation and "the". It also accepts a unique 4+ letter prefix or 1 to 2 typos on longer names.

## Player comparison

Until 20 real scores exist for a period, players are compared with 2,000 simulated players who name 1 to 4 mostly famous companies per round, and the page says so. When it runs as a Claude artifact, each player's best score per period is saved through the artifact database (`scores/<user id>`, one best score per period and stake), and the comparison switches to real players at 20. On claude.ai only people with edit access can save scores, so a public launch needs its own small backend for scores.

## Known limits

- Companies come from a hand-picked list of current US listings. Delisted names (Skechers, Foot Locker, Walgreens) aren't in it.
- Prices come from Yahoo Finance's unofficial chart endpoint, which may change without notice.
