"""Dynamic on-screen text overlays (alpha MOV) for every `tx_*` cue in cues.json.
Dan's dynamic-text system: white YU-Helvetica + yellow BodoniH, Archivo giants, Bodoni 72 quotes.
Styles: big | giant | quote | stack. Timing comes only from Cue(name).words (seconds from the overlay start),
so a rebuild after the voice-over changes re-times everything.
Use:  py g_text.py               -> build + render + stills for all tx_ cues
      py g_text.py tx_more_more_more [--no-render]
      from g_text import build, build_all, render_all"""
import sys, json, difflib, os
sys.path.insert(0, __file__.rsplit("/", 1)[0]); from kit import *
from html import escape

# glyph advances (em) measured with PIL from library/fonts (Archivo at wght 900 / wdth 125); used to fit lines
ADV = json.loads(r'''{"YU":{"a":0.556,"b":0.611,"c":0.556,"d":0.611,"e":0.556,"f":0.333,"g":0.611,"h":0.611,"i":0.278,"j":0.278,"k":0.556,"l":0.278,"m":0.889,"n":0.611,"o":0.611,"p":0.611,"q":0.611,"r":0.389,"s":0.556,"t":0.333,"u":0.611,"v":0.556,"w":0.778,"x":0.556,"y":0.556,"z":0.5,"A":0.722,"B":0.722,"C":0.722,"D":0.722,"E":0.667,"F":0.611,"G":0.778,"H":0.722,"I":0.278,"J":0.556,"K":0.722,"L":0.611,"M":0.833,"N":0.722,"O":0.778,"P":0.667,"Q":0.778,"R":0.722,"S":0.667,"T":0.611,"U":0.722,"V":0.667,"W":0.944,"X":0.667,"Y":0.667,"Z":0.611,"0":0.556,"1":0.556,"2":0.556,"3":0.556,"4":0.556,"5":0.556,"6":0.556,"7":0.556,"8":0.556,"9":0.556," ":0.278,".":0.278,",":0.278,"?":0.611,"!":0.333,"'":0.238,"\"":0.474,"*":0.389,"-":0.333,":":0.333,";":0.333,"\u2019":0.278,"$":0.556,"%":0.889,"&":0.722,"_cap":0.728,"_asc":0.945,"_desc":0.221},"BH":{"a":0.692,"b":0.666,"c":0.55,"d":0.692,"e":0.574,"f":0.388,"g":0.673,"h":0.718,"i":0.402,"j":0.382,"k":0.64,"l":0.392,"m":1.05,"n":0.724,"o":0.626,"p":0.674,"q":0.663,"r":0.553,"s":0.493,"t":0.419,"u":0.717,"v":0.557,"w":0.882,"x":0.604,"y":0.695,"z":0.549,"A":0.837,"B":0.865,"C":0.74,"D":0.881,"E":0.788,"F":0.751,"G":0.814,"H":0.926,"I":0.503,"J":0.684,"K":0.866,"L":0.758,"M":1.015,"N":0.779,"O":0.832,"P":0.862,"Q":0.83,"R":0.909,"S":0.704,"T":0.774,"U":0.801,"V":0.786,"W":1.159,"X":0.851,"Y":0.832,"Z":0.811,"0":0.667,"1":0.667,"2":0.667,"3":0.667,"4":0.667,"5":0.667,"6":0.667,"7":0.667,"8":0.667,"9":0.667," ":0.25,".":0.335,",":0.345,"?":0.512,"!":0.349,"'":0.285,"\"":0.521,"*":0.523,"-":0.287,":":0.343,";":0.347,"\u2019":0.343,"$":0.667,"%":0.888,"&":0.891,"_cap":0.667,"_asc":0.889,"_desc":0.269},"B72":{"a":0.487,"b":0.467,"c":0.356,"d":0.507,"e":0.38,"f":0.269,"g":0.433,"h":0.501,"i":0.24,"j":0.235,"k":0.493,"l":0.243,"m":0.691,"n":0.492,"o":0.462,"p":0.485,"q":0.466,"r":0.337,"s":0.346,"t":0.255,"u":0.488,"v":0.437,"w":0.672,"x":0.468,"y":0.484,"z":0.403,"A":0.627,"B":0.588,"C":0.573,"D":0.715,"E":0.573,"F":0.507,"G":0.675,"H":0.695,"I":0.327,"J":0.386,"K":0.621,"L":0.575,"M":0.776,"N":0.686,"O":0.71,"P":0.567,"Q":0.711,"R":0.603,"S":0.469,"T":0.57,"U":0.647,"V":0.579,"W":0.866,"X":0.624,"Y":0.543,"Z":0.57,"0":0.524,"1":0.524,"2":0.524,"3":0.524,"4":0.524,"5":0.524,"6":0.524,"7":0.524,"8":0.524,"9":0.524," ":0.186,".":0.223,",":0.237,"?":0.392,"!":0.263,"'":0.197,"\"":0.343,"*":0.381,"-":0.263,":":0.237,";":0.237,"\u2019":0.204,"$":0.517,"%":0.755,"&":0.733,"_cap":0.697,"_asc":0.947,"_desc":0.292},"Ar":{"a":0.808,"b":0.795,"c":0.809,"d":0.795,"e":0.811,"f":0.526,"g":0.798,"h":0.788,"i":0.344,"j":0.342,"k":0.773,"l":0.344,"m":1.201,"n":0.788,"o":0.81,"p":0.795,"q":0.795,"r":0.515,"s":0.747,"t":0.545,"u":0.788,"v":0.75,"w":1.167,"x":0.831,"y":0.75,"z":0.685,"A":0.954,"B":0.93,"C":0.939,"D":0.933,"E":0.86,"F":0.807,"G":1.012,"H":1.009,"I":0.395,"J":0.764,"K":0.988,"L":0.786,"M":1.178,"N":1.007,"O":1.008,"P":0.865,"Q":1.008,"R":0.943,"S":0.882,"T":0.877,"U":0.989,"V":0.938,"W":1.23,"X":0.961,"Y":0.966,"Z":0.877,"0":0.811,"1":0.731,"2":0.809,"3":0.813,"4":0.819,"5":0.813,"6":0.815,"7":0.755,"8":0.828,"9":0.815," ":0.29,".":0.381,",":0.381,"?":0.743,"!":0.391,"'":0.324,"\"":0.598,"*":0.431,"-":0.416,":":0.371,";":0.381,"\u2019":0.324,"$":0.747,"%":1.166,"&":1.065,"_cap":0.688,"_asc":0.878,"_desc":0.21}}''')
COL = 1500          # centred text column
BOTTOM_SAFE = 120   # keep this margin free at the bottom
STOP = set("a an the of to in on at for and or but is are was were be been am i me my you your it its this that "
           "what who why how do does did not no so as with from by than then there here".split())
BREAK_BEFORE = set("a will that while what become becomes to in like is was who because and but or".split())


def tw(txt, font, size, ls=0.0):
    """estimated rendered width in px (advances + letter-spacing in em)"""
    a = ADV[font]
    return size * sum(a.get(ch, .6) + ls for ch in txt)


def split2(txt, font, size, ls):
    """split a line into two balanced lines at a word boundary"""
    w = txt.split()
    if len(w) < 2: return [txt]
    best = min(range(1, len(w)), key=lambda k: max(tw(" ".join(w[:k]), font, size, ls), tw(" ".join(w[k:]), font, size, ls)))
    return [" ".join(w[:best]), " ".join(w[best:])]


# ---------------------------------------------------------------- word timing (spoken words -> display tokens)
def _nz(w): return "".join(ch for ch in w.lower().replace("’", "'") if ch.isalnum())


def _same(a, b):
    a, b = _nz(a), _nz(b)
    if not a or not b: return False
    if a == b: return True
    s, l = sorted((a, b), key=len)
    if len(s) >= 4 and l.startswith(s): return True
    p = 0
    while p < len(s) and s[p] == l[p]: p += 1
    if p >= 5: return True
    return len(s) >= 4 and difflib.SequenceMatcher(None, a, b).ratio() >= .8


class Timer:
    """matches display tokens to the spoken words of a Cue, in order (fuzzy: feels~feel, F*CKING~fucking)"""
    def __init__(self, cue, look=8):
        self.W = cue.W; self.i = 0; self.look = look; self.last = None   # last matched word index

    def tok(self, token):
        for j in range(self.i, min(len(self.W), self.i + self.look)):
            if _same(token, self.W[j][0]):
                self.i = j + 1; self.last = j; return self.W[j][1], self.W[j][2]
        return None

    def line(self, txt):
        """(start of first matched word, end of last matched word) or (None, None)"""
        st = en = None
        for t in txt.split():
            m = self.tok(t)
            if m:
                if st is None: st = m[0]
                en = m[1]
        return st, en


def fill_times(items, dur, od):
    """items: list of [start, end] (None if not spoken). Unspoken ones go after the previous one, before the out."""
    prev_s, prev_e = 0.0, 0.0
    for k, it in enumerate(items):
        if it[0] is None:
            nxt = next((x[0] for x in items[k + 1:] if x[0] is not None), None)
            t = prev_e + .25
            if nxt is not None: t = min(t, (prev_s + nxt) / 2)
            t = max(min(t, dur - od - .9), prev_s + .35)
            it[0] = round(t, 3); it[1] = round(t + .4, 3)
        prev_s, prev_e = it[0], it[1]
    return items


def out_len(tm, cue):
    """0.35 s blur-out; shorter when the next spoken words follow the overlay's last word in < 0.4 s"""
    j = tm.last
    if j is None or j + 1 >= len(cue.W): return .35
    nxt = cue.W[j + 1][1]; gap = nxt - cue.W[j][2]
    if gap >= .4 or nxt < cue.dur - .8: return .35        # next phrase is not up against the out
    return max(.18, round(gap * .6, 2))


# ---------------------------------------------------------------- shared pieces
def scrim(cx, cy, w, h, idn="scrim", a=.55):
    return (f'<div class="a" id="{idn}" style="left:{cx - w / 2:.0f}px;top:{cy - h / 2:.0f}px;width:{w:.0f}px;height:{h:.0f}px;opacity:0;'
            f'background:radial-gradient(closest-side,rgba(0,0,0,{a}) 0%,rgba(0,0,0,{a * .78:.2f}) 42%,rgba(0,0,0,{a * .3:.2f}) 74%,rgba(0,0,0,0) 100%)"></div>')


JS_TX = r"""const riseIn=(s,t,d=.5)=>tl.fromTo(s,{opacity:0,y:24,filter:"blur(14px)"},{opacity:1,y:0,filter:"blur(0px)",duration:d,ease:"expo.out"},t);
const zoomY=(s,t,d=.6,a=1.15)=>tl.fromTo(s,{opacity:0,scale:a,filter:"blur(16px)"},{opacity:1,scale:1,filter:"blur(0px)",duration:d,ease:"expo.out"},t);
const land=(s,t,d=.5)=>tl.fromTo(s,{opacity:0,scale:1.22,filter:"blur(18px)"},{opacity:1,scale:1,filter:"blur(0px)",duration:d,ease:"expo.out"},t);
"""


def finish(name, body, js, dur, od, first):
    j = [JS_TX,
         f'tl.fromTo("#scrim",{{opacity:0}},{{opacity:1,duration:.5,ease:"power2.out"}},{max(first - .12, 0):.3f});',
         f'tl.fromTo("#blk",{{scale:1}},{{scale:1.035,duration:{dur:.3f},ease:"none"}},0);'] + js + [
         f'out("#blk",{dur - od:.3f},{od:.3f});',
         f'tl.to("#scrim",{{opacity:0,duration:{od:.3f},ease:"power2.in"}},{dur - od:.3f});']
    write(name, body, "\n".join(j), dur, alpha=True)
    return name


# ---------------------------------------------------------------- styles
def s_big(name, c, lines, tm, od):
    """white YU set-up line + yellow BodoniH key line (2 lines if > 1400 px), lower-middle third"""
    l1 = lines[0]; key = " ".join(lines[1:])
    s1, sy = 64, 130
    while tw(l1, "YU", s1, -.03) > 1400 and s1 > 44: s1 -= 2
    ys = [key] if tw(key, "BH", sy, -.02) <= 1400 else split2(key, "BH", sy, -.02)
    while max(tw(y, "BH", sy, -.02) for y in ys) > 1400 and sy > 90: sy -= 4
    t1 = tm.line(l1); ty = [tm.line(y) for y in ys]
    T = fill_times([list(t1)] + [list(t) for t in ty], c.dur, od)
    bot = 1080 - 172                       # bottom of the block (line box); safe margin above 120 px
    hy = sy * .95; h1 = s1 * .92; gap = -sy * .02
    H = h1 + gap + hy * len(ys) + (len(ys) - 1) * (-sy * .04)
    top = bot - H
    W = max([tw(l1, "YU", s1, -.03)] + [tw(y, "BH", sy, -.02) for y in ys])
    body = [scrim(960, top + H / 2 + 6, min(W + 640, 1920), H + 380), '<div class="a" id="blk" style="left:0;top:0;width:1920px;height:1080px;transform-origin:960px %dpx">' % (top + H / 2)]
    body.append(f'<div class="a" style="left:{960 - COL / 2}px;width:{COL}px;top:{top:.0f}px;display:flex;flex-direction:column;align-items:center">')
    body.append(f'<div class="yu w" id="l1" style="font-size:{s1}px;white-space:nowrap;opacity:0">{escape(l1)}</div>')
    for k, y in enumerate(ys):
        mt = gap if k == 0 else -sy * .04
        body.append(f'<div class="bh y" id="y{k}" style="font-size:{sy}px;white-space:nowrap;margin-top:{mt:.0f}px;opacity:0;'
                    f'text-shadow:0 10px 30px rgba(0,0,0,.62),0 3px 8px rgba(0,0,0,.38)">{escape(y)}</div>')
    body.append('</div></div>')
    js = [f'riseIn("#l1",{T[0][0]:.3f});'] + [f'zoomY("#y{k}",{T[k + 1][0]:.3f});' for k in range(len(ys))]
    return finish(name, "".join(body), js, c.dur, od, T[0][0]), T


def s_giant(name, c, lines, tm, od):
    """Archivo expanded black print lines, last (original) line in yellow paper texture, each lands on its word"""
    L = []                                  # (text, is_yellow)
    for k, ln in enumerate(lines):
        y = k == len(lines) - 1
        parts = [ln] if tw(ln, "Ar", 150, -.02) <= COL else split2(ln, "Ar", 150, -.02)
        L += [(p, y) for p in parts]
    mw = max(tw(t, "Ar", 1, -.02) for t, _ in L)
    size = min(230, (COL - 40) / mw, 700 / (.88 * len(L)))
    size = int(size)
    T = fill_times([list(tm.line(t)) for t, _ in L], c.dur, od)
    lh = size * .88; H = lh * len(L); cy = 520; top = cy - H / 2
    body = [scrim(960, cy + 10, 1920, H + 520), f'<div class="a" id="blk" style="left:0;top:0;width:1920px;height:1080px;transform-origin:960px {cy}px">']
    for k, (t, y) in enumerate(L):
        cls = "tx" if y else "w"
        body.append(f'<div class="a cx" id="g{k}" style="top:{top + k * lh:.0f}px;opacity:0;filter:drop-shadow(0 10px 26px rgba(0,0,0,.5))">'
                    f'<span class="ar {cls}" style="font-size:{size}px;display:inline-block;white-space:nowrap;line-height:.88">{escape(t)}</span></div>')
    rt = top + H + max(40, size * .30)
    body.append(f'<div class="rule" id="rl" style="left:{960 - 90}px;top:{rt:.0f}px;width:180px;height:3px;transform-origin:center"></div></div>')
    js = [f'land("#g{k}",{T[k][0]:.3f});' for k in range(len(L))]
    js.append(f'tl.fromTo("#rl",{{scaleX:0,opacity:0}},{{scaleX:1,opacity:1,duration:.6,ease:"expo.out"}},{T[-1][0]:.3f});')
    if rt + 3 > 1080 - BOTTOM_SAFE: print("  ! giant overflows bottom", name)
    return finish(name, "".join(body), js, c.dur, od, T[0][0]), T


def phrases(line):
    """split a quote line into phrases (2-4 words, natural breaks, no lone trailing word)"""
    w = line.split(); out = []; cur = []
    for k, x in enumerate(w):
        cur.append(x); nx = w[k + 1] if k + 1 < len(w) else None
        if nx is None: break
        if (x[-1] in ",.;?!:" ) or len(cur) >= 4 or (len(cur) >= 2 and _nz(nx) in BREAK_BEFORE):
            out.append(cur); cur = []
    if cur:
        if len(cur) == 1 and out: out[-1] += cur
        else: out.append(cur)
    return [" ".join(p) for p in out]


def key_words(line, cue):
    """yellow words of the quote's 2nd line: cue['key'] if given, else quoted words, else the longest content word"""
    if cue.d.get("key"): return set(_nz(k) for k in cue.d["key"].split())
    q = [x for x in line.split() if x.strip('?.!,')[:1] in ('"', '“')]
    if q: return set(_nz(x) for x in q)
    cw = [x for x in line.split() if _nz(x) not in STOP]
    return {_nz(max(cw, key=lambda x: len(_nz(x))))} if cw else set()


def s_quote(name, c, lines, tm, od):
    """Bodoni 72 Book Italic white ~70 px, key words of line 2 in yellow, phrase by phrase on time, lower third"""
    size = 70
    while max(tw(l, "B72", size, -.01) for l in lines) > 1400 and size > 50: size -= 2
    keys = key_words(lines[1], c) if len(lines) > 1 else set()
    P = []                                       # (line index, phrase)
    for li, ln in enumerate(lines): P += [(li, p) for p in phrases(ln)]
    T = fill_times([list(tm.line(p)) for _, p in P], c.dur, od)
    lh = size * 1.16; H = lh * len(lines); bot = 1080 - 190; top = bot - H
    W = max(tw(l, "B72", size, -.01) for l in lines)
    body = [scrim(960, top + H / 2, min(W + 620, 1920), H + 340), f'<div class="a" id="blk" style="left:0;top:0;width:1920px;height:1080px;transform-origin:960px {top + H / 2:.0f}px">']
    for li, ln in enumerate(lines):
        body.append(f'<div class="a cx b72 w" style="top:{top + li * lh:.0f}px;font-size:{size}px;line-height:1.16;white-space:nowrap">')
        segs = []
        for k, (pl, p) in enumerate(P):
            if pl != li: continue
            ws = []
            for x in p.split():
                ws.append(f'<span class="y">{escape(x)}</span>' if li > 0 and _nz(x) in keys else escape(x))
            segs.append(f'<span id="p{k}" style="display:inline-block;opacity:0;text-shadow:0 4px 22px rgba(0,0,0,.5)">{" ".join(ws)}</span>')
        body.append(" ".join(segs) + "</div>")
    body.append("</div>")
    js = [f'riseIn("#p{k}",{T[k][0]:.3f},.55);' for k in range(len(P))]
    return finish(name, "".join(body), js, c.dur, od, T[0][0]), T


def s_stack(name, c, lines, tm, od):
    """stacked short words, YU 110 white, last one BodoniH yellow (split in two if too wide); each lands on its word"""
    sw, sy = 110, int(110 * ADV["YU"]["_cap"] / ADV["BH"]["_cap"] * 1.08)   # yellow cap height a touch above white
    while max(tw(l, "YU", sw, -.03) for l in lines[:-1]) > 1400 and sw > 70: sw -= 4
    ylines = [lines[-1]] if tw(lines[-1], "BH", sy, -.02) <= 1400 else split2(lines[-1], "BH", sy, -.02)
    while max(tw(l, "BH", sy, -.02) for l in ylines) > 1400 and sy > 80: sy -= 4
    L = [(l, False) for l in lines[:-1]] + [(l, True) for l in ylines]
    T = fill_times([list(tm.line(l)) for l, _ in L], c.dur, od)
    hs = [sy * .92 if y else sw * .92 for _, y in L]; H = sum(hs) + 10; cy = 560; top = cy - H / 2
    W = max(tw(l, "BH", sy, -.02) if y else tw(l, "YU", sw, -.03) for l, y in L)
    body = [scrim(960, cy, min(W + 640, 1920), H + 420), f'<div class="a" id="blk" style="left:0;top:0;width:1920px;height:1080px;transform-origin:960px {cy}px">']
    y0 = top; first_y = True
    for k, (l, yl) in enumerate(L):
        if yl:
            if first_y: y0 += 10; first_y = False
            body.append(f'<div class="a cx bh y" id="s{k}" style="top:{y0:.0f}px;font-size:{sy}px;white-space:nowrap;opacity:0;'
                        f'text-shadow:0 10px 30px rgba(0,0,0,.62),0 3px 8px rgba(0,0,0,.38)">{escape(l)}</div>')
        else:
            body.append(f'<div class="a cx yu w" id="s{k}" style="top:{y0:.0f}px;font-size:{sw}px;white-space:nowrap;opacity:0;'
                        f'text-shadow:0 4px 22px rgba(0,0,0,.45)">{escape(l)}</div>')
        y0 += hs[k]
    body.append("</div>")
    js = [(f'zoomY("#s{k}",{T[k][0]:.3f});' if L[k][1] else f'riseIn("#s{k}",{T[k][0]:.3f});') for k in range(len(L))]
    return finish(name, "".join(body), js, c.dur, od, T[0][0]), T


def smart(t):
    """typographic apostrophes and quotes (’ “ ”) for print-quality type"""
    import re
    t = re.sub(r"(\w)'(\w)", "\\1’\\2", t)
    t = re.sub(r'"([^"]*)"', "“\\1”", t)
    return t


STYLES = dict(big=s_big, giant=s_giant, quote=s_quote, stack=s_stack)


def build(name, verbose=True):
    c = Cue(name); lines = [smart(l.strip()) for l in c.text.split("|") if l.strip()]
    tm = Timer(c)
    # dry pass to find the last spoken overlay word (for the out length), then the real pass
    for l in lines: tm.line(l)
    od = out_len(tm, c); tm = Timer(c)
    _, T = STYLES[c.style](name, c, lines, tm, od)
    if verbose:
        print(f"{name:34s} {c.style:5s} dur {c.dur:.2f} out {od:.2f} lands " + " ".join(f"{t[0]:.2f}" for t in T), flush=True)
    late = [t[0] for t in T if t[0] > c.dur - od - .45]
    if late: print("  ! lands too close to the out:", name, late)
    return name


def names():
    return [k for k in json.load(open(os.path.join(HERE, "cues.json"))) if k.startswith("tx_")]


def build_all():
    return [build(n) for n in names()]


def render_one(n, tries=3):
    """kit.render with retries (npx can briefly fail while a new hyperframes release propagates)"""
    import time
    for k in range(tries):
        if render(n): return True
        time.sleep(20)
    return False


def render_all(sheets=True, only=None):
    bad = []
    for n in (only or names()):
        if not render_one(n): bad.append(n); continue
        if sheets: stills(n)
    print("failed:", bad or "none")
    return bad


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    todo = a or names()
    for n in todo: build(n)
    if "--no-render" not in sys.argv:
        for n in todo:
            if render_one(n): print(stills(n), flush=True)
