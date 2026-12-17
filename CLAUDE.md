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
- Git remote: private GitHub repo `origin` (akash-akpr/hindsight-rush). Work on a
  branch and open a PR; never push to main directly. On the shared mount, git may
  need `-c safe.directory='*'`.
- Every PR runs `.github/workflows/pr-agents.yml`: the tester, designer and
  reviewer agents each post a verdict comment, and their check fails on FAIL /
  CHANGES. It needs the repo secret CLAUDE_CODE_OAUTH_TOKEN or ANTHROPIC_API_KEY.
