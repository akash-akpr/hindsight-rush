// A tiny two-colour rasteriser for the share card: anti-aliased polygon fills into one
// "ink" channel (0 = paper colour, 1 = ink colour), saved as a 4-bit palette PNG.
// No libraries and no fonts: text comes from the outlines in glyphs.js.
import { CAP, GLYPHS } from './glyphs.js';

const SUB = 4; // sample rows per pixel row, for smooth edges

export class Canvas {
  constructor(w, h) {
    this.w = w;
    this.h = h;
    this.a = new Float32Array(w * h);
    this.cov = new Float32Array(w + 2);
  }

  // Fill polygons (flat [x0,y0,x1,y1,...] lists in pixels, y down) with the non-zero rule.
  // v = 1 paints ink, v = 0 paints paper; o is the opacity.
  fill(polys, v = 1, o = 1) {
    const E = [];
    let y0 = Infinity, y1 = -Infinity, x0 = Infinity, x1 = -Infinity;
    for (const p of polys) {
      const n = p.length;
      for (let i = 0; i < n; i += 2) {
        const ax = p[i], ay = p[i + 1], bx = p[(i + 2) % n], by = p[(i + 3) % n];
        x0 = Math.min(x0, ax); x1 = Math.max(x1, ax);
        if (ay === by) continue;
        const up = ay < by, ya = up ? ay : by, yb = up ? by : ay, xa = up ? ax : bx;
        E.push({ ya, yb, xa, k: (up ? bx - ax : ax - bx) / (yb - ya), d: up ? 1 : -1 });
        y0 = Math.min(y0, ya); y1 = Math.max(y1, yb);
      }
    }
    if (!E.length) return;
    E.sort((p, q) => p.ya - q.ya);
    const { w, h, a, cov } = this;
    const r0 = Math.max(0, Math.floor(y0)), r1 = Math.min(h - 1, Math.ceil(y1));
    const c0 = Math.max(0, Math.floor(x0)), c1 = Math.min(w - 1, Math.ceil(x1));
    // Active edges, and each sample row's crossings, in reused buffers: no allocation per row.
    const act = [], xs = new Float64Array(E.length), ds = new Int8Array(E.length);
    let next = 0;
    for (let y = r0; y <= r1; y++) {
      this.lo = w; this.hi = -1;
      for (let s = 0; s < SUB; s++) {
        const sy = y + (s + 0.5) / SUB;
        while (next < E.length && E[next].ya <= sy) act.push(E[next++]);
        let n = 0;
        for (let j = 0; j < act.length; j++) {
          const e = act[j];
          if (e.yb <= sy) { act[j--] = act[act.length - 1]; act.pop(); continue; }
          // insertion sort by x: rows cross only a handful of edges
          const x = e.xa + (sy - e.ya) * e.k;
          let m = n++;
          while (m > 0 && xs[m - 1] > x) { xs[m] = xs[m - 1]; ds[m] = ds[m - 1]; m--; }
          xs[m] = x; ds[m] = e.d;
        }
        let wind = 0, start = 0;
        for (let m = 0; m < n; m++) {
          const was = wind;
          wind += ds[m];
          if (was === 0 && wind !== 0) start = xs[m];
          else if (was !== 0 && wind === 0) this.span(start, xs[m]);
        }
      }
      if (this.hi < 0) continue;
      const row = y * w, hi = Math.min(c1, this.hi);
      for (let i = Math.max(c0, this.lo); i <= hi; i++) {
        const c = Math.min(1, cov[i]) * o;
        cov[i] = 0;
        if (c > 0) a[row + i] += (v - a[row + i]) * c;
      }
      cov[hi + 1] = 0;
    }
  }

  span(xa, xb) {
    const { cov, w } = this;
    xa = Math.max(0, xa); xb = Math.min(w, xb);
    if (xb <= xa) return;
    const ia = Math.floor(xa), ib = Math.floor(xb);
    if (ia < this.lo) this.lo = ia;
    if (ib > this.hi) this.hi = ib;
    if (ia === ib) { cov[ia] += (xb - xa) / SUB; return; }
    cov[ia] += (ia + 1 - xa) / SUB;
    for (let i = ia + 1; i < ib; i++) cov[i] += 1 / SUB;
    if (ib < w) cov[ib] += (xb - ib) / SUB;
  }

  rect(x, y, w, h, v = 1, o = 1) {
    this.fill([[x, y, x + w, y, x + w, y + h, x, y + h]], v, o);
  }

  // A thick polyline: one quad per segment plus a round cap at every point.
  line(pts, width, v = 1) {
    const r = width / 2, polys = [];
    for (let i = 0; i + 3 < pts.length; i += 2) {
      const [ax, ay, bx, by] = pts.slice(i, i + 4), len = Math.hypot(bx - ax, by - ay) || 1;
      const nx = (-(by - ay) / len) * r, ny = ((bx - ax) / len) * r;
      polys.push([ax + nx, ay + ny, bx + nx, by + ny, bx - nx, by - ny, ax - nx, ay - ny]);
    }
    // Caps go in a second fill: wound the other way, they would cancel the segments they overlap.
    this.fill(polys, v);
    this.fill(Array.from({ length: pts.length / 2 }, (_, i) => circle(pts[2 * i], pts[2 * i + 1], r)), v);
  }

  // Text in the card font. size is the em size in px; y is the baseline.
  text(str, x, y, size, { align = 'left', v = 1, track = 0 } = {}) {
    const k = size / 1000, wd = measure(str, size, track);
    let pen = align === 'right' ? x - wd : align === 'center' ? x - wd / 2 : x;
    for (const ch of str) {
      const g = GLYPHS[ch] || GLYPHS['?'];
      const polys = g[1].map(c => c.map((n, i) => (i % 2 ? y - n * k : pen + n * k)));
      if (polys.length) this.fill(polys, v);
      pen += g[0] * k + track * size;
    }
    return wd;
  }

  // The image as a PNG: palette of 256 steps from paper to ink.
  // 4 bits a pixel (16 steps): half the bytes to compress of 8 bits, which keeps the
  // Worker well inside its CPU budget, and still smooth edges at chat-preview sizes.
  async png(paper, ink) {
    const { w, h, a } = this, bw = Math.ceil(w / 2), raw = new Uint8Array((bw + 1) * h);
    const q = i => (i < a.length ? Math.max(0, Math.min(15, (a[i] * 15 + 0.5) | 0)) : 0);
    for (let y = 0; y < h; y++) {
      const o = y * (bw + 1), r = y * w;
      for (let x = 0; x < bw; x++) raw[o + 1 + x] = (q(r + 2 * x) << 4) | (2 * x + 1 < w ? q(r + 2 * x + 1) : 0);
    }
    const plte = new Uint8Array(48);
    for (let i = 0; i < 16; i++) for (let c = 0; c < 3; c++) plte[i * 3 + c] = Math.round(paper[c] + (ink[c] - paper[c]) * (i / 15));
    const z = new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new CompressionStream('deflate'))).arrayBuffer());
    const ihdr = new Uint8Array(13), dv = new DataView(ihdr.buffer);
    dv.setUint32(0, w); dv.setUint32(4, h); ihdr.set([4, 3, 0, 0, 0], 8);
    return concat([new Uint8Array([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ihdr), chunk('PLTE', plte), chunk('IDAT', z), chunk('IEND', new Uint8Array(0))]);
  }
}

export const CAP_EM = CAP / 1000;

export function measure(str, size, track = 0) {
  let n = 0, wd = 0;
  for (const ch of str) { wd += (GLYPHS[ch] || GLYPHS['?'])[0]; n++; }
  return (wd * size) / 1000 + Math.max(0, n - 1) * track * size;
}

function circle(cx, cy, r) {
  const p = [], n = Math.max(12, Math.ceil(r * 1.5));
  for (let i = 0; i < n; i++) p.push(cx + r * Math.cos((2 * Math.PI * i) / n), cy + r * Math.sin((2 * Math.PI * i) / n));
  return p;
}

const CRC = new Uint32Array(256).map((_, n) => {
  let c = n;
  for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
  return c;
});

function chunk(type, data) {
  const out = new Uint8Array(12 + data.length), dv = new DataView(out.buffer);
  dv.setUint32(0, data.length);
  for (let i = 0; i < 4; i++) out[4 + i] = type.charCodeAt(i);
  out.set(data, 8);
  let c = 0xffffffff;
  for (let i = 4; i < 8 + data.length; i++) c = CRC[(c ^ out[i]) & 255] ^ (c >>> 8);
  dv.setUint32(8 + data.length, (c ^ 0xffffffff) >>> 0);
  return out;
}

function concat(parts) {
  const out = new Uint8Array(parts.reduce((n, p) => n + p.length, 0));
  let o = 0;
  for (const p of parts) { out.set(p, o); o += p.length; }
  return out;
}
