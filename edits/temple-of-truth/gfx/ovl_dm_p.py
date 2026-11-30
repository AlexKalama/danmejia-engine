"""Portrait (9:16) ports of the Temple-of-Truth alpha overlays (truth1-5, disclaimer) for the Temple Shorts.
Builds on ovl_dm.py / gx8.py / kit.py (never changes them).  Run with GFX_PORTRAIT=1 GFX_SAFE_CENTER=1.
Everything sits in the TOP BAND of the final 1080x1920 frame (x 192-888, y 300-560): in layout space (before the kit's
0.8447 scale about (888, 288)) that is x 64-888, y 302-610, centred on x 476.  The people are framed just below the band.
- truth_p(): the TRUTH 0n card centred: [rule] TRUTH 0n [rule] / Archivo line / Bodoni-H yellow word / 5-dot progress row,
  every word on the same spoken time as the 16:9 original (same Cue(name), same dur)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ovl_dm import *

CX = 476                     # layout x of the final frame's centre (540)
BX0, BX1 = 64, 888           # layout x of the safe column (final 192-888)
BY0, BY1 = 302, 610          # layout y of the top band (final 300-560)


def fy(y): return 288 + (y - 288) * .8447          # layout y -> final-frame y
def fx(x): return 888 + (x - 888) * .8447


def backing(top, bot, idn="bk", a=.68):
    """soft dark radial backing filling the band box (fades to 0 at the box edges, so it never shows outside it)"""
    return (f'<div class="a" id="{idn}" style="left:{BX0}px;top:{top:.0f}px;width:{BX1 - BX0}px;height:{bot - top:.0f}px;opacity:0;'
            f'background:radial-gradient(closest-side,rgba(0,0,0,{a}),rgba(0,0,0,{a * .72:.2f}) 50%,rgba(0,0,0,{a * .3:.2f}) 80%,rgba(0,0,0,0))"></div>')


# centred layout: the key word zooms about its own centre (the 16:9 original zooms from its left edge)
JS_C = r"""const keyInC=(s,t,d=.85)=>tl.fromTo(s,{opacity:0,scale:1.12,filter:"blur(18px)",letterSpacing:"0.10em",transformOrigin:"50% 75%"},{opacity:1,scale:1,filter:"blur(0px)",letterSpacing:"-0.02em",duration:d,ease:"expo.out"},t);
"""


def truth_p(name, num, ordinal, rows, out_lead=.8, min_hold=1.8, after_word=None, cy=458):
    """same signature/timing as ovl_dm.truth; output composition f'{name}_p'"""
    c = Cue(name); dur = c.dur
    out_t = dur - out_lead
    o = spoken(c, ordinal); t_lab = max(0, (o[0] if o else .1) - .12)
    cap = out_t - min_hold
    words = [w for r in rows for w in r]
    idx = o[2] + 1 if o else 0; st = []
    if after_word:
        a = spoken(c, after_word, idx); idx = a[2] + 1 if a else len(c.W)
    for w in words:
        m = spoken(c, w[0], idx)
        if m: st.append(m[0]); idx = m[2] + 1
        else: st.append(None)
    t0 = st[0] if st[0] is not None else cap
    t0 = max(min(t0, cap), t_lab + .5)
    T = []; prev = t0 - .1
    for k, s in enumerate(st):
        t = t0 if k == 0 else (min(max(s, prev + .08), cap + .3) if s is not None else prev + .1)
        T.append(round(max(t, prev + .08 if k else t), 3)); prev = T[-1]

    SZ = {"ar": 60, "bh": 96}
    rows = [[(w[0], w[1], w[2], w[3], (w[4] * 60 / 40 if len(w) > 4 else SZ[w[1]])) for w in r] for r in rows]
    LAB, GAP_L, GAP_D, DOT = 26, 22, 26, 11
    hs = [max(sz * (.95 if f == "bh" else .9) for _, f, _, _, sz in row) for row in rows]
    H = LAB + GAP_L + sum(hs) + 4 * (len(rows) - 1) + GAP_D + DOT
    top = cy - H / 2; bot = top + H
    assert top >= BY0 - 2 and bot <= BY1 + 6, (name, top, bot)
    print(f"{name}_p block layout y {top:.0f}-{bot:.0f} -> final {fy(top):.0f}-{fy(bot):.0f}", flush=True)

    body = [backing(max(top - 34, BY0), bot + 22)]
    # label line: [rule] TRUTH 0n [rule], centred on CX
    body.append(f'<div class="a mm y sh" id="lab" style="left:{BX0}px;width:{BX1 - BX0}px;top:{top:.0f}px;font-size:{LAB}px;line-height:1;'
                f'text-align:center;white-space:nowrap;padding-left:.24em;box-sizing:border-box">TRUTH {num:02d}</div>')
    ry = top + LAB * .5 - 1
    body.append(f'<div class="rule" id="lru" style="left:{CX - 128 - 64}px;top:{ry:.0f}px;width:64px;transform-origin:right;box-shadow:0 0 10px rgba(255,227,0,.55)"></div>')
    body.append(f'<div class="rule" id="rru" style="left:{CX + 128}px;top:{ry:.0f}px;width:64px;transform-origin:left;box-shadow:0 0 10px rgba(255,227,0,.55)"></div>')
    # words
    body.append(f'<div class="a" id="blk" style="left:{BX0}px;width:{BX1 - BX0}px;top:{top + LAB + GAP_L:.0f}px">')
    n = 0
    for r, row in enumerate(rows):
        w = sum(tw(wd, f, sz) for wd, f, _, _, sz in row) + 16 * (len(row) - 1)
        if w > 780: print(f"WARN {name}_p: row {r} width {w:.0f} > 780", flush=True)
        body.append(f'<div class="row" id="r{r}" style="display:flex;justify-content:center;align-items:baseline;gap:16px;white-space:nowrap;'
                    f'height:{hs[r]:.0f}px;margin-top:{0 if r == 0 else 4}px">')
        for wd, f, col, key, sz in row:
            # the key-word glow is kept inside the safe column (16:9 original: 156 % of the word width)
            body.append(token(f"w{n}", wd, f, round(sz), col, key).replace("left:-28%;top:-55%;width:156%;height:210%",
                                                                           "left:-9%;top:-50%;width:118%;height:200%")); n += 1
        body.append('</div>')
    body.append('</div>')
    # 5-dot progress row under the words
    dy = bot - DOT; dx0 = CX - (4 * 26 + DOT) / 2
    for k in range(5):
        on = k == num - 1
        body.append(f'<div class="a dot" id="d{k}" style="left:{dx0 + k * 26:.0f}px;top:{dy:.0f}px;width:{DOT}px;height:{DOT}px;border-radius:50%;'
                    f'{"background:" + Y + ";box-shadow:0 0 12px 2px rgba(255,227,0,.7)" if on else "border:1.5px solid rgba(255,255,255,.6);box-sizing:border-box"}"></div>')

    js = [JS_OV + JS_C,
          f'tl.fromTo("#bk",{{opacity:0}},{{opacity:1,duration:.6,ease:"power2.out"}},{t_lab:.3f});',
          f'tl.fromTo("#lab",{{opacity:0,letterSpacing:"0.62em",paddingLeft:"0.62em",filter:"blur(10px)"}},'
          f'{{opacity:1,letterSpacing:"0.24em",paddingLeft:"0.24em",filter:"blur(0px)",duration:1.0,ease:"expo.out"}},{t_lab:.3f});',
          f'grow("#lru,#rru",{t_lab + .2:.3f},.7);',
          f'tl.fromTo(".dot",{{opacity:0,scale:0}},{{opacity:1,scale:1,duration:.45,ease:"back.out(2.4)",stagger:.06}},{t_lab + .3:.3f});',
          f'tl.fromTo("#d{num - 1}",{{scale:1}},{{scale:1.7,duration:.22,yoyo:true,repeat:1,ease:"power2.out"}},{t_lab + .75:.3f});']
    k = 0
    for row in rows:
        for wd, f, col, key, sz in row:
            t = T[k]
            js.append(f'keyInC("#w{k}",{t - .05:.3f});bloom("#w{k} .kg",{t:.3f});sheen("#w{k} .shn",{t + .6:.3f});' if key
                      else f'flip("#w{k}",{t - .06:.3f},"-0.02em",.7);')
            k += 1
    js.append(f'tl.fromTo("#blk",{{y:3}},{{y:-5,duration:{dur:.3f},ease:"sine.inOut"}},0);')
    js.append(f'tl.to("#blk .row,#lab,#lru,#rru,.dot",{{opacity:0,filter:"blur(12px)",y:-8,duration:.42,ease:"power2.in",stagger:.02}},{out_t - .05:.3f});')
    js.append(f'tl.to("#bk",{{opacity:0,duration:.45,ease:"power2.in"}},{out_t:.3f});')
    end = out_t - .05 + .42 + .02 * (len(rows) + 3 + 5)
    assert end <= dur, (name, end, dur)
    print(f"{name}_p", "label", t_lab, "words", list(zip([w[0] for w in words], T)), "out", out_t, "dur", dur, flush=True)
    write(f"{name}_p", "".join(body), "\n".join(js), dur, alpha=True)
