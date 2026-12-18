// Stockpile's Worker: usage events on /api/event, and share-link previews on /r/ (share.js).
//
// Usage events. The page sends small JSON beacons to /api/event on
// stockpilegame.app (see CLAUDE.md). Each event becomes one row in Workers
// Analytics Engine. Nothing identifies a player: no cookies, no IP, no user ID,
// and only the fields below are kept. Anything else is dropped.
import { handle as share } from './share.js';

const TYPES = new Set(['start', 'round', 'finish', 'share', 'again']);
const ORIGIN = 'https://stockpilegame.app';
const MAX_BYTES = 512;

const str = (v, re) => (typeof v === 'string' && re.test(v) ? v : '');
const num = (v, lo, hi) => (Number.isFinite(v) ? Math.min(hi, Math.max(lo, Math.round(v))) : 0);

export function parse(body) {
  let e;
  try { e = JSON.parse(body); } catch { return null; }
  if (!e || typeof e !== 'object' || !TYPES.has(e.t)) return null;
  return {
    t: e.t,
    day: str(e.day, /^\d{4}-\d{2}-\d{2}$/),
    per: str(e.per, /^[\w-]{1,24}$/),
    cat: str(e.cat, /^[\w-]{1,48}$/),
    r: num(e.r, 0, 10),
    n: num(e.n, 0, 500),
    g: num(e.g, -1e7, 1e7),
    bank: num(e.bank, 0, 1e8),
    broke: num(e.broke, 0, 10),
    d7: num(e.d7, 0, 7),
  };
}

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    if (url.pathname.startsWith('/r/')) return share(req, ctx);
    if (url.pathname !== '/api/event') return new Response('Not found', { status: 404 });
    if (req.method !== 'POST') return new Response(null, { status: 405, headers: { Allow: 'POST' } });
    const origin = req.headers.get('Origin');
    if (origin && origin !== ORIGIN) return new Response(null, { status: 403 });
    const body = await req.text();
    if (body.length > MAX_BYTES) return new Response(null, { status: 413 });
    const e = parse(body);
    if (!e) return new Response(null, { status: 400 });
    env.EVENTS.writeDataPoint({
      indexes: [e.t],
      blobs: [e.t, e.day, e.per, e.cat],
      doubles: [e.r, e.n, e.g, e.bank, e.broke, e.d7],
    });
    return new Response(null, { status: 204 });
  },
};
