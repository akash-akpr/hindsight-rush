# Roadmap

What Stockpile should do next. Each item lists why it matters, the
evidence, rough effort, who does it, and how we'll measure it.

Status: **Now** = small, do first. **Next** = after Now. **Then** = before
any new features. **Later** = agreed but not started. **In review** = PR
open. **Done** = merged.

Updated 2026-12-17 after an external code review. The review's main point:
the game is well made, but the release process around it is fragile. Fix
pipeline safety and scoring honesty first, then split up the game file.
Items marked *(checked)* were confirmed in the code on 2026-12-17.

## Now: pipeline safety and honest copy

### Build fails when the answer key shrinks *(checked)*

- **Why:** `data/raw/` is git-ignored. On a fresh clone, `make` skips every
  ticker, writes 0 answers (down from 3,311) and still exits 0. If that
  gets committed and merged, Pages deploys an empty game.
- **Scope:** `scripts/build_data.py` exits non-zero when answer coverage
  drops sharply against the committed `data/prompts.json` (for example
  below 95%, and always on 0), unless `--allow-shrink` is passed. Print
  which categories lost answers.
- **Effort:** small. **Who:** builder.
- **Measure:** running `make` with an empty `data/raw/` fails with a clear
  message, and a normal rebuild still matches byte for byte.

### Tests on every PR and before every deploy *(checked)*

- **Why:** `pages.yml` publishes without running tests. `pr-agents.yml`
  runs only when someone adds the `run-agents` label. Only the monthly
  refresh workflow runs `tests/play.cjs`.
- **Scope:** a new PR workflow that runs the build guard,
  `scripts/validate_categories.py` and `tests/play.cjs` on every push. In
  `pages.yml`, run the play test before publishing. Make the check
  required on `main`. The label-triggered agent reviews stay optional.
- **Effort:** small. **Who:** builder.
- **Measure:** a PR that breaks the play test shows a failed check, and the
  deploy job stops before publishing.

### Fix the stale link in the going-broke test *(checked)*

- **Why:** the going-broke case in `tests/play.cjs:167` still expects the
  old `akash-akpr.github.io/stockpile/` link. The first test run that goes
  broke will fail.
- **Scope:** expect `https://stockpilegame.app/`. Better: read the link
  from the page's `GAME_URL` so it can't drift again.
- **Effort:** tiny. **Who:** tester.

### Remove the "real players" promise from the public site *(checked)*

- **Why:** the end screen says real players replace the simulated crowd
  once 20 people have played (`src/index.html:431`). Scores are saved only
  inside a Claude artifact, so this never happens on stockpilegame.app.
- **Scope:** on the public build, say only that the comparison is with
  simulated players. Keep the real-player path for the artifact build,
  or remove it until a score service exists (see Later).
- **Effort:** tiny (copy). **Who:** designer (copy), builder.

### Bring agent docs and the balance script up to date *(checked)*

- **Why:** agents act on what their docs say.
  - `.claude/agents/tester.md` still describes $1,000 stakes and an emoji
    grid. The game uses $2,500 and a one-line share text.
  - `reviewer.md` says Opus, but `pr-agents.yml` runs it on Sonnet. Pick
    one and make both match.
  - `scripts/analysis/balance.py` uses a $1,000 stake. It also builds
    about 111 million combinations in memory (about 11.6 GB), and it
    crashes when a category has been renamed.
- **Scope:** fix the docs. Read the stake from one shared place. Sample
  combinations instead of building them all. Skip renamed categories
  with a warning instead of crashing.
- **Effort:** small. **Who:** game-balance (script), coordinator (agent
  docs).
- **Measure:** `balance.py` runs in under 1 GB of memory and matches the
  game's stake.

## Next: fair days and fair scoring

### Freeze the daily schedule *(Next)*

- **Why:** the daily set is computed from the category pool, so adding a
  category reshuffles every day, including today. In the review's test,
  all of the next 60 days changed. Players before and after a merge get
  different sets for the same day.
- **Scope:** generate the schedule ahead (for example 90 days) into a
  committed file. New categories are only ever appended to future days,
  and past and current days never change. The page and `tests/play.cjs`
  both read that file, so the test checks the schedule instead of
  repeating its logic.
- **Effort:** medium. **Who:** builder, market-data.
- **Measure:** adding a category leaves today and all already-scheduled
  days unchanged (a test checks this).

### Name matching: exact match first, then "Did you mean…?"

- **Why:** fuzzy matching accepts one company's name as another's and
  costs players money. Examples: "apple" counted as Applebee's (+$632),
  "vicks" as Dick's (−$1,686), "Lodge" as Dodge (−$2,500). The review
  found 261 such cases. PR #21 loosened matching, which may have added
  some.
- **Scope:** check the typed name against every company in the whole pool
  first. If it exactly matches a company that isn't in this round, treat
  it as a miss, not a fuzzy hit. Ask "Did you mean…?" for near misses
  instead of scoring them right away. Add the 261 cases as a regression
  list.
- **Effort:** medium. **Who:** builder, market-data (aliases), tester.
- **Measure:** none of the 261 cross-pool cases are accepted silently, and
  the play test still passes.

### Honest "Beat X%" comparison (scoring change: ask the user first)

- **Why:** guesses are free and the average payout is positive in every
  period and leverage tier. Naming 8 random valid companies per round
  beats 80–100% of the simulated crowd, which names only 1 to 4 mostly
  famous companies. You can also replay after seeing every answer.
- **Scope (options to choose from):**
  - Make the simulated crowd closer to real play (more picks, less fame
    bias).
  - Count only the first play of a day. Mark replays as practice and
    leave them out of the share text.
  - Look at a cost or cap on guesses. This changes the scoring rules, so
    it needs the user's sign-off.
- **Effort:** medium. **Who:** game-balance (measure), product-manager
  (pick an option), builder.
- **Measure:** a random-valid-picks player lands near the middle of the
  crowd, not the top.

### Score stocks that stop trading mid-period correctly

- **Why:** a stock that stops trading partway through a period is scored
  as if it ran to the end. The validator flags these, but the game still
  scores them that way.
- **Scope:** score to the last trading day (or to the deal price for
  buyouts), or leave such companies out of that period.
- **Effort:** small. **Who:** market-data, builder.

## Then: structure, before more features

### Split the game file into modules, with unit tests

- **Why:** `src/index.html` holds the rules, matching, schedule, simulation
  and UI in one file. Name normalising exists in four places. They agree on
  all 6,285 names today, but only because everyone has been careful. Raw
  data uses positional arrays whose fields change meaning: `it[3]` is a
  map of periods in the raw data but a return once loaded.
- **Scope:** separate modules for rules, matching, schedule, simulation
  and UI, inlined into one file by esbuild so the page stays one
  self-contained file. Rules become pure functions with unit tests. One
  normaliser, shared by the page and the Python scripts (or checked
  against a shared fixture). Named fields instead of positional arrays.
- **Effort:** large. **Who:** builder, tester.
- **Measure:** unit tests run in CI, the play test still passes, and the
  page still rebuilds byte for byte apart from the planned changes.

### Stop committing dist/; build it in CI from a price snapshot

- **Why:** a bad download can currently replace good data in a committed
  build. Building in CI from a saved snapshot makes deploys reproducible.
- **Scope:** keep a dated price snapshot (a release asset or a cached
  artifact). Build `dist/index.html` in the deploy job, and stop tracking
  it in git. The monthly refresh updates the snapshot through a PR.
- **Effort:** medium. **Who:** builder, market-data.
- **Depends on:** the build guard and CI items above.

## Later

### Usage analytics: page views and anonymous game events *(In review)*

- **Why:** we can't see how many people play, finish all five rounds, share
  or come back, or which categories stump players. game-balance has only
  simulated players to work from.
- **Evidence:** user request, 2026-12-17. Nothing on the page reports usage
  today.
- **Scope:**
  - Step 1 (no code): use Cloudflare's dashboard traffic analytics for the
    proxied stockpilegame.app. It's counted from Cloudflare's logs, with no
    script. Don't turn on Cloudflare Web Analytics' injected script.
  - Step 2: a Cloudflare Worker on `stockpilegame.app/api/event` (GitHub
    Pages keeps serving the page) writing to Workers Analytics Engine. The
    page sends `navigator.sendBeacon` events: `start` (day, period),
    `round_end` (category id, answer count, round result), `finish` (total),
    `share`, `again`. No cookies, no user ID, no IP stored, no typed names.
    For returns, send a coarse count the page keeps locally (days played in
    the last 7), not an identifier.
  - Only `location.hostname === 'stockpilegame.app'` sends. dev.html, local
    serving and tests/play.cjs send nothing, and a failed send is ignored.
  - The CLAUDE.md page rule allows exactly this call (changed 2026-12-17).
  - Built in PR #25: `worker/` and the `ev()` hook in `src/index.html`.
    The Worker still has to be deployed (`worker/README.md`).
- **Effort:** small (step 1), medium (step 2: Worker, deploy, page hook).
- **Who:** builder (Worker, page hook), game-balance and product-manager
  (reading the data), reviewer (privacy check).
- **Measure:** a week of live data gives the finish rate, share rate,
  rounds with no answers per category and the 7-day return rate. The play
  test still passes and sends no events.
- **Later use:** the same Worker can host the score service below.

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
    stays one self-contained file, so check the size it adds (the page is
    already 859 KB, 322 KB compressed).
  - Quick typing must not queue up animations. A new guess finishes or skips
    the one still playing.
  - Under reduced motion, show the finished line with no trace.
  - `docs/design.md` caps motion at about 250 ms, ease-out. A line trace
    probably needs a bit longer (around 400 to 600 ms), so the designer
    should agree on a timing and update the doc.
- **Effort:** medium (data step plus page animation).
- **Who:** market-data and builder (price paths in the build), builder
  (animation), designer (timing, look, review).
- **Depends on:** the module split, ideally.
- **Measure:** tester plays a full game with fast typing and no stuck or
  overlapping animations, and checks reduced motion. The designer passes
  screenshots. The page size increase is reported in the PR.

### Real rankings with a small score service (only if wanted)

- **Why:** the only way "Beat X% of players" can mean real players on the
  public site.
- **Scope:** a small service that recomputes each score from the submitted
  picks (never trusts a submitted total) and counts the first attempt
  only. Needs the frozen schedule and honest comparison first. This adds
  a network call, so it is an exception to the one-file rule and needs the
  user's decision.
- **Effort:** large.

### Load answers by day

- **Why:** the page carries every category's answers (859 KB, 322 KB
  compressed). That's fine now, but with a competitive leaderboard anyone
  can read every answer from the page.
- **Scope:** ship only the current day's answers. Pairs with the score
  service.

### License and data terms

- **Why:** the repo has no license, and Yahoo's terms on redistributing its
  price data haven't been checked. The page ships returns derived from it.
- **Scope:** pick a license for the code. Check whether shipping returns
  (not raw prices) is allowed, and note the answer in README.
- **Effort:** small (mostly reading). **Who:** product-manager.

### Small fixes

- `make prices` never refreshes existing files unless `--force` is passed.
  The monthly refresh is fine (CI starts with an empty `data/raw/`), but
  local refreshes go stale. Add a `make prices-refresh` target or refresh
  files older than the newest period.

## Not doing

- React or another framework, a database for prices, or more agents. The
  agent setup already has more process than the code has automated checks.
  Once CI runs on every PR, look at slimming the merge gates.

## Done

### Many more categories, with checked answers (Done, PR #21)

- Pool grown from 15 to 101 categories. The daily set rotates so no
  category repeats within 7 days and is grouped by theme.
  `scripts/validate_categories.py` checks tickers, dead listings and
  price coverage. The category audit widened answer lists and loosened
  name matching (see the name-matching item above for the side effects).

### Stockpile name and custom domain (Done, PRs #20, #22)

- Renamed to Stockpile. Live at stockpilegame.app via GitHub Pages and
  Cloudflare. Monthly price-refresh PR and Pages deploy added in PR #18.
