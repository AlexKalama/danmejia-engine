"""Ash: "We're not running from a lion, we're not running from a tiger. We're not trying to make sure we're staying alive all day."
Left: a faceted thin-line lion head (mane facets, yellow eyes and outer mane) inside a slow dashed ring, tiger-stripe strokes drawn on a
blurred far layer behind it on "tiger"; right: WE'RE NOT RUNNING / FROM A LION (struck on "lion") / A TIGER (struck on "tiger"),
then "we're not trying to make sure" and STAYING ALIVE / ALL DAY. Parallax layers + slow push."""
import sys, math, random; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

CX, CY = 300, 300


def mir(pts):
    return pts + [(600 - x, y) for x, y in reversed(pts)]


def P(pts, close=True):
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + (" Z" if close else "")


def lion_svg():
    face = mir([(300, 172), (252, 188), (222, 228), (208, 286), (222, 346), (250, 392), (298, 424)])
    out = []
    add = lambda d, cls, col, w, op=1: out.append(
        f'<path class="ln {cls}" pathLength="1" d="{d}" stroke="{col}" stroke-width="{w}" opacity="{op}" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>')
    # mane: outer zigzag (yellow), middle zigzag, rays from the face edge
    n = 26; outer = []; mid = []; rays = []
    for k in range(n):
        a = -math.pi / 2 + 2 * math.pi * k / n
        ro = 268 if k % 2 == 0 else 226
        rm = 205 if k % 2 == 0 else 188
        sy = 1.0 if math.sin(a) < 0 else 1.06
        ex, ey = 102, 130
        ri = 1 / math.sqrt((math.cos(a) / ex) ** 2 + (math.sin(a) / ey) ** 2) + 10
        outer.append((CX + ro * math.cos(a), CY + 20 + ro * math.sin(a) * sy))
        mid.append((CX + rm * math.cos(a), CY + 20 + rm * math.sin(a) * sy))
        rays.append(f"M{CX + ri * math.cos(a):.1f} {CY + 4 + ri * math.sin(a):.1f} L{outer[-1][0]:.1f} {outer[-1][1]:.1f}")
    for r in rays: add(r, "mr", "#FFFFFF", 1.6, .42)
    add(P(mid), "mr", "#FFFFFF", 1.6, .5)
    add(P(outer), "mo", Y, 2.6, 1)
    # ears
    add("M236 206 Q208 166 228 140 Q256 146 266 184", "fc", "#FFFFFF", 2.4)
    add("M364 206 Q392 166 372 140 Q344 146 334 184", "fc", "#FFFFFF", 2.4)
    add(P(face), "fc", "#FFFFFF", 2.6)
    # brow, bridge, nose, mouth, muzzle
    for d in ["M230 240 L284 232", "M370 240 L316 232", "M288 236 L280 314", "M312 236 L320 314", "M272 314 L328 314 L300 344 Z",
              "M300 344 L300 368", "M300 368 Q284 386 260 380", "M300 368 Q316 386 340 380",
              "M260 380 Q238 360 252 328", "M340 380 Q362 360 348 328", "M276 400 Q300 412 324 400",
              "M222 286 L252 328", "M378 286 L348 328"]:
        add(d, "fc", "#FFFFFF", 2.2)
    for d in ["M236 266 Q258 250 282 264 Q258 274 236 266 Z", "M364 266 Q342 250 318 264 Q342 274 364 266 Z"]:
        add(d, "ey", Y, 2.6)
    dots = "".join(f'<circle class="vd" cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="{Y}" opacity="0"/>' for i, (x, y) in enumerate(outer) if i % 2 == 0)
    eyes = '<circle class="vd2" cx="259" cy="263" r="4" fill="#FFE300" opacity="0"/><circle class="vd2" cx="341" cy="263" r="4" fill="#FFE300" opacity="0"/>'
    return "".join(out) + dots + eyes


def stripes_svg(seed=11):
    """tiger-stripe motif in a 700x700 field (centre 350,350): tapered stripe shapes sweeping in from both sides,
    clipped to the medallion circle and faded toward the centre (behind the lion's face)"""
    r = random.Random(seed); out = []
    for k in range(13):
        left = k % 2 == 0
        y0 = 80 + k * 44 + r.uniform(-8, 8)
        L = r.uniform(170, 250); w = r.uniform(12, 20); bend = r.uniform(-40, 40)
        x0 = 20 if left else 680; s = 1 if left else -1
        tx, ty = x0 + s * L, y0 + bend * .5 + r.uniform(16, 40)
        d = (f"M{x0} {y0 - w} C{x0 + s * L * .35:.0f} {y0 - w + bend * .4:.0f} {x0 + s * L * .7:.0f} {ty - w * .5:.0f} {tx:.0f} {ty:.0f} "
             f"C{x0 + s * L * .6:.0f} {ty + w * .2:.0f} {x0 + s * L * .3:.0f} {y0 + w + bend * .3:.0f} {x0} {y0 + w}")
        out.append(f'<path class="ln ts" pathLength="1" d="{d}" stroke="{Y}" stroke-width="2" style="stroke-dasharray:1 1;stroke-dashoffset:1;fill:rgba(255,227,0,0)"/>')
    return ('<defs><clipPath id="cc"><circle cx="350" cy="350" r="314"/></clipPath>'
            '<radialGradient id="rg"><stop offset="0" stop-color="#000"/><stop offset=".42" stop-color="#000"/><stop offset=".8" stop-color="#fff"/></radialGradient>'
            '<mask id="mk"><rect width="700" height="700" fill="url(#rg)"/></mask></defs>'
            '<g clip-path="url(#cc)" mask="url(#mk)">' + "".join(out) + '</g>')


def build(name="lion"):
    c = Cue(name); dur = c.dur
    t_we, t_not, t_run = times(c, "We're not running")
    t_from, t_a, t_lion = times(c, "from a lion")
    t_we2 = c.at("we're"); t_a2, t_tiger = times(c, "a tiger")
    tt = times(c, "We're not trying to make sure")
    t_st, t_al, t_all, t_day = times(c, "staying alive all day")
    LX, LY, LS = 205, 280, 560          # lion box (600 units -> 560 px)
    TX = 870                            # text column
    body = [amb_html(520, 560, 1400), gl("gl1", LX + 300, LY + 320, 760), gl("gl2", 1360, 780, 900),
            label("SURVIVAL INSTINCT", 130, 100, "lab", 24, Y),
            '<div class="rule" id="lr" style="left:130px;top:138px;width:280px;transform-origin:left"></div>',
            # far layer: tiger stripes (blurred, slower)
            f'<div class="fs" id="far" style="filter:blur(1.6px)"><svg class="a" viewBox="0 0 700 700" style="left:{LX + 280 - 350}px;top:{LY + 299 - 350}px;width:700px;height:700px">'
            + stripes_svg() + '</svg></div>',
            # mid layer: ring
            f'<div class="fs" id="mid"><svg class="a" viewBox="0 0 700 700" style="left:{LX + 280 - 350}px;top:{LY + 299 - 350}px;width:700px;height:700px">'
            f'<circle id="ring" cx="350" cy="350" r="338" fill="none" stroke="#FFFFFF" stroke-width="1.4" stroke-dasharray="2 10" opacity="0"/>'
            f'<circle id="ring2" class="ln" pathLength="1" cx="350" cy="350" r="318" stroke="{Y}" stroke-width="1.6" opacity=".55" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
            '</svg></div>',
            # near layer: the lion
            f'<div class="fs" id="near"><svg class="a" id="lion" viewBox="0 0 600 600" style="left:{LX}px;top:{LY}px;width:{LS}px;height:{LS}px;'
            f'filter:drop-shadow(0 0 10px rgba(255,227,0,.25))">' + lion_svg() + '</svg></div>',
            # text column
            T("l1", W("WE'RE NOT RUNNING", "", "a1"), TX, 236, 1000, 58, "yu w", "left", "white-space:nowrap"),
            T("l2", '<span style="position:relative;display:inline-block">' + W("FROM A LION", "", "a2") + strk("s1", -14, 40, 0, "width:auto;right:-14px;height:8px") + '</span>',
              TX, 306, 1010, 96, "ar w", "left", "white-space:nowrap"),
            T("l3", '<span style="position:relative;display:inline-block">' + W("A TIGER", "", "a3") + strk("s2", -14, 40, 0, "width:auto;right:-14px;height:8px") + '</span>',
              TX, 426, 1010, 96, "ar w", "left", "white-space:nowrap"),
            f'<div class="rule" id="sep" style="left:{TX}px;top:590px;width:860px;height:1px;opacity:.45;transform-origin:left"></div>',
            T("l4", W("WE'RE NOT TRYING TO MAKE SURE", "", "a4"), TX, 624, 1000, 40, "yu g", "left", "white-space:nowrap"),
            T("l5", W("staying alive", "", "a5"), TX - 6, 690, 1010, 136, "bh", "left", f"white-space:nowrap;color:{Y}"),
            T("l6", W("ALL DAY.", "", "a6"), TX, 838, 1010, 104, "ar w", "left", "white-space:nowrap"),
            f'<div class="streak" id="stk" style="left:0;top:952px;width:520px"></div>',
            ]
    js = [ambient(dur, (1, 1.04)), 'tl.set(["#gl1","#gl2"],{opacity:0},0);',
          words_on("#lab", [0.05], 0, .6), 'grow("#lr",.05,.8);',
          # lion draws in (mane first, then face, eyes last)
          f'tl.to("#lion .mo",{{strokeDashoffset:0,duration:1.0,ease:"power2.inOut"}},0.05);',
          f'tl.to("#lion .mr",{{strokeDashoffset:0,duration:.9,ease:"expo.out",stagger:{{each:.012,from:"start"}}}},0.15);',
          f'tl.to("#lion .fc",{{strokeDashoffset:0,duration:.7,ease:"power2.out",stagger:.03}},0.3);',
          f'tl.to("#lion .ey",{{strokeDashoffset:0,duration:.4,ease:"power2.out"}},{t_lion - .15:.3f});',
          f'tl.to("#lion .vd,#lion .vd2",{{opacity:1,duration:.3,stagger:.02}},{t_lion - .1:.3f});',
          f'tl.fromTo("#lion",{{scale:.9,opacity:0}},{{scale:1,opacity:1,duration:1.2,ease:"expo.out"}},0.05);',
          f'tl.fromTo("#gl1",{{opacity:0,scale:.7}},{{opacity:.9,scale:1,duration:1.2,ease:"power2.out"}},{t_lion - .3:.3f});',
          f'tl.to("#ring",{{opacity:.5,duration:.8}},.2);tl.to("#ring2",{{strokeDashoffset:0,duration:1.4,ease:"power2.inOut"}},.25);',
          f'tl.fromTo("#ring",{{rotation:0,svgOrigin:"350 350"}},{{rotation:40,duration:{dur:.2f},ease:"none"}},0);',
          # parallax: far slow + blurred, near faster
          f'tl.fromTo("#far",{{x:-24,y:10,scale:1.05}},{{x:30,y:-8,scale:1,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#mid",{{x:10}},{{x:-14,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#near",{{x:16,y:6}},{{x:-30,y:-6,duration:{dur:.2f},ease:"none"}},0);',
          # text: lion
          words_on("#l1 .a1", [t_we, t_not, t_run], .06, .55),
          words_on("#l2 .a2", [t_from, t_a, t_lion], .06, .55),
          strike_js("s1", t_lion + .22, .42), f'press("#l2",{t_lion + .22:.3f});',
          f'dim("#l2",{t_lion + .6:.3f},.45,.6);',
          # tiger: stripes draw behind, lion recedes a little
          words_on("#l3 .a3", [t_a2, t_tiger], .06, .55),
          f'tl.to("#far .ts",{{strokeDashoffset:0,duration:.9,ease:"expo.out",stagger:{{each:.035,from:"edges"}}}},{t_tiger - .3:.3f});',
          f'tl.to("#far .ts",{{fill:"rgba(255,227,0,.16)",duration:.8,ease:"power2.out",stagger:.03}},{t_tiger + .2:.3f});',
          f'tl.to("#lion",{{opacity:.55,duration:.6}},{t_tiger:.3f});',
          strike_js("s2", t_tiger + .3, .42), f'press("#l3",{t_tiger + .3:.3f});',
          f'dim("#l3",{t_tiger + .7:.3f},.45,.6);dim("#l1",{t_tiger + .7:.3f},.55,.6);',
          f'grow("#sep",{tt[0] - .1:.3f},.8);',
          words_on("#l4 .a4", tt, .05, .5, 18, 10),
          # staying alive all day: everything above recedes, the end line lands
          f'tl.to(["#lion","#far"],{{opacity:.22,filter:"blur(3px)",duration:.7,ease:"power2.out"}},{t_st - .2:.3f});',
          f'tl.to("#ring2",{{opacity:.25,duration:.6}},{t_st - .2:.3f});',
          words_on("#l5 .a5", [t_st, t_al], .06, .55),
          words_on("#l6 .a6", [t_all, t_day], .06, .55),
          f'tl.fromTo("#gl2",{{opacity:0,scale:.6}},{{opacity:.9,scale:1,duration:.9,ease:"power2.out"}},{t_st:.3f});',
          f'tl.fromTo("#l5",{{textShadow:"0 0 0px rgba(255,227,0,0)"}},{{textShadow:"0 0 34px rgba(255,227,0,.55)",duration:.6}},{t_al + .1:.3f});',
          f'streak("#stk",{t_day:.3f},{TX - 200},{TX + 900},.7);',
          ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("lion"); print(stills("lion", 12))
