"""Vertical (9:16, 1080x1920) section dividers for the Shorts: the approved g_divider.py look re-laid out for a phone.
Same glow, corner-tick frame, light sweep, YU title with the yellow rule wiping under it, the streak and the strike,
same Cue timing (Cue("dv_money") etc.), same words. Title and label wrap into stacked lines that fit the safe box
x 64-888 / y 288-1150 (centre x 476, y 719); the camera push and the exit scale pivot on the safe centre.
Run:  cd gfx && GFX_PORTRAIT=1 PATH=$HOME/.local/bin:$PATH python3 v_divider.py [dv_money ...]"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from kit import *
from dividers import DV

CX, CY = 476, 719                      # safe-box centre
# glyph advances (em) measured from the font files: YU-Helvetica Bold and Metropolis Medium caps
ADV_YU = dict(A=.722, B=.722, C=.722, D=.722, E=.667, F=.611, G=.778, H=.722, I=.278, J=.556, K=.722, L=.611, M=.833, N=.722,
              O=.778, P=.667, Q=.778, R=.722, S=.667, T=.611, U=.722, V=.667, W=.944, X=.667, Y=.667, Z=.611)
ADV_MM = dict(A=.754, B=.688, C=.685, D=.762, E=.632, F=.617, G=.744, H=.727, I=.253, J=.542, K=.673, L=.563, M=.858, N=.771,
              O=.809, P=.649, Q=.809, R=.659, S=.62, T=.633, U=.749, V=.754, W=1.08, X=.702, Y=.679, Z=.646)
SP_YU, SP_MM = .278, .286


def em(txt, adv, sp, track):
    return sum(adv.get(ch, sp if ch == " " else .6) + track for ch in txt)


def splits(words, n):
    """every way to cut the word list into n consecutive lines"""
    if n == 1: yield [" ".join(words)]; return
    for i in range(1, len(words) - n + 2):
        for rest in splits(words[i:], n - 1): yield [" ".join(words[:i])] + rest


def fit_title(txt, maxw=720, top=140):
    """biggest size (<=140) over all stackings of <=3 lines; fewer lines win a tie"""
    best = None; w = txt.split()
    for n in range(1, min(3, len(w)) + 1):
        for ls in splits(w, n):
            fs = int(min(top, min(maxw / em(l, ADV_YU, SP_YU, -.015) for l in ls)))
            if best is None or fs > best[0]: best = (fs, ls)
    return best


def fit_label(txt, maxw=780):
    """mono label: fewest lines that fit even at the entrance tracking (.55em), then the biggest size 40/38/36"""
    w = txt.split()
    for n in range(1, len(w) + 1):
        for fs in (40, 38, 36):
            ok = [ls for ls in splits(w, n) if max(em(l, ADV_MM, SP_MM, .55) for l in ls) * fs <= maxw]
            if ok: return fs, min(ok, key=lambda ls: max(em(l, ADV_MM, SP_MM, .24) for l in ls))
    raise ValueError(txt)


def build(key):
    name = "v_" + key
    c = Cue(key); dur = c.dur; spec = DV[key]
    main = next(x for x in spec if x[0] == "main"); pre = next((x for x in spec if x[0] == "pre"), None); strike = next((x for x in spec if x[0] == "strike"), None)
    tm = c.at(main[2], after=0) - .05                       # the title lands on its spoken word
    tp = c.at(pre[2], after=0) - .05 if pre else None
    ts = c.at(strike[2], after=0) if strike else None
    fs, tlines = fit_title(main[1]); lh = round(fs * .96)
    lfs, llines = fit_label(pre[1]) if pre else (0, [])
    llh = round(lfs * 1.3); gap = 56 if pre else 0
    title_h = lh * len(tlines); block = llh * len(llines) + gap + title_h + 46
    y0 = CY - block // 2                                    # top of the whole block (label, title, rule)
    ty = y0 + llh * len(llines) + gap; ry = ty + title_h + 46
    fw = 760; fh = min(780, max(560, block + 300)); fx, fy = CX - fw // 2, CY - fh // 2
    sk = max(6, fs // 14)
    lines_html = "".join(
        f'<div><div style="display:inline-block;position:relative;white-space:nowrap">{spans(l)}'
        + (f'<div class="rule sk" style="left:-2%;right:-2%;top:52%;height:{sk}px;box-shadow:0 0 18px rgba(255,227,0,.6)"></div>' if strike else '')
        + '</div></div>' for l in tlines)
    body = [
        f'<div class="glow" id="gl" style="left:{CX-450}px;top:{CY-450}px;width:900px;height:900px;opacity:0"></div>',
        f'<div class="a" id="fr" style="left:{fx}px;top:{fy}px;width:{fw}px;height:{fh}px">'
        f'<div class="tick" style="left:0;top:0;width:34px;height:34px;border-width:2px 0 0 2px"></div>'
        f'<div class="tick" style="right:0;top:0;width:34px;height:34px;border-width:2px 2px 0 0"></div>'
        f'<div class="tick" style="left:0;bottom:0;width:34px;height:34px;border-width:0 0 2px 2px"></div>'
        f'<div class="tick" style="right:0;bottom:0;width:34px;height:34px;border-width:0 2px 2px 0"></div></div>',
        f'<div class="streak" id="sw" style="left:0;top:0;width:520px;height:1920px;opacity:0;'
        f'background:linear-gradient(90deg,transparent,rgba(255,227,0,.10),rgba(255,255,255,.16),rgba(255,227,0,.10),transparent)"></div>',
        f'<div class="fs" id="wrap">',
        (f'<div class="a mm y" id="lab" style="left:64px;width:824px;text-align:center;top:{y0}px;font-size:{lfs}px;line-height:{llh}px;opacity:0">'
         + "".join(f'<div style="white-space:nowrap">{spans(l)}</div>' for l in llines) + '</div>' if pre else ''),
        f'<div class="a" style="left:64px;width:824px;text-align:center;top:{ty}px"><div style="display:inline-block;position:relative">'
        f'<div class="yu w" id="tt" style="font-size:{fs}px;line-height:{lh}px;text-align:center">{lines_html}</div>'
        f'<div class="rule" id="ru" style="left:0;right:0;bottom:-46px;height:3px;box-shadow:0 0 16px rgba(255,227,0,.45)"></div>'
        '</div></div>',
        f'<div class="streak" id="stk" style="left:{CX-180}px;top:{ry-1}px;width:360px;height:4px"></div>',
        '</div>',
    ]
    js = [
        f'gsap.set("#cam,#wrap",{{transformOrigin:"{CX}px {CY}px"}});',
        f'push("#cam",{dur:.2f},1,1.045);',
        f'tl.fromTo("#sw",{{x:-600,opacity:0}},{{x:1120,opacity:1,duration:.9,ease:"power2.inOut"}},0);tl.to("#sw",{{opacity:0,duration:.2}},.75);',
        f'fadeIn("#gl",0,.8);drift("#gl",{dur:.2f},30,-24);',
        f'tl.fromTo("#fr .tick",{{opacity:0,scale:1.8}},{{opacity:.9,scale:1,duration:.55,ease:"expo.out",stagger:.04}},0);',
        f'tl.fromTo("#fr",{{scale:1.04}},{{scale:1,duration:.7,ease:"expo.out"}},0);',
    ]
    if pre:
        js.append(f'tl.fromTo("#lab",{{opacity:0,letterSpacing:"0.55em",filter:"blur(10px)"}},{{opacity:1,letterSpacing:"0.24em",filter:"blur(0px)",duration:.55,ease:"expo.out"}},{max(tp, .05):.3f});')
    js += [
        f'letters("#tt span",{max(tm, .1):.3f},.02,.45);',
        f'tl.fromTo("#ru",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:.6,ease:"expo.inOut"}},{max(tm, .1) + .15:.3f});',
        f'streak("#stk",{max(tm, .1) + .3:.3f},-232,232,.7);',
        f'tl.fromTo("#tt",{{letterSpacing:"-0.03em"}},{{letterSpacing:"-0.015em",duration:{dur:.2f},ease:"none"}},0);',
    ]
    if strike:
        js.append(f'tl.fromTo("#tt .sk",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:.45,ease:"expo.inOut",stagger:.08}},{ts:.3f});')
    js += [f'tl.to("#wrap,#fr",{{opacity:0,filter:"blur(16px)",scale:1.03,duration:.35,ease:"power2.in"}},{dur-.35:.3f});',
           f'tl.to("#gl",{{opacity:0,duration:.35}},{dur-.35:.3f});']
    write(name, "".join(body), "\n".join(js), dur)
    print(name, f"dur {dur}", f"title {fs}px {tlines}", f"label {lfs}px {llines}" if pre else "", f"frame y {fy}-{fy+fh}", flush=True)
    return name


if __name__ == "__main__":
    if not PORTRAIT: sys.exit("run with GFX_PORTRAIT=1")
    for k in (sys.argv[1:] or list(DV)):
        n = build(k); render(n); print(stills(n))
