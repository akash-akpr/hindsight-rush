# Hindsight Rush

A 5-round stock trivia game built on real returns. See README.md for the
layout, build commands and scoring rules.

## Agent team

Agents live in `.claude/agents/`. Start the main session with
`claude --agent coordinator`; it hands work to:

| Agent | Does | Edits |
| --- | --- | --- |
| product-manager | Roadmap: what to build next, sharing and replay | docs/roadmap.md |
| market-data | Categories, tickers, aliases, periods, prices | config/, data/ |
| game-balance | Fairness and score spread; proposes tuning | scripts/analysis/, reports/balance/ |
| builder | Game page logic and scripts | src/, scripts/ |
| designer | Look and feel, design review against docs/design.md | docs/design.md, CSS and copy in src/ |
| tester | Builds and plays the page headless; PASS / FAIL | tests/ |
| reviewer | Reads a branch diff before merge; APPROVE / CHANGES | nothing |

A change merges to main only after tester PASS and reviewer APPROVE, plus
designer PASS for anything players see.
Ask the user before republishing the live game or changing scoring rules.

## Conventions

- `make` rebuilds data/prompts.json and dist/index.html. Never hand-edit those two.
- The page stays one self-contained HTML file: no external scripts or network calls.
- Git is local only. On the shared mount, git may need `-c safe.directory='*'`.
