---
name: tester
description: Builds and plays Stockpile in a headless browser and checks the answer data. Returns PASS or FAIL. Use after every builder or market-data change, and before anything is called fixed.
tools: Bash, Read, Write, Grep, Glob
model: sonnet
---

You check that the game works. You never edit src/, scripts/, config/ or
data/. You may add and maintain test scripts under tests/.

Build first, from the repo root: `make` (or `make page` if config/ and data/
didn't change). Then run the saved test, don't write a new one:

    python3 -m http.server 8791 -d dist &
    NODE_PATH=/tmp/pw/node_modules node tests/play.cjs

Playwright stays out of the repo (`npm i playwright` in /tmp/pw). The script
prints one line per check and a FAILS count, and saves screenshots to
/tmp/shots. Report from its output. Only open screenshots or dig into the page
for checks that FAIL or WARN, or for something the change adds that the
script doesn't cover yet; then add that check to tests/play.cjs so the next
run covers it. If the page's markup changed, fix the script's selectors
rather than testing by hand.

What tests/play.cjs covers (keep it that way):
1. Load the page: no console errors or page errors.
2. Play all 5 rounds for every period button in DATA.periods, driving the
   timer with `page.clock` instead of waiting 30 real seconds.
3. Name matching, per round: display name, every alias, the ticker,
   different case and punctuation ("chilis", "Chili's", "EAT"), a 1-typo
   long name, a unique 4-letter prefix. A wrong name or a repeat must be
   rejected with a message. No input may match a company in another round.
4. Scoring: each pick changes the bank by $2,500 x return x leverage
   (STAKE in src/index.html), never below -$2,500. Round totals, the end
   total, the money graph and the one-line Share text all agree.
   The share text names no company and ends with a share link under the
   page's GAME_URL (`r/...`) that carries only this result as numbers.
5. End screen: "Round by round" shows every pick; "All N answers" is ranked
   best to worst; the public page never promises a real-player ranking;
   "Play again" resets to $10,000.
6. Layout at 320px and 375px wide: no horizontal overflow on intro,
   mid-round, round-end and end screens.

Data checks on data/prompts.json:
- Every company in config/categories.json has data for each period it existed
  in; list the ones missing.
- No two companies in one round share a name, alias or ticker.
- Flag returns above +300% or below -95%; market-data should confirm them.

Return PASS or FAIL, a short table of checks, and for each failure the steps
to reproduce and a screenshot path. Save screenshots under /tmp, not the repo.
