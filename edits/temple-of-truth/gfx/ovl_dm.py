"""Shared builders for the Temple-of-Truth overlays ash / disclaimer / truth1-5 / energy / arising / punish / anchor / kid / breathkey.
Builds on kit.py + gx8.py (never changes them).  All alpha 1920x1080.
- kinetic(): stacked left-third dynamic text (x 110-650, y 260-780), every token lands on its spoken word with a 3D flip-up,
  blur and tracking settle; the Bodoni-H key word zooms in with a glow bloom and a light sheen.
- truth(): the TRUTH 0n chapter card family at top-left (label, rule, 5-dot progress row, Archivo line + one Bodoni-H word)."""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gx8 import *
from html import escape

_src = open("/Users/aktorking/Downloads/danmejia-engine/edits/book-doc/gfx/g_text.py").read()
ADV = json.loads(re.search(r"ADV = json.loads\(r'''(.*?)'''\)", _src, re.S).group(1))
FONT = {"yu": ("YU", -.03), "bh": ("BH", -.02), "ar": ("Ar", -.02)}


def tw(txt, font, size):
    f, ls = FONT[font]; a = ADV[f]
    return size * sum(a.get(ch, .6) + ls for ch in txt)


def nz(w): return re.sub(r"[^a-z0-9]", "", w.lower().replace("’", "'"))


def spoken(c, word, start=0):
    """(start, end, index) of the first spoken word equal to word at or after index start, else None"""
    for i in range(start, len(c.W)):
        if nz(c.W[i][0]) == nz(word): return c.W[i][1], c.W[i][2], i
    return None


Y_SH = "0 8px 26px rgba(0,0,0,.62),0 2px 6px rgba(0,0,0,.5),0 0 34px rgba(255,227,0,.22)"
W_SH = "0 6px 22px rgba(0,0,0,.6),0 2px 4px rgba(0,0,0,.55)"
JS_OV = r"""const flip=(s,t,ls="-0.03em",d=.75)=>tl.fromTo(s,{opacity:0,y:34,rotationX:-64,transformPerspective:900,transformOrigin:"50% 100%",filter:"blur(14px)",letterSpacing:"0.13em"},{opacity:1,y:0,rotationX:0,filter:"blur(0px)",letterSpacing:ls,duration:d,ease:"expo.out"},t);
const keyIn=(s,t,d=.85)=>tl.fromTo(s,{opacity:0,scale:1.38,filter:"blur(22px)",letterSpacing:"0.10em",transformOrigin:"0% 75%"},{opacity:1,scale:1,filter:"blur(0px)",letterSpacing:"-0.02em",duration:d,ease:"expo.out"},t);
const bloom=(s,t)=>{tl.fromTo(s,{opacity:0,scale:.5},{opacity:1,scale:1.08,duration:.5,ease:"power2.out"},t);tl.to(s,{opacity:.55,scale:1,duration:1.2,ease:"sine.inOut"},t+.5)};
const sheen=(s,t,d=1.1)=>{tl.set(s,{opacity:1},t);tl.fromTo(s,{backgroundPosition:"100% 0"},{backgroundPosition:"0% 0",duration:d,ease:"power2.inOut"},t);tl.set(s,{opacity:0},t+d)};
"""


def token(idn, word, font, size, col, key=False):
    """inline-block word; a key word carries its own glow (behind) and a sheen copy (above)"""
    sh = Y_SH if col == "y" else W_SH
    inner = escape(word)
    if key:
        inner = (f'<span class="kg" style="position:absolute;left:-28%;top:-55%;width:156%;height:210%;z-index:-1;opacity:0;'
                 f'background:radial-gradient(closest-side,rgba(255,227,0,.34),rgba(255,227,0,.10) 55%,rgba(255,227,0,0))"></span>'
                 f'{inner}<span class="shn" style="position:absolute;left:0;top:0;opacity:0;text-shadow:none;color:transparent;'
                 f'background:linear-gradient(100deg,rgba(255,255,255,0) 42%,rgba(255,255,255,.95) 50%,rgba(255,255,255,0) 58%);'
                 f'background-size:260% 100%;background-position:100% 0;-webkit-background-clip:text;background-clip:text">{escape(word)}</span>')
    return (f'<span class="tk {font} {col}" id="{idn}" style="display:inline-block;position:relative;font-size:{size}px;'
            f'text-shadow:{sh};opacity:0">{inner}</span>')


def kinetic(name, rows, out_t, x=124, cy=520, maxw=480, decor="", decor_js="", rule=True, mt=None):
    """rows: list of rows; row = list of (word, font, size, col, t, key) ; t = landing time (s).
    Block is vertically centred on cy, left-aligned at x.  Everything blurs out from out_t (finished <= out_t + .65)."""
    c_dur = None
    H = 0; hs = []
    for r in rows:
        h = max(s * (.95 if f == "bh" else .92) for _, f, s, _, _, _ in r); hs.append(h); H += h
        w = sum(tw(wd, f, s) for wd, f, s, _, _, _ in r) + (len(r) - 1) * .26 * min(s for _, _, s, _, _, _ in r)
        if w > maxw: print(f"WARN {name}: row {' '.join(t[0] for t in r)} width {w:.0f} > {maxw}", flush=True)
    gap = 6; mt = mt or {}; H += gap * (len(rows) - 1) + sum(mt.values())
    top = cy - H / 2
    if top < 255 or top + H > 785: print(f"WARN {name}: block y {top:.0f}-{top + H:.0f} outside 260-780", flush=True)
    body = [f'<div class="a" id="scr" style="left:-260px;top:{cy - 470:.0f}px;width:1000px;height:940px;opacity:0;'
            f'background:radial-gradient(closest-side,rgba(0,0,0,.62),rgba(0,0,0,.42) 45%,rgba(0,0,0,.12) 78%,rgba(0,0,0,0))"></div>']
    if rule:
        body.append(f'<div class="a" id="vr" style="left:{x - 26}px;top:{top + 6:.0f}px;width:2px;height:{H - 12:.0f}px;background:linear-gradient({Y},rgba(255,227,0,.15));'
                    f'box-shadow:0 0 10px rgba(255,227,0,.55);transform-origin:top;transform:scaleY(0)"></div>')
    body.append(f'<div class="a" id="blk" style="left:{x}px;top:{top:.0f}px;width:{maxw + 40}px">')
    js = [JS_OV]
    toks = []
    for k, r in enumerate(rows):
        gp = .26 * min(s for _, _, s, _, _, _ in r)
        body.append(f'<div class="row" id="r{k}" style="display:flex;align-items:baseline;gap:{gp:.0f}px;white-space:nowrap;height:{hs[k]:.0f}px;'
                    f'margin-top:{0 if k == 0 else gap + mt.get(k, 0)}px">')
        for j, (wd, f, s, col, t, key) in enumerate(r):
            idn = f"t{k}_{j}"
            body.append(token(idn, wd, f, s, col, key))
            toks.append((t, idn, f, key))
        body.append('</div>')
    body.append('</div>')
    body.append(decor)
    first = min(t for t, *_ in toks)
    js.append(f'tl.fromTo("#scr",{{opacity:0}},{{opacity:1,duration:.6,ease:"power2.out"}},{max(first - .2, 0):.3f});')
    if rule: js.append(f'tl.fromTo("#vr",{{scaleY:0}},{{scaleY:1,duration:.9,ease:"expo.inOut"}},{max(first - .1, 0):.3f});')
    for t, idn, f, key in toks:
        if key:
            js.append(f'keyIn("#{idn}",{t - .05:.3f});bloom("#{idn} .kg",{t:.3f});sheen("#{idn} .shn",{t + .55:.3f});')
        else:
            js.append(f'flip("#{idn}",{t - .06:.3f},"{FONT[f][1]}em");')
    for k in range(len(rows)):   # subtle parallax: rows drift against each other
        js.append(f'tl.fromTo("#r{k}",{{x:{(6 if k % 2 else -6)}}},{{x:{(-6 if k % 2 else 6)},duration:{out_t + .7:.3f},ease:"none"}},0);')
    js.append(f'tl.fromTo("#blk",{{y:6}},{{y:-8,duration:{out_t + .7:.3f},ease:"sine.inOut"}},0);')
    js.append(decor_js)
    js.append(f'tl.to("#blk .row",{{opacity:0,filter:"blur(14px)",y:-12,duration:.45,ease:"power2.in",stagger:.05}},{out_t:.3f});')
    js.append(f'tl.to("#scr{",#vr" if rule else ""}",{{opacity:0,duration:.45,ease:"power2.in"}},{out_t:.3f});')
    return body, js, top, hs, gap


def check_end(name, out_t, nrows, dur):
    end = out_t + .45 + .05 * (nrows - 1)
    assert end <= dur - .02, f"{name}: out ends {end:.2f} > dur {dur}"


# ---------------------------------------------------------------- TRUTH 0n chapter card family (top-left)
def truth(name, num, ordinal, rows, out_lead=.8, min_hold=1.8, after_word=None):
    """rows: list of rows, row = list of (word, font, col, key); fonts 'ar' (44 px white caps) or 'bh' (62 px yellow).
    Each word lands on its spoken time when it is spoken inside the window; otherwise the card lands early enough
    to be read for min_hold seconds before the out."""
    c = Cue(name); dur = c.dur
    out_t = dur - out_lead
    o = spoken(c, ordinal); t_lab = max(0, (o[0] if o else .1) - .12)
    cap = out_t - min_hold
    words = [w for r in rows for w in r]
    # spoken times, searched in order after the ordinal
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
    X, Y0 = 110, 88
    SZ = {"ar": 40, "bh": 58}
    rows = [[(w + (SZ[w[1]],))[:5] for w in r] for r in rows]   # optional 5th item = size
    body = [f'<div class="a" id="bk" style="left:20px;top:20px;width:900px;height:{110 + 80 * len(rows)}px;'
            f'background:radial-gradient(ellipse at 28% 45%,rgba(0,0,0,.62),rgba(0,0,0,.3) 50%,rgba(0,0,0,0) 72%);opacity:0"></div>',
            f'<div class="a mm y sh" id="lab" style="left:{X}px;top:{Y0}px;font-size:20px;white-space:nowrap">TRUTH {num:02d}</div>',
            f'<div class="rule" id="lru" style="left:{X + 176}px;top:{Y0 + 10}px;width:54px;transform-origin:left;box-shadow:0 0 10px rgba(255,227,0,.55)"></div>']
    for k in range(5):
        on = k == num - 1
        body.append(f'<div class="a dot" id="d{k}" style="left:{X + 248 + k * 20}px;top:{Y0 + 6}px;width:9px;height:9px;border-radius:50%;'
                    f'{"background:" + Y + ";box-shadow:0 0 12px 2px rgba(255,227,0,.7)" if on else "border:1.5px solid rgba(255,255,255,.55);box-sizing:border-box"}"></div>')
    body.append(f'<div class="a" id="blk" style="left:{X - 2}px;top:{Y0 + 40}px">')
    js = [JS_OV]
    n = 0
    for r, row in enumerate(rows):
        h = max(sz * (.95 if f == "bh" else .9) for _, f, _, _, sz in row)
        w = sum(tw(wd, f, sz) for wd, f, _, _, sz in row) + 12 * (len(row) - 1)
        if X + w > 570: print(f"WARN {name}: row width ends at {X + w:.0f}", flush=True)
        body.append(f'<div class="row" id="r{r}" style="display:flex;align-items:baseline;gap:12px;white-space:nowrap;height:{h:.0f}px;margin-top:{0 if r == 0 else 2}px">')
        for wd, f, col, key, sz in row:
            body.append(token(f"w{n}", wd, f, sz, col, key)); n += 1
        body.append('</div>')
    body.append('</div>')
    js += [f'tl.fromTo("#bk",{{opacity:0}},{{opacity:1,duration:.6,ease:"power2.out"}},{t_lab:.3f});',
           f'tl.fromTo("#lab",{{opacity:0,letterSpacing:"0.62em",filter:"blur(10px)"}},{{opacity:1,letterSpacing:"0.24em",filter:"blur(0px)",duration:1.0,ease:"expo.out"}},{t_lab:.3f});',
           f'grow("#lru",{t_lab + .2:.3f},.7);',
           f'tl.fromTo(".dot",{{opacity:0,scale:0}},{{opacity:1,scale:1,duration:.45,ease:"back.out(2.4)",stagger:.06}},{t_lab + .3:.3f});',
           f'tl.fromTo("#d{num - 1}",{{scale:1}},{{scale:1.7,duration:.22,yoyo:true,repeat:1,ease:"power2.out"}},{t_lab + .75:.3f});']
    k = 0
    for row in rows:
        for wd, f, col, key, sz in row:
            t = T[k]
            js.append(f'keyIn("#w{k}",{t - .05:.3f});bloom("#w{k} .kg",{t:.3f});sheen("#w{k} .shn",{t + .6:.3f});' if key
                      else f'flip("#w{k}",{t - .06:.3f},"-0.02em",.7);')
            k += 1
    js.append(f'tl.fromTo("#blk",{{x:-4}},{{x:6,duration:{dur:.3f},ease:"none"}},0);')
    js.append(f'tl.to("#blk .row,#lab,#lru,.dot",{{opacity:0,filter:"blur(12px)",y:-8,duration:.42,ease:"power2.in",stagger:.02}},{out_t - .05:.3f});')
    js.append(f'tl.to("#bk",{{opacity:0,duration:.45,ease:"power2.in"}},{out_t:.3f});')
    end = out_t - .05 + .42 + .02 * (len(rows) + 1 + 1 + 5)
    assert end <= dur, (name, end, dur)
    print(name, "label", t_lab, "words", list(zip([w[0] for w in words], T)), "spoken", st, "out", out_t, flush=True)
    write(name, "".join(body), "\n".join(js), dur, alpha=True)


def run(name):
    ok = render(name); print(stills(name)); return ok


def row_tops(rows, cy=520, mt=None, gap=6):
    """top y of each row exactly as kinetic() lays them out (for placing decor)"""
    mt = mt or {}
    hs = [max(s * (.95 if f == "bh" else .92) for _, f, s, _, _, _ in r) for r in rows]
    H = sum(hs) + gap * (len(rows) - 1) + sum(mt.values()); y = cy - H / 2; out = []
    for k, h in enumerate(hs):
        if k: y += gap + mt.get(k, 0)
        out.append((y, h)); y += h
    return out


def kin_build(name, rows, out_t, decor="", decor_js="", **kw):
    dur = Cue(name).dur
    check_end(name, out_t, len(rows), dur)
    body, js, *_ = kinetic(name, rows, out_t, decor=decor, decor_js=decor_js, **kw)
    print(name, "dur", dur, "times", [(t[0], t[4]) for r in rows for t in r], "out", out_t, flush=True)
    write(name, "".join(body), "\n".join(js), dur, alpha=True)
