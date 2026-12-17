"""Build docs/mocks/styles.html: five visual directions on the same two game screens.

Static mocks for choosing a direction. Real 2025 data, one fixed set of picks.
Uses only fonts that ship with macOS (and fallbacks); the chosen direction would
inline a subset woff2 before it goes into src/index.html.
"""
import html
import json
import math
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
D = json.load(open(ROOT / "data/prompts.json"))
PER = "2025"
PICKS = [0, 5, 11, 17, 23]  # same picks the test harness uses


def pnl(it):
    r, lev = it[3][PER]
    return max(-1000, 1000 * r * lev)


def money(v, sign=False):
    s = f"${abs(round(v)):,}"
    if sign:
        return ("+" if v >= 0 else "−") + s
    return ("−" if v < 0 else "") + s


def pct(r):
    return ("+" if r >= 0 else "−") + f"{abs(round(r * 100))}%"


esc = html.escape

rounds = []
for p in D["prompts"]:
    its = p["items"]
    mine = [its[j] for j in PICKS if j < len(its) and PER in its[j][3]]
    best = max((it for it in its if PER in it[3]), key=pnl)
    rounds.append({"q": p["q"], "mine": mine, "best": best})

R1 = rounds[0]
live = R1["mine"][:4]  # mid-round: four picks in, the fifth being typed
bank_mid = 10000 + sum(pnl(it) for it in live)
total = 10000 + sum(pnl(it) for r in rounds for it in r["mine"])
beat = 70
best3 = sorted(((r["best"], r, r["best"] in r["mine"]) for r in rounds), key=lambda x: -pnl(x[0]))[:3]


def lev(it):
    x = it[3][PER][1]
    return f'<span class="lev l{x}">{x}×</span>' if x > 1 else ""


def sq(it):
    v = pnl(it)
    if v < 0:
        return '<b class="l" title="loss">×</b>'
    return '<b class="w" title="3× deep cut">◆</b>' if it[3][PER][1] == 3 else '<b class="w" title="gain">■</b>'


def digits(s):
    return "".join(f"<i>{esc(c)}</i>" for c in s)


def barcode(seed):
    out, x = [], 0
    for k, c in enumerate(seed * 3):
        w = 1 + (ord(c) + k) % 3
        out.append(f'<rect x="{x}" width="{w}" height="34"/>')
        x += w + 1 + (ord(c) >> 1) % 2
    return f'<svg class="code" viewBox="0 0 {x} 34" preserveAspectRatio="none" aria-hidden="true">{"".join(out)}</svg>'


def guilloche():
    paths = []
    for k in range(7):
        pts = []
        for i in range(0, 361):
            t = i / 360 * 2 * math.pi * 6
            y = 18 + 9 * math.sin(t + k * 0.45) * math.cos(t / 6 + k * 0.3)
            pts.append(f"{i},{y:.2f}")
        paths.append(f'<polyline points="{" ".join(pts)}"/>')
    return f'<svg class="orn" viewBox="0 0 360 36" preserveAspectRatio="none" aria-hidden="true">{"".join(paths)}</svg>'


bins = [math.exp(-(((k - 14) / 5.2) ** 2) / 2) for k in range(30)]
dist = "".join(f'<i class="{"me" if k == 17 else ""}" style="height:{max(4, b * 100):.0f}%"></i>' for k, b in enumerate(bins))


def row(it):
    v, r = pnl(it), it[3][PER][0]
    c = "w" if v >= 0 else "l"
    return (f'<li class="{"up" if v >= 0 else "dn"}"><span class="tk">{esc(it[0])}</span>'
            f'<span class="nm">{esc(it[1])}{lev(it)}<small>{"▲" if r >= 0 else "▼"} {pct(r)}</small></span>'
            f'<span class="amt {c}">{money(v, True)}</span></li>')


def screens():
    play = f"""
<section class="scr play">
  <header class="mast"><span class="brand">Hindsight Rush</span>
    <span class="bank"><span class="lbl">Your money</span><b class="flap">{digits(money(bank_mid))}</b></span></header>
  {guilloche()}
  <div class="kickrow"><p class="kick">Round 1 of 5 · {PER}</p><span class="secs">22</span></div>
  <h2 class="cat">{esc(R1["q"])}</h2>
  <div class="clock"><i style="width:73%"></i></div>
  <div class="field"><span class="prompt">›</span>jack in th<span class="caret"></span></div>
  <ol class="picks">{"".join(row(it) for it in reversed(live))}</ol>
</section>"""
    grid = "".join(f'<div><span class="rq">{esc(r["q"])}</span><span class="sq">{"".join(sq(it) for it in r["mine"])}</span></div>' for r in rounds)
    bests = "".join(
        f'<li class="{"got" if got else ""}"><span class="tk">{esc(b[0])}</span><span class="nm">{esc(b[1])}{lev(b)}<small>{esc(r["q"])}</small></span>'
        f'<span class="amt">{"You got it" if got else "Missed"}</span></li>' for b, r, got in best3)
    gain = (total - 10000) / 10000
    end = f"""
<section class="scr end">
  <header class="mast"><span class="brand">Hindsight Rush</span>
    <span class="bank"><span class="lbl">Your money</span><b class="flap">{digits(money(total))}</b></span></header>
  {guilloche()}
  <p class="kick">Your $10,000 became</p>
  <p class="big w"><span class="flap">{digits(money(total))}</span></p>
  <p class="stamp">Filled {pct(gain)}</p>
  <div class="grid">{grid}</div>
  <h3 class="vs">Better than {beat}% of simulated players</h3>
  <div class="dist" aria-hidden="true">{dist}</div>
  <h3 class="sub">Best answer each round</h3>
  <ol class="picks best">{bests}</ol>
  {barcode("HSR" + str(round(total)))}
  <div class="btns"><button class="p">Copy result</button><button>Play again</button></div>
</section>"""
    return play + end


STYLES = [
    ("news", "1 · Newsprint", "The financial pages. Warm paper, ink, hairline rules, serif headlines with monospace tickers. A yellow highlighter marks your own picks. Calm and trustworthy; the restraint of NYT Games.",
     "Iowan Old Style / Palatino + ui-monospace"),
    ("desk", "2 · Night desk", "A trading terminal after hours. Amber monospace on black, dense aligned columns, a segmented clock, and a split-flap board for the bank that flips digit by digit. Amber on black reads as a pro tool from across the room.",
     "SF Mono / Menlo throughout"),
    ("cert", "3 · Certificate", "An engraved stock certificate. Banknote green ink on cream, a guilloche band (the wavy security pattern on banknotes), Didot numerals and copperplate small capitals. Your result reads like something worth framing.",
     "Didot / Bodoni 72 + Copperplate"),
    ("post", "4 · Poster", "A bold Swiss poster. One flat colour per round, huge condensed numerals for the clock and the bank, no borders or boxes at all. Loud, fast and very shareable as a screenshot.",
     "Avenir Next Condensed Heavy / Impact"),
    ("slip", "5 · Trade slip", "A brokerage trade confirmation on thermal paper. A narrow monospace column with a torn edge, dashed tear lines, a rubber stamp for your return and a barcode for the result. Every round is a printed ticket.",
     "Courier / SF Mono, uppercase"),
]

CSS = r"""
:root{color-scheme:light}
[hidden]{display:none!important}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:#e7e4dd;color:#222;font:15px/1.5 -apple-system,"Helvetica Neue",Arial,sans-serif}
.intro{max-width:1180px;margin:0 auto;padding:32px 24px 8px}
.intro h1{font:700 28px/1.1 Georgia,serif;margin:0 0 6px}
.intro p{margin:0;color:#555;max-width:70ch}
nav{position:sticky;top:0;z-index:5;background:#e7e4dd;border-bottom:1px solid #c9c4b8}
nav div{max-width:1180px;margin:0 auto;padding:10px 24px;display:flex;gap:8px;flex-wrap:wrap}
nav a{color:#222;text-decoration:none;border:1px solid #999;padding:4px 10px;font-size:13px}
nav a:hover{background:#222;color:#fff}
.style{max-width:1180px;margin:0 auto;padding:36px 24px;border-bottom:1px solid #c9c4b8;display:grid;grid-template-columns:280px 1fr;gap:28px;align-items:start}
.style>.about h2{font:700 22px/1.2 Georgia,serif;margin:0 0 8px}
.style>.about p{margin:0 0 10px;color:#444}
.style>.about code{font:12px ui-monospace,Menlo,monospace;color:#666}
.pair{display:flex;gap:24px;flex-wrap:wrap}
.scr{width:360px;padding:18px 18px 22px;position:relative;overflow:hidden;box-shadow:0 1px 0 #0002,0 10px 30px -12px #0004}
.scr p,.scr h2,.scr h3,.scr ol{margin:0}
.scr ol{list-style:none;padding:0}
.mast{display:flex;justify-content:space-between;align-items:end;gap:10px}
.bank{text-align:right}.bank .lbl{display:block}
.flap i{font-style:normal}
.kickrow{display:flex;justify-content:space-between;align-items:baseline}
.clock{position:relative}.clock i{display:block;height:100%}
.caret{display:inline-block;width:2px;height:1em;vertical-align:-2px;background:currentColor;margin-left:1px}
.prompt{display:none}
.picks li{display:grid;grid-template-columns:3.6em minmax(0,1fr) auto;gap:0 10px;align-items:baseline}
.picks small{display:block}
.lev{display:inline-block;font-size:10px;line-height:1;padding:2px 3px;margin-left:6px;vertical-align:2px}
.grid div{display:flex;justify-content:space-between;gap:10px}
.rq{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sq{white-space:nowrap;letter-spacing:.12em}
.dist{display:flex;align-items:end;gap:2px;height:64px}
.dist i{flex:1}
.btns{display:grid;grid-template-columns:1fr 1fr;gap:8px}
button{font:inherit;cursor:pointer;min-height:46px}
.orn,.stamp,.code{display:none}

/* 1 Newsprint */
.s-news .scr{background:#f4efe4;color:#1a1814;font-family:"Iowan Old Style",Palatino,Georgia,serif}
.s-news .w{color:#0d6a38}.s-news .l{color:#b0241c}
.s-news .mast{border-bottom:4px double #1a1814;padding-bottom:10px;margin-bottom:16px}
.s-news .brand{font-weight:700;font-size:24px;letter-spacing:-.02em}
.s-news .lbl,.s-news .kick{font:11px ui-monospace,Menlo,monospace;letter-spacing:.08em;text-transform:uppercase;color:#5b5447}
.s-news .bank b{font:700 22px ui-monospace,Menlo,monospace}
.s-news .secs{font:700 24px ui-monospace,Menlo,monospace}
.s-news .cat{font-size:32px;line-height:1.05;letter-spacing:-.02em;margin:2px 0 12px}
.s-news .clock{height:3px;background:#d3c9b5;margin-bottom:16px}.s-news .clock i{background:#1a1814}
.s-news .field{font-size:21px;border-bottom:2px solid #1a1814;padding:4px 0;margin-bottom:12px}
.s-news .picks{border-top:1px solid #1a1814}
.s-news .picks li{padding:7px 0;border-bottom:1px solid #d3c9b5}
.s-news .tk{font:12px ui-monospace,Menlo,monospace;color:#5b5447}
.s-news .picks small{font-size:13px;color:#5b5447}
.s-news .amt{font:700 15px ui-monospace,Menlo,monospace}
.s-news .lev{border:1px solid #1a1814;font-family:ui-monospace,Menlo,monospace}.s-news .lev.l3{background:#1a1814;color:#f4efe4}
.s-news .big{font:700 58px/1 ui-monospace,Menlo,monospace;letter-spacing:-.04em;margin:4px 0 14px}
.s-news .grid div{border-bottom:1px solid #d3c9b5;padding:3px 0;font-size:14px}
.s-news .vs,.s-news .sub{font-size:17px;margin:18px 0 8px}
.s-news .dist{border-bottom:1px solid #1a1814}.s-news .dist i{background:#d3c9b5}.s-news .dist i.me{background:#1a1814}
.s-news .best li.got{background:#f6e08a}
.s-news .best .amt{font:italic 400 14px Georgia,serif}
.s-news .btns{margin-top:18px}.s-news button{border:1px solid #1a1814;background:none;color:#1a1814;font-weight:700}.s-news button.p{background:#1a1814;color:#f4efe4}

/* 2 Night desk */
.s-desk .scr{background:#0b0a08;color:#ffb000;font:14px/1.45 "SF Mono",Menlo,Consolas,monospace}
.s-desk .w{color:#3ddc84}.s-desk .l{color:#ff6159}
.s-desk .mast{background:#ffb000;color:#0b0a08;margin:-18px -18px 16px;padding:8px 18px;align-items:center}
.s-desk .brand{font-weight:800;letter-spacing:.06em;text-transform:uppercase;font-size:13px}
.s-desk .lbl{font-size:10px;letter-spacing:.1em;text-transform:uppercase}
.s-desk .flap{display:inline-flex;gap:2px}
.s-desk .flap i{display:inline-block;min-width:.72em;text-align:center;background:linear-gradient(#1f1c17 0 49%,#000 49% 51%,#1a1713 51%);color:#f6ead0;padding:1px 2px;border-radius:2px;font-weight:700}
.s-desk .bank b{font-size:18px}
.s-desk .kick{font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:#a8761a}
.s-desk .secs{font-size:30px;font-weight:800;color:#f6ead0}
.s-desk .cat{font-size:24px;text-transform:uppercase;letter-spacing:.02em;font-weight:800;margin:2px 0 10px}
.s-desk .clock{height:10px;margin-bottom:16px;background:repeating-linear-gradient(90deg,#2a2419 0 14px,transparent 14px 17px)}
.s-desk .clock i{background:repeating-linear-gradient(90deg,#ffb000 0 14px,transparent 14px 17px)}
.s-desk .field{border:1px solid #ffb000;padding:9px 10px;color:#f6ead0;margin-bottom:12px}
.s-desk .prompt{display:inline;color:#ffb000;margin-right:8px}
.s-desk .caret{width:.6em;animation:blink 1s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
.s-desk .picks li{padding:6px 0;border-bottom:1px dashed #3a3020}
.s-desk .tk{color:#f6ead0;font-weight:700}
.s-desk .nm{color:#ffb000}
.s-desk .picks small{color:#a8761a;font-size:12px}
.s-desk .amt{font-weight:700}
.s-desk .lev{border:1px solid #a8761a;color:#a8761a}.s-desk .lev.l3{background:#ffb000;color:#0b0a08;border-color:#ffb000}
.s-desk .big{font-size:40px;margin:6px 0 14px}.s-desk .big .flap i{padding:4px 3px;color:#3ddc84}
.s-desk .grid div{font-size:13px;padding:2px 0}.s-desk .rq{color:#a8761a}
.s-desk .vs,.s-desk .sub{font-size:13px;text-transform:uppercase;letter-spacing:.06em;margin:18px 0 8px;color:#f6ead0}
.s-desk .dist{gap:3px}.s-desk .dist i{background:#3a3020}.s-desk .dist i.me{background:#ffb000}
.s-desk .best .amt{font-weight:400;color:#a8761a}.s-desk .best li.got .amt{color:#3ddc84}
.s-desk .btns{margin-top:16px}.s-desk button{background:none;border:1px solid #ffb000;color:#ffb000;text-transform:uppercase;letter-spacing:.08em;font-size:13px}.s-desk button.p{background:#ffb000;color:#0b0a08;font-weight:800}

/* 3 Certificate */
.s-cert .scr{background:#f5f0e1;color:#1d4d3a;font:15px/1.45 Baskerville,"Baskerville Old Face",Georgia,serif;outline:1px solid #1d4d3a;outline-offset:-8px;box-shadow:inset 0 0 0 10px #f5f0e1,inset 0 0 0 11px #1d4d3a80,0 10px 30px -12px #0004}
.s-cert .w{color:#1d6b3f}.s-cert .l{color:#9a2a1f}
.s-cert .orn{display:block;width:100%;height:30px;margin:8px 0 10px;fill:none;stroke:#1d4d3a;stroke-width:.45;opacity:.75}
.s-cert .mast{padding-top:6px}
.s-cert .brand{font:400 20px Copperplate,"Copperplate Gothic Light",serif;letter-spacing:.06em;text-transform:uppercase}
.s-cert .lbl,.s-cert .kick{font:11px Copperplate,"Copperplate Gothic Light",serif;letter-spacing:.14em;text-transform:uppercase;color:#4f6b5c}
.s-cert .bank b{font:400 22px Didot,"Bodoni 72","Bodoni MT",serif}
.s-cert .kickrow{text-align:center;display:block}.s-cert .kick{text-align:center}
.s-cert .secs{display:block;text-align:center;font:400 46px/1 Didot,"Bodoni 72",serif;margin:4px 0}
.s-cert .cat{font:italic 400 34px/1.05 Didot,"Bodoni 72",serif;text-align:center;margin:0 0 12px}
.s-cert .clock{height:5px;border:1px solid #1d4d3a;margin:0 30px 18px}.s-cert .clock i{background:#1d4d3a}
.s-cert .field{font:italic 20px Baskerville,Georgia,serif;border-bottom:1px solid #1d4d3a;padding:4px 2px;margin-bottom:14px;text-align:center}
.s-cert .picks li{padding:7px 0;border-bottom:1px dotted #1d4d3a80}
.s-cert .tk{font:10px Copperplate,serif;letter-spacing:.1em;color:#4f6b5c}
.s-cert .picks small{color:#4f6b5c;font-size:13px}
.s-cert .amt{font:400 17px Didot,"Bodoni 72",serif}
.s-cert .lev{border:1px solid #1d4d3a;font-family:Copperplate,serif}.s-cert .lev.l3{background:#1d4d3a;color:#f5f0e1}
.s-cert .end .kick{margin-top:4px}
.s-cert .big{font:400 62px/1 Didot,"Bodoni 72",serif;text-align:center;margin:6px 0 4px}
.s-cert .stamp{display:block;text-align:center;font:11px Copperplate,serif;letter-spacing:.16em;text-transform:uppercase;color:#4f6b5c;margin-bottom:14px}
.s-cert .grid{border:1px solid #1d4d3a;padding:8px 10px}.s-cert .grid div{font-size:14px;padding:1px 0}
.s-cert .vs,.s-cert .sub{font:400 12px Copperplate,serif;letter-spacing:.12em;text-transform:uppercase;text-align:center;margin:18px 0 8px}
.s-cert .dist i{background:#1d4d3a40}.s-cert .dist i.me{background:#1d4d3a}
.s-cert .best .amt{font:italic 14px Baskerville,serif}
.s-cert .btns{margin-top:18px}.s-cert button{background:none;border:3px double #1d4d3a;color:#1d4d3a;font:13px Copperplate,serif;letter-spacing:.12em;text-transform:uppercase}.s-cert button.p{background:#1d4d3a;color:#f5f0e1;border-color:#f5f0e1;outline:1px solid #1d4d3a}

/* 4 Poster */
.s-post .scr{color:#111;font:16px/1.35 "Helvetica Neue",Arial,sans-serif}
.s-post .play{background:#ff5a1f}.s-post .end{background:#ffd23f}
.s-post .w{color:#111}.s-post .l{color:#fff}
.s-post .brand{font:800 15px "Avenir Next Condensed","Helvetica Neue",Arial,sans-serif;text-transform:uppercase;letter-spacing:.02em}
.s-post .lbl{font-size:11px;font-weight:700;text-transform:uppercase}
.s-post .bank b{font:800 26px/1 "Avenir Next Condensed",Impact,sans-serif}
.s-post .kickrow{display:block;position:relative;margin-top:6px}
.s-post .kick{font-weight:700;font-size:13px;text-transform:uppercase}
.s-post .secs{display:block;font:800 150px/.8 "Avenir Next Condensed",Impact,sans-serif;letter-spacing:-.04em;margin:8px 0 0 -6px}
.s-post .cat{font:800 46px/.88 "Avenir Next Condensed",Impact,sans-serif;text-transform:uppercase;letter-spacing:-.01em;margin:8px 0 14px}
.s-post .clock{height:8px;background:#0002;margin-bottom:14px}.s-post .clock i{background:#111}
.s-post .field{font:700 24px "Helvetica Neue",Arial,sans-serif;background:#111;color:#ff5a1f;padding:10px 12px;margin-bottom:10px}
.s-post .picks li{padding:6px 0;grid-template-columns:3.4em minmax(0,1fr) auto}
.s-post .tk{font-weight:700;font-size:12px}
.s-post .nm{font-weight:700}
.s-post .picks small{font-size:13px;font-weight:400}
.s-post .amt{font:800 26px/1 "Avenir Next Condensed",Impact,sans-serif}
.s-post li.dn .nm,.s-post li.dn .tk,.s-post li.dn .amt{color:#fff}
.s-post .lev{background:#111;color:#fff;font-weight:700}
.s-post .end .kick{margin-top:14px}
.s-post .big{font:800 96px/.85 "Avenir Next Condensed",Impact,sans-serif;letter-spacing:-.04em;margin:6px 0 16px -3px}
.s-post .big.w{color:#111}
.s-post .grid div{font-weight:700;font-size:14px;padding:2px 0}
.s-post .sq .l{color:#c8102e}
.s-post .vs,.s-post .sub{font:800 22px/1 "Avenir Next Condensed",Impact,sans-serif;text-transform:uppercase;margin:18px 0 8px}
.s-post .dist i{background:#0003}.s-post .dist i.me{background:#111}
.s-post .best .amt{font:700 13px "Helvetica Neue",sans-serif;text-transform:uppercase}
.s-post .btns{margin-top:18px}.s-post button{background:none;border:0;border-bottom:4px solid #111;font-weight:800;text-transform:uppercase}.s-post button.p{background:#111;color:#ffd23f;border:0}

/* 5 Trade slip */
.s-slip .pair{background:#2f2d2a;padding:26px;gap:30px}
.s-slip .scr{background:#fbfbf7;color:#222;font:12.5px/1.5 "Courier New",Courier,ui-monospace,monospace;text-transform:uppercase;width:320px;box-shadow:0 14px 24px -10px #000a;margin-bottom:10px;overflow:visible}
.s-slip .scr::after{content:"";position:absolute;left:0;right:0;bottom:-9px;height:10px;background:linear-gradient(-45deg,transparent 6px,#fbfbf7 0) 0 0/12px 10px,linear-gradient(45deg,transparent 6px,#fbfbf7 0) 0 0/12px 10px}
.s-slip .w{color:#1b6e3a}.s-slip .l{color:#b3261e}
.s-slip .mast{display:block;text-align:center;border-bottom:1px dashed #222;padding-bottom:10px;margin-bottom:10px}
.s-slip .brand{display:block;font-weight:700;font-size:16px;letter-spacing:.2em}
.s-slip .bank{text-align:center;display:block;margin-top:4px}.s-slip .lbl{display:inline;margin-right:8px}.s-slip .bank b{font-size:15px}
.s-slip .kick{font-size:12px}
.s-slip .secs::before{content:"T−00:"}.s-slip .secs{font-weight:700}
.s-slip .cat{font:700 19px/1.2 "Courier New",Courier,monospace;margin:6px 0 8px;letter-spacing:.02em}
.s-slip .clock{height:12px;margin-bottom:12px;background:repeating-linear-gradient(90deg,#ddd 0 2px,transparent 2px 5px)}
.s-slip .clock i{background:repeating-linear-gradient(90deg,#222 0 2px,transparent 2px 5px)}
.s-slip .field{border:1px dashed #222;padding:8px;margin-bottom:10px;text-transform:none;font-size:15px}
.s-slip .prompt{display:inline;margin-right:6px}
.s-slip .picks{border-top:1px dashed #222}
.s-slip .picks li{padding:6px 0;border-bottom:1px dotted #999;grid-template-columns:3.6em minmax(0,1fr) auto}
.s-slip .tk{font-weight:700}
.s-slip .picks small{color:#555}
.s-slip .amt{font-weight:700}
.s-slip .lev{border:1px solid #222}.s-slip .lev.l3{background:#222;color:#fbfbf7}
.s-slip .end .kick{text-align:center}
.s-slip .big{font:700 40px/1.1 "Courier New",Courier,monospace;text-align:center;margin:4px 0}
.s-slip .stamp{display:block;width:max-content;margin:-4px auto 12px;border:3px solid #1b6e3a;color:#1b6e3a;font:700 18px "Courier New",monospace;padding:2px 10px;transform:rotate(-6deg);opacity:.85;letter-spacing:.08em}
.s-slip .grid{border-top:1px dashed #222;border-bottom:1px dashed #222;padding:6px 0}.s-slip .grid div{padding:1px 0}
.s-slip .vs,.s-slip .sub{font-size:12.5px;margin:14px 0 6px;font-weight:700}
.s-slip .dist{height:44px}.s-slip .dist i{background:repeating-linear-gradient(#bbb 0 2px,transparent 2px 4px)}.s-slip .dist i.me{background:#222}
.s-slip .best .amt{font-weight:400}
.s-slip .code{display:block;width:100%;height:34px;margin:14px 0 4px;fill:#222}
.s-slip .btns{margin-top:12px}.s-slip button{background:none;border:1px dashed #222;font:700 12.5px "Courier New",monospace;text-transform:uppercase}.s-slip button.p{background:#222;color:#fbfbf7;border-style:solid}
@media (max-width:900px){.style{grid-template-columns:1fr}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""

body = "".join(
    f'<section class="style s-{k}" id="{k}"><div class="about"><h2>{esc(t)}</h2><p>{esc(why)}</p><code>{esc(font)}</code></div>'
    f'<div class="pair">{screens()}</div></section>'
    for k, t, why, font in STYLES)
nav = "".join(f'<a href="#{k}">{esc(t)}</a>' for k, t, _, _ in STYLES)
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hindsight Rush · five style directions</title><style>{CSS}</style></head><body>
<div class="intro"><h1>Hindsight Rush: five style directions</h1>
<p>The same two screens in each style: mid-round in Restaurant chains, and the results. Real {PER} returns, the same picks every time; only the look changes. Fonts are the ones that ship with macOS; the chosen style gets an inlined font subset before it goes into the game.</p></div>
<nav><div>{nav}</div></nav>{body}
<script>function only(){{const h=location.hash.match(/^#only-(\\w+)/);document.querySelectorAll('.style').forEach(e=>e.hidden=!!h&&e.id!==h[1]);document.querySelector('.intro').hidden=document.querySelector('nav').hidden=!!h}}addEventListener('hashchange',only);only()</script></body></html>"""
out = pathlib.Path(__file__).with_name("styles.html")
out.write_text(page)
print("wrote", out)
