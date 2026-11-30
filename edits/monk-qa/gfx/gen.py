"""gen.py nN : the Short's explainer graphic from plan.GFX (black/yellow print style, book-doc kit, portrait, safe-centred).
Every row says EXACTLY his words and lands on its own spoken word (times from nN/words_out.json).
plan.GFX = dict(t0=..., t1=..., rows=[
    dict(text="LIFE IS SUFFERING.", at="life is suffering", style="yu"|"bh"|"ar"|"mm", size=110, color="w"|"y"|"g",
         icon="check"|None, strike="desire" (a later spoken phrase that strikes this row) | None, dim=True/False),
    ...], label=dict(text=..., at=...) optional small label at the bottom)
Optional: kind="timeline" (N7) is handled by tl_build()."""
import sys, os, json, re, importlib.util, random
sys.path.insert(0, "/Users/aktorking/Downloads/danmejia-engine/edits/book-doc/gfx")
import kit; kit.HERE = os.path.dirname(os.path.abspath(__file__))
from gx8 import *
N = sys.argv[1]; ROOT = os.path.dirname(kit.HERE)
spec = importlib.util.spec_from_file_location("plan", os.path.join(ROOT, N, "plan.py")); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
G = P.GFX; T0, DUR = G["t0"], G["t1"] - G["t0"]
WO = json.load(open(os.path.join(ROOT, N, "words_out.json")))
nn = lambda x: re.sub(r"[^a-z0-9']", "", x.lower().replace("’", "'"))
def at(phrase, after=0.0, end=False):
    toks = [nn(x) for x in phrase.split() if nn(x)]
    for i in range(len(WO) - len(toks) + 1):
        if WO[i]["s"] - T0 < after - .05: continue
        if all(nn(WO[i + j]["w"]) == toks[j] for j in range(len(toks))):
            return (WO[i + len(toks) - 1]["e"] if end else WO[i]["s"]) - T0
    raise SystemExit(f"{N} gfx: phrase not found after {after:.2f}: {phrase!r}")
SL, SW, SCX = 64, 824, 476
STY = dict(yu="yu", bh="bh", ar="ar tx", mm="mm")
COL = dict(w="w", y="y", g="g")
FONT_H = dict(yu=.92, bh=.95, ar=.9, mm=1.25)

from PIL import ImageFont as _IF
_FD = "/Users/aktorking/Downloads/danmejia-engine/library/fonts/"
def _font(st, size):
    if st == "ar":
        f = _IF.truetype(_FD + "Archivo.ttf", size); f.set_variation_by_axes([900, 125]); return f
    return _IF.truetype(_FD + {"yu": "YUHelveticaBold.ttf", "bh": "BodoniHBoldItalic.ttf", "mm": "Metropolis-Medium.otf", "me": "Metropolis-ExtraBold.otf"}[st], size)
def fit(text, st, size, maxw=760):
    """largest size <= size whose widest line fits maxw (kit letter-spacing included)"""
    import html as _h
    lines = [_h.unescape(re.sub(r"<[^>]+>", "", l)) for l in text.split("<br>")]
    ls = {"yu": -.03, "bh": -.02, "ar": -.02, "mm": .24, "me": -.01}[st]
    def wid(sz): f = _font(st, sz); return max(f.getlength(l) + ls * sz * len(l) for l in lines)
    while size > 20 and wid(size) > maxw: size -= 2
    return size

def build_rows():
    rows = G["rows"]; gap = 58
    hs = [fit(r["text"], r.get("style", "yu"), r.get("size", 100), 760 if r.get("icon") else 820) * FONT_H[r.get("style", "yu")] * (r["text"].count("<br>") + 1) for r in rows]
    total = sum(hs) + gap * (len(rows) - 1); y = 1010 - total / 2        # centred on the safe column, a little above the middle
    body = [amb_html(SCX, 1010, 1300), gl("g1", SCX, 1010, 1100)]; js = [ambient(DUR), 'tl.set("#g1",{opacity:0},0);']
    tprev = 0.0
    for i, (r, h) in enumerate(zip(rows, hs)):
        st = r.get("style", "yu"); sz = fit(r["text"], st, r.get("size", 100), 760 if r.get("icon") else 820); col = COL.get(r.get("color", "w"), "w")
        cls = f"{STY[st]} {col} sh" if st != "ar" else STY[st]
        extra = "padding-left:.24em;box-sizing:border-box" if st == "mm" else ""
        txt = r["text"]
        if r.get("icon") == "check":
            txt = (f'<span style="display:inline-flex;align-items:center;gap:22px"><svg id="ck{i}" viewBox="0 0 24 24" style="width:{int(sz*.8)}px;height:{int(sz*.8)}px;stroke:#FFE300;stroke-width:2.6">'
                   f'<g style="stroke-dasharray:1 1">{ICONS["check"]}</g></svg><span>{txt}</span></span>')
        body.append(T(f"r{i}", txt, SL, int(y), SW, sz, cls, "center", extra + ";white-space:nowrap"))
        t = at(r["at"], tprev); tprev = t
        anim = r.get("anim", "blur")
        if anim == "pop": js.append(f'popIn("#r{i}",{t - .06:.3f},.5);')
        elif anim == "zoom": js.append(f'zoomIn("#r{i}",{t - .06:.3f},.55);')
        else: js.append(f'blurIn("#r{i}",{t - .06:.3f},.5,24);')
        if r.get("icon") == "check": js.append(f'draw("#ck{i} .d",{t + .05:.3f},.45,"expo.out");')
        if i == 0: js.append(f'fadeIn("#g1",{t:.3f},.6);')
        if r.get("strike"):
            ts = at(r["strike"], t); w_ = r.get("strike_w", 600)
            body.append(strk(f"s{i}", SCX - w_ // 2, int(y + h / 2 - 3), w_)); js.append(strike_js(f"s{i}", ts - .02))
            js.append(f'dim("#r{i}",{ts + .05:.3f},.35,.45);')
        if r.get("press"): js.append(f'press("#r{i}",{at(r["press"], t) - .03:.3f});flash("#g1",{at(r["press"], t):.3f});')
        y += h + gap
    return body, js

def tl_build():
    """N7: one life on a bar. 25 YEARS ASLEEP fills, the end sits at 75-80, a marker drops at 35, the rest is 'a couple of years'."""
    X0, X1, Y = 112, 840, 1040; sc = lambda yr: X0 + (X1 - X0) * yr / 80
    body = [amb_html(SCX, 860, 1200), gl("g1", SCX, Y, 900),
            T("hd", G["title"], SL, 640, SW, fit(G["title"], "yu", 92, 760), "yu w sh", "center", "white-space:nowrap"),
            f'<div class="a" id="bar" style="left:{X0}px;top:{Y}px;width:{X1 - X0}px;height:26px;border-radius:13px;background:rgba(255,255,255,.14);overflow:hidden">'
            f'<div id="sl" style="position:absolute;left:0;top:0;height:26px;width:{sc(25) - X0}px;background:#8A8A84;transform-origin:left center"></div>'
            f'<div id="lv" style="position:absolute;left:{sc(25) - X0}px;top:0;height:26px;width:{sc(35) - sc(25)}px;background:#FFFFFF;transform-origin:left center"></div>'
            f'<div id="rm" style="position:absolute;left:{sc(35) - X0}px;top:0;height:26px;width:{sc(75) - sc(35)}px;background:#FFE300;transform-origin:left center"></div></div>',
            T("l25", "25 YEARS", sc(0), Y - 66, 320, 40, "mm g", "left"),
            T("l80", "75 OR 80", sc(75) - 150, Y - 80, 300, 48, "me w", "center"),
            f'<div class="a" id="mk" style="left:{sc(35) - 3}px;top:{Y - 60}px;width:6px;height:146px;background:#FFE300;box-shadow:0 0 18px rgba(255,227,0,.7)"></div>',
            T("l35", "I'M 35", sc(35) - 150, Y + 70, 300, 70, "ar tx", "center", "white-space:nowrap"),
            T("lc", "A COUPLE YEARS<br>TO LIVE", SL, 1300, SW, 80, "yu y sh", "center")]
    t_sl, t_die, t_35, t_cp = at(G["at_sleep"]), at(G["at_die"]), at(G["at_35"]), at(G["at_couple"])
    js = [ambient(DUR), 'tl.set("#g1",{opacity:0},0);', f'blurIn("#hd",{max(t_sl - .5, 0):.3f},.5,24);', f'blurIn("#bar",{max(t_sl - .3, 0):.3f},.45,10);',
          f'tl.fromTo("#sl",{{scaleX:0}},{{scaleX:1,duration:.9,ease:"expo.out"}},{t_sl:.3f});', f'blurIn("#l25",{t_sl + .2:.3f},.45,12);',
          f'tl.fromTo(["#lv","#rm"],{{scaleX:0}},{{scaleX:1,duration:.9,ease:"expo.out",stagger:.1}},{t_die - .1:.3f});', f'popIn("#l80",{t_die:.3f},.5);',
          f'tl.fromTo("#mk",{{scaleY:0,transformOrigin:"50% 0%"}},{{scaleY:1,duration:.4,ease:"expo.out"}},{t_35 - .05:.3f});', f'zoomIn("#l35",{t_35 - .05:.3f},.5);fadeIn("#g1",{t_35:.3f},.5);',
          f'tl.to("#lv",{{opacity:.35,duration:.4}},{t_cp:.3f});', f'zoomIn("#lc",{t_cp - .05:.3f},.55);press("#rm",{t_cp + .2:.3f});']
    return body, js

body, js = tl_build() if G.get("kind") == "timeline" else build_rows()
name = f"{N}_gfx"
write(name, "".join(body), "".join(js), DUR)
render(name); print(stills(name))
