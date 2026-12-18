# Roadmap

What Stockpile should do next. Each item lists why it matters, the
evidence, rough effort, who does it, and how we'll measure it.

Status: **Now** = small, do first (none left). **Next** = after Now. **Then** = before
any new features. **Later** = agreed but not started. **In review** = PR
open. **Done** = merged.

Updated 2026-12-17 after an external code review. The review's main point:
the game is well made, but the release process around it is fragile. Fix
pipeline safety and scoring honesty first, then split up the game file.
Items marked *(checked)* were confirmed in the code on 2026-12-17.

## In review: pipeline safety and honest copy (PR #24)

All five "Now" items from the 2026-12-17 review, in one PR.

- **Build fails when the answer key shrinks.** `build_data.py` writes
  nothing and exits 1 if answers fall below 95% of the committed key (or to
  0), and lists the categories that lost answers. `--allow-shrink` writes
  anyway; `--check OLD NEW` runs the guard alone. Also fixed: letter
  categories picked alias spellings in random order (`letters.py` looped
  over a set), so two rebuilds never matched. Rebuilds are now byte for byte.
- **Tests on every PR and before every deploy.** New `checks.yml` runs on
  every PR and push to main: shrink guard against the base branch,
  `validate_categories.py --no-prices` (new: the config checks that don't
  need prices), a `dist/` up-to-date check, and `tests/play.cjs`.
  `pages.yml` runs it first and doesn't deploy on a failure.
  **Still to do (user):** make the `checks` job a required check on `main`
  (Settings > Branches).
- **Stale link in the going-broke test.** `tests/play.cjs` reads `GAME_URL`
  from the page (now a global next to `DATA`).
- **No "real players" promise on the public site.** The sentence shows only
  in the Claude artifact build, where scores are saved. The play test
  checks the public page never mentions real players.
- **Agent docs and balance script.** `tester.md` has the $2,500 stake and
  one-line share text. The reviewer runs on Opus in `pr-agents.yml`, as
  `reviewer.md` and CLAUDE.md say. `balance.py` reads START, STAKE and the
  crowd weights from `src/index.html`, samples daily sets (52 MB peak, about
  20 s, was ~11.6 GB) and skips renamed categories with a warning.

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

### Name matching: exact match first, then "Did you mean…?" *(In review, PR #27)*

- A guess that exactly names another company, alias, ticker or no-stock
  brand anywhere in the pool is a miss instead of a fuzzy hit, unless the
  near match is the same ticker. Re-measured on 2026-12-17: 1,182
  category-and-guess pairs (535 distinct guesses) used to score a different
  company. That's more than the review's 261, probably from PR #21's looser
  matching. Now 0.
- Typo matches ask "Did you mean …?" and score on Enter or a tap.
- `tests/play.cjs` checks the whole pool every run, rather than a frozen
  list of 261, so new categories are covered too.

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

### Hosted price store and a daily, automated data pipeline *(Next; needs a policy decision)*

- **Why:** the live game only changes when a person merges the monthly
  refresh PR. Daily mode is the "Last 12 months" period, so between
  refreshes it doesn't roll: players on the 20th see the 1st's window. A
  daily update makes Daily true to its name and gives people a reason to
  return. It also fixes how history is kept today: ~231 MB in git-ignored
  `data/raw/` on whichever machine builds, so every CI run starts empty.
- **Evidence:** user request, 2026-12-18. `monthly-refresh.yml` (14:00 UTC
  on the 1st) re-downloads every ticker from scratch via
  `scripts/fetch_prices.py` (Yahoo's unofficial chart endpoint), then
  validates, builds, runs `tests/play.cjs` and the balance comparison, and
  opens a PR. Its first scheduled run is 2027-01-01 and hasn't happened yet.
  `build_data.py` turns the raw prices into `data/prompts.json` (1.3 MB,
  committed), which is baked into the self-contained `dist/index.html`
  (1.4 MB).
- **Scope:**
  1. **Price store.** Keep the price history in Cloudflare R2 (we already
     run a Worker on stockpilegame.app). `fetch_prices.py` reads the stored
     history, downloads only new trading days and appends. Gains: no full
     re-download per run, less chance Yahoo blocks us, one source of truth,
     and local dev can pull it instead of fetching 231 MB. Alternative: the
     GitHub Actions cache (free, no new service, but entries expire and
     can't be read from a laptop).
  2. **Daily workflow.** A separate scheduled workflow every weekday after
     the US close: incremental fetch, roll the 12-month period, validate,
     `make`, `tests/play.cjs`, balance guard (including the shrink guard).
     All green: publish with no human merge. Any failure: don't publish,
     open a PR or alert a person. Keep `monthly-refresh.yml`, or fold it
     in, for the January Vault roll.
  3. **Page stays one self-contained HTML file**, rebuilt daily. Serving
     `prompts.json` separately from our own domain is an option only if the
     page grows a lot, because it breaks the one-file rule.
- **Open decisions (user):**
  - **Publishing policy.** Auto-publishing conflicts with CLAUDE.md ("never
    push to main directly", "ask before republishing"). It needs an
    explicit rule change. Suggested: a bot opens a data-only PR and
    auto-merges it when checks pass, and the data-only limit is enforced (the
    PR may touch only `data/prompts.json` and `dist/index.html`).
  - R2 or the Actions cache.
  - Whether the daily score and share text should show "prices through
    <date>", so a score is tied to the data it was played on.
  - Yahoo's endpoint is unofficial and can change or block us without
    notice. Consider a fallback source, and make a failed fetch fail loud
    rather than publish stale or partial data. See also "License and data
    terms" below.
  - Cost: R2's free tier (10 GB, no egress fees) should cover this; the
    store is a few hundred MB.
- **Risks:** a bad day of data going live unseen (hence the guards above and
  no publish on any failure); a daily rebuild changes the Daily answers
  mid-day for players who started before it (rebuild after the close, and
  see "Freeze the daily schedule"); delisted tickers that download "ok"
  with one data point (the validator must stay in the pipeline).
- **Effort:** large. **Who:** builder (workflow, incremental fetch, R2
  access), market-data (fetch and validate rules, fallback source), tester
  (dry run on a branch), reviewer (secrets and permissions).
- **Measure:** the live page's data date is never more than one trading day
  old; the share of daily runs that publish with no human step; failed runs
  alert within the hour; tester confirms a run that fails a guard publishes
  nothing; game-balance reruns the spread check on a few daily snapshots.
- **Related:** "Stop committing dist/; build it in CI from a price
  snapshot" (PR #35 builds the snapshot part, stored as a private GitHub
  release: a third option next to R2 and the Actions cache), the monthly refresh, and "Usage
  analytics" (same Cloudflare account and Worker).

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

### Stop committing dist/; build it in CI from a price snapshot *(In review, PR #35)*

- **Why:** a bad download can currently replace good data in a committed
  build. Building in CI from a saved snapshot makes deploys reproducible.
- **Built:**
  - `scripts/prices_snapshot.py` packs `data/raw/` into a byte-for-byte
    reproducible tarball (1,348 tickers, about 57 MB). It's stored as a
    release on a **private** repo, because it's Yahoo's raw prices (see
    "License and data terms"), and pinned by sha256 in the committed
    `data/prices.lock.json`. `make prices-pull` and `make snapshot` wrap it.
    Checked: a pulled snapshot rebuilds the committed `data/prompts.json`
    byte for byte.
  - `checks.yml` pulls the pinned snapshot, runs the full validator and
    fails if `data/prompts.json` isn't what those prices build.
  - `dist/` is no longer in git. `pages.yml` builds it in the deploy job
    and deploys when `src/`, `data/prompts.json` or `scripts/build_page.py`
    changes. The monthly refresh uploads a new snapshot and commits the lock
    instead of `dist/`.
  - **Still to do (user):** create the private repo, pin the first snapshot
    and add the `PRICES_TOKEN` secret (docs/development.md "Price
    snapshot"). Until then the answer key check is skipped, and the monthly
    refresh opens its PR without storing a snapshot (with a warning).
  - **Relation to the hosted price store (Next):** this is the snapshot
    half of that item, with a private GitHub release as the store instead
    of R2 or the Actions cache. The lock file, CI check and `pull`/`push`
    commands stay if R2 is picked later; only the upload and download
    calls in `prices_snapshot.py` change. Incremental fetch and the daily
    workflow are not built here.
- **Effort:** medium. **Who:** builder, market-data.
- **Depends on:** the build guard and CI items above.

## Later

### Share link with a chat preview, and a pinned Share bar *(In review, PR #32)*

- **Why:** sharing was one plain line behind a button at the very bottom of
  the phone end screen, under the whole ledger. A shared link showed nothing
  of the run.
- **Evidence:** user request, 2026-12-18. The user picked option D (link
  preview) and end-screen layout 2 (sticky share bar) from the share mocks.
- **Scope:**
  - The copied line ends with `stockpilegame.app/r/<mode>/<period>/<day>/<total>/<beat>/<rounds>`:
    numbers and our period ids only, no company names, nothing typed, no ID.
  - The Worker answers `/r/*` with preview tags and a 1200 x 630 card drawn
    with no libraries (`worker/src/share.js`), then sends people to the game.
    Nothing is stored. See `worker/README.md` "Share links".
  - One Share button: the share sheet on touch screens, copy elsewhere. On
    screens under 1000 px it sits in a bar pinned to the bottom, with a small
    card of the total.
  - Deploy the Worker before merging, or shared links open GitHub's 404.
- **Effort:** medium. **Who:** builder, designer (bar and card), reviewer
  (privacy of the link).
- **Measure:** share rate (the `share` event) before and after, and whether
  shared links bring new players (Cloudflare traffic on `/r/`).
- **Later:** show the sharer's score to the friend who opens the link
  ("Beat $14,820"), which turns a share into a challenge.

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
  Storing the full history in our own bucket (see the daily pipeline item)
  makes this check more pressing.
- **Scope:** pick a license for the code. Check whether shipping returns
  (not raw prices) is allowed, and note the answer in docs/development.md.
- **Effort:** small (mostly reading). **Who:** product-manager.

### Small fixes

- `make prices` never refreshes existing files unless `--force` is passed.
  The monthly refresh is fine (CI starts with an empty `data/raw/`), but
  local refreshes go stale. Add a `make prices-refresh` target or refresh
  files older than the newest period. (The incremental fetch in the daily
  pipeline item would cover this.)

## Not doing

- React or another framework, a database for prices (a plain file store
  such as R2, per the daily pipeline item, is not a database), or more
  agents. The agent setup already has more process than the code has
  automated checks. Once CI runs on every PR, look at slimming the merge
  gates.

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
