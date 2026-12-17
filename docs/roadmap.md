# Roadmap

What Hindsight Rush should do next. Each item lists why it matters, the
evidence, rough effort, who does it, and how we'll measure it.
Status: **Later** = agreed but not started. **In review** = PR open.

## Later

### Many more categories, with checked answers (In review)

- **Status (2026-12-16):** pool grown from 15 to 101 categories; daily set now
  rotates so no category repeats within 7 days; `scripts/validate_categories.py`
  added. Next: game-balance pass over the new pool.

- **Why:** the daily set draws 5 categories from the pool each day, so a
  small pool repeats quickly. More categories (sector and themed ones) keep
  daily play fresh. A wrong answer key (a company that doesn't fit, a bad
  ticker, a missing alias) makes the game feel unfair, so every new
  category needs its answers checked, not just added.
- **Evidence:** user request, 2026-12-16. Game-balance already found that
  weak rounds need more companies that honestly fit.
- **Scope:**
  - Grow `config/categories.json` well beyond today's pool, including
    themed categories, not only sectors.
  - A validation pass for every category: each company really fits (core or
    stretch), the ticker maps to the right company for the period, aliases
    cover common names, and price data exists for each period.
  - Ideally a repeatable check (a script under `scripts/` or a tester step)
    so future additions are validated the same way.
- **Effort:** large (content plus a validation script).
- **Who:** market-data (categories, tickers, aliases), builder (validation
  script), game-balance (round fairness across the bigger pool).
- **Measure:** tester checks every answer against the validation rules with
  zero failures; game-balance reports score spread per category and flags
  thin rounds.

### Trace the stock's chart on each guess

- **Why:** a correct guess now shows a number. Drawing that company's price
  line over the period makes each hit a small reveal: you see the crash, the
  run-up or the slow grind behind the return. That makes the game feel more
  rewarding and easier to remember, and it fits the design rule of one
  well-timed moment.
- **Evidence:** user request, 2026-12-16. The page already draws the
  bankroll curve in SVG, so the drawing approach exists.
- **Scope:**
  - On each accepted guess, draw a small line chart of that stock over the
    round's period, then settle on the return and dollar result.
  - The page carries only each company's return today (`data/prompts.json`).
    It needs a downsampled price path per answer (for example 20 to 40
    points) built by `scripts/build_data.py` from the raw prices. The page
    stays one self-contained file, so check the size it adds.
  - Quick typing must not queue up animations. A new guess finishes or skips
    the one still playing.
  - Under reduced motion, show the finished line with no trace.
  - `docs/design.md` caps motion at about 250 ms, ease-out. A line trace
    probably needs a bit longer (around 400 to 600 ms), so the designer
    should agree on a timing and update the doc.
- **Effort:** medium (data step plus page animation).
- **Who:** market-data and builder (price paths in the build), builder
  (animation), designer (timing, look, review).
- **Measure:** tester plays a full game with fast typing and no stuck or
  overlapping animations, and checks reduced motion. The designer passes
  screenshots. The page size increase is reported in the PR.
