# Roadmap

What Hindsight Rush should do next. Each item lists why it matters, the
evidence, rough effort, who does it, and how we'll measure it.
Status: **Later** = agreed but not started.

## Later

### Many more categories, with checked answers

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
