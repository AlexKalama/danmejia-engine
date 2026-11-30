"""Vertical (9:16) versions of the book-doc dynamic-text overlays (alpha MOV), for the Shorts.
Same look and timing as g_text.py (styles big / giant / quote / stack, word-synced through Cue(name)),
re-laid out for a 1080x1920 frame: a 760 px column centred on x 476, block centred around y ~700,
everything inside the safe box x 64-888 / y 288-1150, nothing in the caption band y 1180-1500.
Long lines wrap / split into more lines instead of shrinking (body text stays >= ~60 px).
Run:  cd gfx && GFX_PORTRAIT=1 PATH=$HOME/.local/bin:$PATH python3 v_text.py [tx_name ...] [--no-render]
Writes gfx/v_<name>/index.html, out/v_<name>.mov, qa/v_<name>.jpg."""
import sys, os, json
if os.environ.get("GFX_PORTRAIT") != "1":
    sys.exit("run with GFX_PORTRAIT=1 (portrait kit canvas)")
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from kit import *
from g_text import (ADV, tw, Timer, fill_times, out_len, scrim, finish, phrases, key_words, smart, render_one, _nz)
from html import escape

CX = 476            # centre of the safe column
COLW = 760          # text column width
CY = 700            # vertical centre of the block
TOP_MIN, BOT_MAX = 300, 1140     # text block limits (safe box y 288-1150)
SCRIM_TOP, SCRIM_BOT = 210, 1175  # the soft scrim stays out of the caption band

NAMES = ("tx_you_feel_like_you_made_it tx_something_almost_nobody_warn tx_starts_feeling_normal tx_newer_bigger_better "
         "tx_what_our_minds_have_stopped tx_the_extraordinary_became_nor tx_mistake_adaptation_for_absen "
         "tx_the_person_didn_t_necessaril tx_maybe_attention_disappears tx_abundance_feel_like_scarcity tx_more_more_more "
         "tx_why_do_i_want_this tx_see_what_is_already_here_whi tx_was_there_ever_a_version_of tx_don_t_become_blind_to_your_l "
         "tx_physically_here_mentally_som tx_is_something_actually_missin tx_treating_the_present_like_a "
         "tx_you_just_stopped_noticing_wh tx_this_is_your_life").split()


# ---------------------------------------------------------------- line fitting for the narrow column
def splitn(words, n, width):
    """split a list of items into n consecutive groups minimising the widest group (width(list) -> px)"""
    best = None
    def rec(st, k, acc):
        nonlocal best
        if k == 1:
            g = acc + [words[st:]]; m = max(width(x) for x in g)
            if best is None or m < best[0]: best = (m, g)
            return
        for e in range(st + 1, len(words) - k + 2):
            rec(e, k - 1, acc + [words[st:e]])
    rec(0, n, [])
    return best[1]


def wrap(txt, font, ls, n):
    w = txt.split()
    if n >= len(w): return [[x] for x in w]
    return splitn(w, n, lambda g: tw(" ".join(g), font, 1, ls))


def fit(txt, font, ls, cap, floor, maxw=COLW, maxn=4):
    """fewest lines whose size reaches `floor` (capped at `cap`); else the biggest option. -> (size, [lines])"""
    best = None
    for n in range(1, min(maxn, len(txt.split())) + 1):
        L = [" ".join(g) for g in wrap(txt, font, ls, n)]
        s = min(cap, maxw / max(tw(l, font, 1, ls) for l in L))
        if s >= floor: return int(s), L
        if best is None or s > best[0] + .5: best = (s, L)
    return int(best[0]), best[1]


def block_top(H):
    top = CY - H / 2
    return max(TOP_MIN, min(top, BOT_MAX - H))


def vscrim(cy, w, h, a=.55):
    """soft scrim centred on the column, clamped above the caption band"""
    t, b = max(SCRIM_TOP, cy - h / 2), min(SCRIM_BOT, cy + h / 2)
    return scrim(CX, (t + b) / 2, min(w, 1080), b - t, a=a)


def blk(cy):
    return f'<div class="a" id="blk" style="left:0;top:0;width:1080px;height:1920px;transform-origin:{CX}px {cy:.0f}px">'


def row(top, inner, idn=None, extra=""):
    """a centred row on the column; flex so an over-wide line still overflows evenly around x 476"""
    i = f' id="{idn}"' if idn else ""
    return (f'<div class="a"{i} style="left:{CX - COLW / 2:.0f}px;width:{COLW}px;top:{top:.0f}px;display:flex;'
            f'justify-content:center;{extra}">{inner}</div>')


# ---------------------------------------------------------------- styles
def v_big(name, c, lines, tm, od):
    """white YU set-up (wrapped, lands as one) + yellow BodoniH key lines, each landing on its words"""
    l1 = lines[0]; key = " ".join(lines[1:])
    s1, w1 = fit(l1, "YU", -.03, 64, 60, maxn=3)
    sy, ys = fit(key, "BH", -.02, 130, 92, maxw=COLW - 36, maxn=4)   # italic overhang
    t1 = tm.line(l1); ty = [tm.line(y) for y in ys]
    T = fill_times([list(t1)] + [list(t) for t in ty], c.dur, od)
    h1 = s1 * .92 * len(w1); gap = -sy * .02; hy = sy * .95
    H = h1 + gap + hy * len(ys) + (len(ys) - 1) * (-sy * .04)
    top = block_top(H); mid = top + H / 2
    W = max([tw(l, "YU", s1, -.03) for l in w1] + [tw(y, "BH", sy, -.02) for y in ys])
    body = [vscrim(mid + 6, W + 380, H + 380), blk(mid)]
    body.append(f'<div class="a" style="left:{CX - COLW / 2:.0f}px;width:{COLW}px;top:{top:.0f}px;display:flex;flex-direction:column;align-items:center">')
    body.append(f'<div class="yu w" id="l1" style="font-size:{s1}px;white-space:nowrap;text-align:center;opacity:0">'
                + "<br>".join(escape(l) for l in w1) + '</div>')
    for k, y in enumerate(ys):
        mt = gap if k == 0 else -sy * .04
        body.append(f'<div class="bh y" id="y{k}" style="font-size:{sy}px;white-space:nowrap;margin-top:{mt:.0f}px;opacity:0;'
                    f'text-shadow:0 10px 30px rgba(0,0,0,.62),0 3px 8px rgba(0,0,0,.38)">{escape(y)}</div>')
    body.append('</div></div>')
    js = [f'riseIn("#l1",{T[0][0]:.3f});'] + [f'zoomY("#y{k}",{T[k + 1][0]:.3f});' for k in range(len(ys))]
    lay = f"white {s1}px x{len(w1)} / yellow {sy}px x{len(ys)}"
    return finish(name, "".join(body), js, c.dur, od, T[0][0]), T, lay, (top, top + H)


def v_giant(name, c, lines, tm, od):
    """Archivo expanded lines (white, last original line yellow paper texture), each part lands on its words.
    Every original line may split into 1-3 parts; the split set with the biggest uniform size wins."""
    import itertools
    opts = []
    for ln in lines:
        nw = len(ln.split())
        opts.append([[" ".join(g) for g in wrap(ln, "Ar", -.02, n)] for n in range(1, min(3, nw) + 1)])
    cand = []
    for combo in itertools.product(*opts):
        L = [p for parts in combo for p in parts]
        mw = max(tw(t, "Ar", 1, -.02) for t in L)
        cand.append((min(200, (COLW - 20) / mw, 760 / (.88 * len(L) + .34)), L, combo))
    top_s = max(x[0] for x in cand)       # fewest lines within 8 % of the biggest size, then the biggest
    best = min((x for x in cand if x[0] >= top_s * .92), key=lambda x: (len(x[1]), -x[0]))
    size = int(best[0]); combo = best[2]
    L = []
    for k, parts in enumerate(combo):
        L += [(p, k == len(lines) - 1) for p in parts]
    T = fill_times([list(tm.line(t)) for t, _ in L], c.dur, od)
    lh = size * .88; H = lh * len(L); rgap = max(40, size * .30); HT = H + rgap + 3
    top = block_top(HT); mid = top + HT / 2
    W = max(tw(t, "Ar", size, -.02) for t, _ in L)
    body = [vscrim(mid + 10, W + 420, HT + 460), blk(mid)]
    for k, (t, y) in enumerate(L):
        cls = "tx" if y else "w"
        body.append(row(top + k * lh, f'<span class="ar {cls}" style="font-size:{size}px;display:inline-block;white-space:nowrap;line-height:.88">{escape(t)}</span>',
                        f"g{k}", "opacity:0;filter:drop-shadow(0 10px 26px rgba(0,0,0,.5))"))
    rt = top + H + rgap
    body.append(f'<div class="rule" id="rl" style="left:{CX - 90}px;top:{rt:.0f}px;width:180px;height:3px;transform-origin:center"></div></div>')
    js = [f'land("#g{k}",{T[k][0]:.3f});' for k in range(len(L))]
    js.append(f'tl.fromTo("#rl",{{scaleX:0,opacity:0}},{{scaleX:1,opacity:1,duration:.6,ease:"expo.out"}},{T[-1][0]:.3f});')
    return finish(name, "".join(body), js, c.dur, od, T[0][0]), T, f"Archivo {size}px x{len(L)} lines", (top, rt + 3)


def v_quote(name, c, lines, tm, od):
    """Bodoni 72 italic, phrase by phrase on time; each original line wraps into rows of whole phrases"""
    keys = key_words(lines[1], c) if len(lines) > 1 else set()
    P = []                                       # (line index, phrase)
    for li, ln in enumerate(lines): P += [(li, p) for p in phrases(ln)]
    T = fill_times([list(tm.line(p)) for _, p in P], c.dur, od)
    pw = lambda g: tw(" ".join(p for _, p in g), "B72", 1, -.01)
    size, R = 72, None
    for size in range(72, 57, -2):
        R = []                                   # rows: list of (phrase index list)
        ok = True
        for li in range(len(lines)):
            idx = [k for k, (pl, _) in enumerate(P) if pl == li]
            n = 1
            while True:
                g = splitn(idx, n, lambda grp: pw([P[k] for k in grp])) if n > 1 else [idx]
                if max(pw([P[k] for k in grp]) for grp in g) * size <= COLW or n >= len(idx): break
                n += 1
            if max(pw([P[k] for k in grp]) for grp in g) * size > COLW: ok = False
            R += g
        if ok and len(R) <= 5: break
    lh = size * 1.16; H = lh * len(R); top = block_top(H); mid = top + H / 2
    W = max(pw([P[k] for k in g]) * size for g in R)
    body = [vscrim(mid, W + 380, H + 360), blk(mid)]
    for r, g in enumerate(R):
        segs = []
        for k in g:
            li, p = P[k]
            ws = [f'<span class="y">{escape(x)}</span>' if li > 0 and _nz(x) in keys else escape(x) for x in p.split()]
            segs.append(f'<span id="p{k}" style="display:inline-block;opacity:0;text-shadow:0 4px 22px rgba(0,0,0,.5)">{" ".join(ws)}</span>')
        body.append(row(top + r * lh, f'<div class="b72 w" style="font-size:{size}px;line-height:1.16;white-space:nowrap">{" ".join(segs)}</div>'))
    body.append("</div>")
    js = [f'riseIn("#p{k}",{T[k][0]:.3f},.55);' for k in range(len(P))]
    return finish(name, "".join(body), js, c.dur, od, T[0][0]), T, f"Bodoni72 {size}px x{len(R)} rows", (top, top + H)


def v_stack(name, c, lines, tm, od):
    """stacked YU white words (110 px), last line BodoniH yellow; over-wide lines split, each part lands on its words"""
    sw0, sy0 = 110, int(110 * ADV["YU"]["_cap"] / ADV["BH"]["_cap"] * 1.08)
    wl = [fit(l, "YU", -.03, sw0, 96, maxn=3) for l in lines[:-1]]
    sw = min(s for s, _ in wl) if wl else sw0
    sy, ylines = fit(lines[-1], "BH", -.02, sy0, 100, maxw=COLW - 36, maxn=4)
    sy = min(sy, int(sw * sy0 / sw0))
    sw = min(sw, max(90, int(sy * sw0 / sy0)))     # keep the yellow cap height at or above the white
    L = [(p, False) for _, ps in wl for p in ps] + [(l, True) for l in ylines]
    T = fill_times([list(tm.line(l)) for l, _ in L], c.dur, od)
    hs = [sy * .92 if y else sw * .92 for _, y in L]; H = sum(hs) + 10
    top = block_top(H); mid = top + H / 2
    W = max(tw(l, "BH", sy, -.02) if y else tw(l, "YU", sw, -.03) for l, y in L)
    body = [vscrim(mid, W + 380, H + 420), blk(mid)]
    y0 = top; first_y = True
    for k, (l, yl) in enumerate(L):
        if yl:
            if first_y: y0 += 10; first_y = False
            body.append(row(y0, f'<div class="bh y" style="font-size:{sy}px;white-space:nowrap;text-shadow:0 10px 30px rgba(0,0,0,.62),0 3px 8px rgba(0,0,0,.38)">{escape(l)}</div>',
                            f"s{k}", "opacity:0"))
        else:
            body.append(row(y0, f'<div class="yu w" style="font-size:{sw}px;white-space:nowrap;text-shadow:0 4px 22px rgba(0,0,0,.45)">{escape(l)}</div>',
                            f"s{k}", "opacity:0"))
        y0 += hs[k]
    body.append("</div>")
    js = [(f'zoomY("#s{k}",{T[k][0]:.3f});' if L[k][1] else f'riseIn("#s{k}",{T[k][0]:.3f});') for k in range(len(L))]
    return finish(name, "".join(body), js, c.dur, od, T[0][0]), T, f"white {sw}px / yellow {sy}px x{len(L)} lines", (top, top + H)


STYLES = dict(big=v_big, giant=v_giant, quote=v_quote, stack=v_stack)


def build(name, verbose=True):
    c = Cue(name); lines = [smart(l.strip()) for l in c.text.split("|") if l.strip()]
    tm = Timer(c)
    for l in lines: tm.line(l)
    od = out_len(tm, c); tm = Timer(c)
    vn, T, lay, (t, b) = STYLES[c.style]("v_" + name, c, lines, tm, od)
    if verbose:
        print(f"v_{name:34s} {c.style:5s} dur {c.dur:.2f} out {od:.2f} {lay:34s} y {t:.0f}-{b:.0f} lands "
              + " ".join(f"{x[0]:.2f}" for x in T), flush=True)
    if t < TOP_MIN - 1 or b > BOT_MAX + 1: print("  ! block leaves the safe box", name, t, b)
    return vn


def bbox(name, t=None):
    """bounding box of the solid text (alpha > 0.85) at time t (default: just before the out) -> (x0, y0, x1, y1)"""
    import subprocess
    m = json.load(open(os.path.join(HERE, name, "meta.json")))
    t = m["dur"] - .6 if t is None else t
    raw = subprocess.run(["/Users/aktorking/.local/bin/ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", os.path.join(HERE, "out", name + ".mov"),
                          "-frames:v", "1", "-vf", "alphaextract,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    Wd, Hd = 1080, 1920
    if len(raw) < Wd * Hd: return None
    th = bytes([1 if v > 216 else 0 for v in range(256)])
    rows = [k for k in range(Hd) if any(raw[k * Wd:(k + 1) * Wd].translate(th))]
    if not rows: return None
    cols = [x for x in range(Wd) if any(raw[x::Wd].translate(th)[rows[0]:rows[-1] + 1])]
    return cols[0], rows[0], cols[-1], rows[-1]


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    todo = a or NAMES
    for n in todo: build(n)
    if "--no-render" not in sys.argv:
        for n in todo:
            if render_one("v_" + n):
                print(stills("v_" + n), "text bbox", bbox("v_" + n), flush=True)
