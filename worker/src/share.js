// Share links: stockpilegame.app/r/<mode>/<period>/<day>/<total>/<beat>/<rounds>
//   e.g. /r/d/12m/20261218/14820/82s/1960_-1240_3410_310_380
// The result lives only in the link: nothing is stored or logged. A chat app that fetches
// the link gets a page whose preview tags point at /r/....png, a card drawn from the same
// numbers. A person who opens the link is sent on to the game.
// Only numbers and short period ids are accepted, so a link can't put words on the card.
import { Canvas, CAP_EM, measure } from './raster.js';

const SITE = 'https://stockpilegame.app';
const START = 10000;
const MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
const PAPER = [0xff, 0xd2, 0x3f], INK = [0x11, 0x11, 0x11];

export function parse(rest) {
  const s = rest.split('/');
  if (s.length !== 6) return null;
  const [m, per, day, bank, beat, rounds] = s;
  if (!/^[dv]$/.test(m) || !/^[a-z0-9]{1,8}$/.test(per)) return null;
  const dm = /^(20\d\d)(\d\d)(\d\d)$/.exec(day);
  if (!dm || +dm[2] < 1 || +dm[2] > 12 || +dm[3] < 1 || +dm[3] > 31) return null;
  if (!/^\d{1,9}$/.test(bank)) return null;
  const bm = /^(\d{1,3})([sr])$/.exec(beat);
  if (!bm || +bm[1] > 100) return null;
  if (!/^-?\d{1,8}(_-?\d{1,8}){0,9}$/.test(rounds)) return null;
  return {
    vault: m === 'v', per, month: +dm[2], date: +dm[3], bank: +bank,
    beat: +bm[1], real: bm[2] === 'r', rounds: rounds.split('_').map(Number),
  };
}

const money = v => (v < 0 ? '−' : '') + '$' + Math.round(Math.abs(v)).toLocaleString('en-US');
const signed = v => (v > 0 ? '+' : v < 0 ? '−' : '') + Math.round(Math.abs(v)).toLocaleString('en-US');
const perLabel = p => (p === '12m' ? 'LAST 12 MONTHS' : p === '5y' ? '5 YEARS' : p.toUpperCase());
const when = r => (r.vault ? `VAULT · ${perLabel(r.per)}` : `${MONTHS[r.month - 1]} ${r.date} · ${perLabel(r.per)}`);
const broke = r => r.bank === 0;
const who = r => (r.real ? 'players' : 'simulated players');

export function words(r) {
  const title = broke(r)
    ? `I lost all ${money(START)} on Stockpile`
    : `I turned ${money(START)} into ${money(r.bank)} on Stockpile`;
  const where = r.vault ? `Vault, ${perLabel(r.per).toLowerCase()}` : `Daily game, ${MONTHS[r.month - 1][0]}${MONTHS[r.month - 1].slice(1).toLowerCase()} ${r.date}`;
  const how = broke(r) ? `Out of money in round ${r.rounds.length}.` : `Beat ${r.beat}% of ${who(r)}.`;
  return { title, desc: `${where}. ${how} Can you beat it?` };
}

const esc = s => s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

export function page(r, path) {
  const { title, desc } = words(r), url = SITE + path;
  return `<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(title)}</title>
<meta name="description" content="${esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Stockpile">
<meta property="og:title" content="${esc(title)}">
<meta property="og:description" content="${esc(desc)}">
<meta property="og:url" content="${esc(url)}">
<meta property="og:image" content="${esc(url)}.png">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="${esc(title)}. ${esc(desc)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="robots" content="noindex">
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#ffd23f;color:#111;font:800 24px Arial,sans-serif}</style>
</head><body><a href="/" style="color:#111">Play Stockpile</a>
<script>location.replace('/')</script></body></html>`;
}

// The card, 1200 x 630: where and when, the total, how it compares, the money line and each round.
export async function card(r) {
  const W = 1200, H = 630, M = 64, c = new Canvas(W, H);
  const cap = s => s * CAP_EM; // px height of capitals at em size s

  c.text('STOCKPILE', M, M + cap(46), 46);
  c.text(when(r), W - M, M + cap(46), 46, { align: 'right' });

  c.text(`${money(START)} BECAME`, M, 160, 46);
  // The total sits on the chart's baseline; the top of its "$" (0.78 em) stays clear of the label.
  const big = money(r.bank), base = 398;
  let size = 290;
  while ((measure(big, size, -0.01) > 640 || 0.79 * size > base - 182) && size > 120) size -= 10;
  c.text(big, M - 6, base, size, { track: -0.01 });

  // Money line: start, then the money after each round, clamped at $0.
  const pts = [START];
  for (const v of r.rounds) pts.push(Math.max(0, pts[pts.length - 1] + v));
  let lo = Math.min(...pts), hi = Math.max(...pts);
  if (hi - lo < 1) { lo -= 1000; hi += 1000; }
  const pad = (hi - lo) * 0.1;
  lo -= pad; hi += pad;
  const bx = 760, bw = W - M - bx, by = 210, bh = 188;
  const X = i => bx + (bw * i) / Math.max(1, pts.length - 1), Y = v => by + ((hi - v) / (hi - lo)) * bh;
  for (let x = bx; x < bx + bw; x += 22) c.rect(x, Y(START) - 1.5, Math.min(12, bx + bw - x), 3);
  const line = pts.flatMap((v, i) => [X(i), Y(v)]);
  c.fill([[bx, by + bh + 6, ...line, X(pts.length - 1), by + bh + 6]], 1, 0.14);
  c.line(line, 8);
  c.rect(X(pts.length - 1) - 12, Y(pts[pts.length - 1]) - 12, 24, 24);

  const lead = broke(r) ? `OUT OF MONEY IN ROUND ${r.rounds.length}` : `BEAT ${r.beat}% OF ${who(r).toUpperCase()}`;
  let ls = 58;
  while (measure(lead, ls) > W - 2 * M && ls > 30) ls -= 2;
  c.text(lead, M, 484, ls);

  // One cell per round; a losing round is an ink block, as on the game's end screen.
  const n = Math.max(5, r.rounds.length), gap = 10, cw = (W - 2 * M - gap * (n - 1)) / n, cy = 516, ch = 54;
  for (let i = 0; i < n; i++) {
    const x = M + i * (cw + gap), v = r.rounds[i], loss = v < 0;
    if (loss) c.rect(x, cy, cw, ch);
    else c.rect(x, cy + ch - 4, cw, 4);
    const t = v === undefined ? `R${i + 1}  —` : `R${i + 1}  ${signed(v)}`;
    let ts = 36;
    while (measure(t, ts) > cw - 24 && ts > 18) ts -= 2;
    c.text(t, x + cw / 2, cy + ch / 2 + cap(ts) / 2, ts, { align: 'center', v: loss ? 0 : 1 });
  }
  return c.png(PAPER, INK);
}

export async function handle(req, ctx) {
  const url = new URL(req.url);
  if (req.method !== 'GET' && req.method !== 'HEAD') return new Response(null, { status: 405, headers: { Allow: 'GET, HEAD' } });
  const isPng = url.pathname.endsWith('.png');
  const rest = url.pathname.slice(3, isPng ? -4 : undefined);
  const r = parse(rest);
  if (!r) return Response.redirect(SITE + '/', 302);
  if (!isPng) {
    return new Response(req.method === 'HEAD' ? null : page(r, '/r/' + rest), {
      headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'public, max-age=86400', 'X-Content-Type-Options': 'nosniff' },
    });
  }
  const key = new Request(SITE + '/r/' + rest + '.png');
  const cache = typeof caches !== 'undefined' ? caches.default : null;
  let res = cache && (await cache.match(key));
  if (!res) {
    res = new Response(await card(r), {
      headers: { 'Content-Type': 'image/png', 'Cache-Control': 'public, max-age=31536000, immutable', 'X-Content-Type-Options': 'nosniff' },
    });
    if (cache) ctx.waitUntil(cache.put(key, res.clone()));
  }
  return req.method === 'HEAD' ? new Response(null, { headers: res.headers }) : res;
}
