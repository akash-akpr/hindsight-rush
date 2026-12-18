<h1 align="center">STOCKPILE</h1>

<p align="center">
  <b>5 rounds. 30 seconds each. Name stocks fast, get paid in real returns.</b>
</p>

<p align="center">
  <a href="https://stockpilegame.app"><b>▶ Play now at stockpilegame.app</b></a>
</p>

<p align="center">
  <img src="docs/img/start.png" width="200" alt="Start screen: 5 rounds, 30 seconds, pick a period">
  <img src="docs/img/round.png" width="200" alt="A round in progress: each guess draws its price line and payout">
  <img src="docs/img/board.png" width="200" alt="End of a round: every answer ranked best to worst">
  <img src="docs/img/results.png" width="200" alt="Results: final money, where you landed and money by round">
</p>

---

**Stockpile** is a daily trivia game where your answers are investments. Each round names a category, like *Things that fly* or *Retail stores*, and gives you 30 seconds to type every company you can think of. Each name puts $2,500 of your $10,000 into that stock, and you get its **real return** for the period you picked.

- **Brands count.** Type *Chili's*, *Brinker* or *EAT*. *Cheetos* is PepsiCo.
- **Deep cuts pay.** Lesser-known stocks carry **2x or 3x leverage**. Big wins, bigger risks. A name can lose at most $2,500, and if you hit $0 your run is over.
- **Watch it land.** Each guess draws the stock's price line before its payout shows up.
- **Everyone plays the same 5.** A new set every day, from more than 100 categories. Play this year so far, a past year or the last 5 years.
- **Brag about it.** The end screen shows your total, where you landed against a crowd of simulated players, every answer ranked and a one-line result to share.

No sign-up, no ads, no app. One HTML page, prices built in.

## Under the hood

Prices are adjusted daily closes (splits and dividends included), refreshed every month. The whole game is a single self-contained HTML file built by a few dependency-free Python scripts:

```sh
make prices   # download price history
make          # build the answer key and dist/index.html
make dev      # serve it locally with a dev panel
```

Scoring rules, name matching, the daily rotation, hosting and the monthly refresh are all in the **[development guide](docs/development.md)**.
