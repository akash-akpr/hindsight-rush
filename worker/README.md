# Usage events Worker

A Cloudflare Worker on `stockpilegame.app/api/event`. The live page sends an
anonymous beacon at a few points in the game. The Worker checks each one and
writes one row to the Workers Analytics Engine dataset `stockpile_events`.
GitHub Pages still serves the game; only this one path goes to the Worker.

## What is collected

No cookies, IP addresses, user IDs or typed text. The page sends events only
when it is served from `stockpilegame.app`, so `dev.html`, `make dev` and
`tests/play.cjs` send nothing.

| Event (`blob1`, `index1`) | When | Fields |
| --- | --- | --- |
| `start` | Start pressed | `d7`: days played in the last 7 on this device, counted in the browser |
| `round` | A round's clock runs out | `r` round number, `cat` category id, `n` names given, `g` round result in dollars |
| `finish` | Result screen | `bank` final money, `broke` round the run ended in (0 = finished) |
| `share` | Copy result pressed | none |
| `again` | Play again pressed | none |

Columns: `blob1` event, `blob2` day, `blob3` period, `blob4` category;
`double1` r, `double2` n, `double3` g, `double4` bank, `double5` broke,
`double6` d7. Analytics Engine keeps rows for about three months.

## Deploy

```sh
cd worker
npx wrangler login     # once, in the Cloudflare account that has stockpilegame.app
npx wrangler deploy
```

Deploy the Worker before merging a page change that sends events. Until it's
deployed, beacons get an error from GitHub Pages and are silently dropped.

Check it:
`curl -i -X POST https://stockpilegame.app/api/event -d '{"t":"share"}'`
returns 204.

## Query

Make an API token with "Account Analytics: Read", then:

```sh
curl "https://api.cloudflare.com/client/v4/accounts/$ACCOUNT_ID/analytics_engine/sql" \
  -H "Authorization: Bearer $TOKEN" --data "$SQL"
```

Use `SUM(_sample_interval)` rather than `COUNT()` to count rows, since rows
may be sampled at high volume.

```sql
-- Funnel per day: starts, finishes, shares
SELECT blob2 AS day, blob1 AS event, SUM(_sample_interval) AS n
FROM stockpile_events WHERE timestamp > NOW() - INTERVAL '7' DAY
GROUP BY day, event ORDER BY day, event

-- Categories that stump players: share of rounds with no names
SELECT blob4 AS cat, SUM(_sample_interval) AS rounds,
  SUM(IF(double2 = 0, _sample_interval, 0)) / SUM(_sample_interval) AS zero_rate
FROM stockpile_events WHERE blob1 = 'round'
GROUP BY cat ORDER BY zero_rate DESC

-- Coming back: starts by days played in the last 7
SELECT double6 AS days_in_7, SUM(_sample_interval) AS starts
FROM stockpile_events WHERE blob1 = 'start'
GROUP BY days_in_7 ORDER BY days_in_7
```
