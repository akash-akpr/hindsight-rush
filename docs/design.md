# Design guide

How Hindsight Rush should look and feel. The designer agent owns this file.
Every visual change is checked against it.

## What makes a game UI feel made by people

- **Restraint.** NYT Games call their work "an exercise in restraint"; Wordle
  is almost radically minimal. If a screen needs a lot of UI to explain
  itself, rethink the screen, not the styling.
- **One point of view, committed to.** Pick one aesthetic that comes from the
  subject and apply it everywhere through CSS variables. A dominant colour
  with one sharp accent beats an even, timid palette.
- **Type does the heavy lifting.** Pair contrasting faces (a serif or
  condensed display with a monospace for numbers). Use extreme weights (300
  next to 800), not 500 everywhere. Numbers that change get tabular figures.
- **Motion with a job.** One well-timed moment (the bank ticking up, a round
  reveal) beats animation on everything. Animate transform and opacity only,
  ease-out under ~250 ms, and respect reduced motion.
- **Real content.** Real company names, real percentages and the player's own
  picks are the decoration. The share grid is part of the design.

## AI tells to avoid

Two or three of these on one screen make it read as generated:

- Inter, Roboto, Space Grotesk or system-ui as the display face.
- Purple or blue gradients, gradient headline text, glow, glassmorphism.
- Rounded cards around everything, all with the same radius and shadow.
- Everything centred and stacked; three equal cards in a row.
- Emoji used as icons or decoration.
- Fade-up on every element, spinners, linear easing, 600 ms transitions.
- Filler copy ("unlock", "empower", "leverage") and Title Case Everywhere.
- Hover-only states, missing focus and active states.

**Today's page hits several:** Inter body plus Space Grotesk display, 18 px
rounded cards on every screen, a hot-pink accent used for both the brand and
warnings, and emoji as round icons. It is clean, but generic.

## Direction (proposal, not yet chosen)

The subject gives us an identity: markets, tickers, the financial pages.

- **Newsprint and tape.** Warm off-white paper, near-black ink, hairline
  rules instead of cards, a condensed serif for headlines, a monospace for
  tickers and dollars. Gains and losses are the only strong colours.
- **Trading floor at night.** Dark ground, amber or phosphor-green
  monospace, a ticker tape that scrolls the player's picks, a split-flap
  style flip for the bank total.
- **Bold poster.** One flat colour per round, huge condensed numerals for the
  bank, black type, no borders at all.

**Newsprint and tape is built as a candidate** on branch `worktree-ui-newsprint`
(not yet chosen). Its tokens: paper `#f4efe4` / ink `#1a1814` (dark: `#14120e` /
`#ece5d6`), gain `#0d6a38` / loss `#b0241c`, highlighter `#f6e08a` for the
player's own picks. Serif stack (Iowan Old Style, Palatino, Georgia) for
headlines and body, `ui-monospace` for tickers, dollars and kickers. Hairline
and double rules instead of cards, square corners, gains and losses also
marked by sign and ▲/▼. One motion moment: the bank count-up.

The designer mocks all three on the real game screens so Akash can pick one.
After that, this section records the choice and its tokens (colours, type
scale, spacing, radius, motion).

## Constraints

- The page is one self-contained HTML file with no network calls. A custom
  font must be inlined as a subset woff2 (keep it under ~60 KB total) or
  replaced with a good system fallback stack.
- Works at 375 px wide and by keyboard, with WCAG AA contrast in light and
  dark mode.
- Red and green carry meaning (gain or loss), so they also need a second cue
  such as a sign, an arrow or a weight.

## Sources

- Anthropic, "Improving frontend design through Skills": https://claude.com/blog/improving-frontend-design-through-skills
- Anti AI-slop ban list (ux-skill wiki): https://github.com/Laith0003/ux-skill/wiki/Anti-AI-slop-ban-list
- Creative Review on NYT Games design: https://www.creativereview.co.uk/new-york-times-games-wordle-crossplay-design-jonathan-knight/
