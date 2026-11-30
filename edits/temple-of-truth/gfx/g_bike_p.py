"""PORTRAIT (9:16) port of g_bike for the Temple Shorts. Same words, same cue ("bike"), same beats.
A thin-line bicycle (wheels turning, speed lines, yellow ground line) draws in on "ride a bike" at the top, the line-art plane
(gliding, contrail, faint dashed flight arc behind) draws in under it on "fly a plane", NOT / STRAIGHT AWAY lands under the
pair on the first "straight away" and is pressed on the second, YOU DON'T LEARN THESE THINGS / RIGHT AWAY. follows. On "takes"
that small line and the captions clear, the stack shrinks up to the top and a row of 30 day bars fills one by one and grows like a chart: CONSISTENCY /
every single day.  Layout in the safe box x 64-888 / y 288-1600 (GFX_SAFE_CENTER scales it).
Run: cd gfx && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 <venv python> g_bike_p.py"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *
from g_bike import BIKE, PLANE

CX = 476                     # centre of the safe column
S = 1.75                     # icon scale (240x160 units -> 420x280 px)
IY1, IY2 = 372, 722          # bike / plane svg tops
TX, TW = 64, 824


def build(name="bike_p", key="bike"):
    c = Cue(key); dur = c.dur
    t_dont = c.at("don't"); t_ride = c.at("ride"); t_bike = c.at("bike"); t_s1, t_a1 = times(c, "straight away")
    t_fly = c.at("fly"); t_plane = c.at("plane"); t_s2, t_a2 = times(c, "straight away")
    tr = times(c, "You don't learn these things right away")
    t_takes = c.at("takes"); t_con = c.at("consistency"); te = times(c, "every single day")
    N = 30; x0, x1, by, BH = 104, 848, 1062, 150
    bars = "".join(f'<div class="a db" id="db{i}" style="left:{x0 + (x1 - x0) * i / (N - 1) - 4:.0f}px;top:{by - BH}px;width:8px;height:{BH}px;'
                   f'background:#FFFFFF;opacity:0;transform-origin:50% 100%;transform:scaleY({18 / BH:.3f});border-radius:4px"></div>' for i in range(N))
    speed = "".join(f'<path class="ln spd" d="M{-10 - k * 8} {70 + k * 22}H{-60 - k * 14}" stroke="#FFFFFF" opacity="0"/>' for k in range(3))
    gy = IY1 + 153 * S       # bike ground line y
    fade_h = (f'<defs><linearGradient id="hz" gradientUnits="userSpaceOnUse" x1="64" x2="888" y1="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
              f'<stop offset=".2" stop-color="#fff"/><stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>')
    body = [f'<style>#cam{{transform-origin:540px 842px}}</style>',
            amb_html(476, 760, 1400), gl("g1", CX, IY1 + 90 * S, 520), gl("g2", CX, IY2 + 90 * S, 520), gl("g3", CX, 1080, 1000),
            label("LEARNING", 96, 300, "lab", 28, Y),
            '<div class="rule" id="lr" style="left:96px;top:344px;width:190px;transform-origin:left"></div>',
            # far layer: faint horizon at the bike's ground + dashed flight arc behind the plane (blurred)
            f'<div class="fs" id="far" style="filter:blur(2px)"><svg class="a" viewBox="0 0 1080 1920" style="left:0;top:0;width:1080px;height:1920px">{fade_h}'
            f'<path d="M64 {gy:.0f}H888" stroke="url(#hz)" stroke-width="1.5" opacity=".10"/>'
            '<path id="arc" class="ln" pathLength="1" d="M150 1010Q470 690 870 770" stroke="#FFFFFF" stroke-width="1.6" opacity=".18" style="stroke-dasharray:1 1;stroke-dashoffset:1"/></svg></div>',
            '<div class="fs" id="top"><div class="fs" id="near">',
            f'<svg class="a" id="bks" viewBox="0 0 240 160" style="left:{CX - 120 * S:.0f}px;top:{IY1}px;width:{240 * S:.0f}px;height:{160 * S:.0f}px;stroke:#FFFFFF;stroke-width:1.8">'
            f'<g style="stroke-dasharray:1 1">{speed}{BIKE}</g><path id="gr" class="ln" pathLength="1" d="M-40 153H280" stroke="{Y}" stroke-width="2" style="stroke-dasharray:1 1;stroke-dashoffset:1"/></svg>',
            f'<svg class="a" id="pls" viewBox="0 0 240 160" style="left:{CX - 120 * S:.0f}px;top:{IY2}px;width:{240 * S:.0f}px;height:{160 * S:.0f}px;stroke:#FFFFFF;stroke-width:1.8">'
            f'<path id="ct1" class="ln" pathLength="1" d="M24 86H-100" stroke="{Y}" stroke-width="2" opacity=".8" style="stroke-dasharray:1 1;stroke-dashoffset:-1"/>'
            f'<path id="ct2" class="ln" pathLength="1" d="M30 96H-70" stroke="#FFFFFF" stroke-width="1.4" opacity=".5" style="stroke-dasharray:1 1;stroke-dashoffset:-1"/>'
            f'<g style="stroke-dasharray:1 1">{PLANE}</g></svg>',
            T("cb", "RIDE A BIKE", CX - 300, IY1 + 160 * S + 14, 600, 28, "mm g", "center"),
            T("cp", "FLY A PLANE", CX - 300, IY2 + 152 * S, 600, 28, "mm g", "center"),
            '</div>',
            T("ns", W("NOT", "ar", "nw") + "<br>" + f'<span class="nw ar" style="display:inline-block;color:{Y}">STRAIGHT</span> '
              f'<span class="nw ar" style="display:inline-block;color:{Y}">AWAY</span>', TX, 1054, TW, 72, "w", "center", "white-space:nowrap;line-height:.98"),
            T("rl", W("YOU DON'T LEARN THESE THINGS", "", "rw") + "<br>" + W("RIGHT AWAY.", "", "rw"), TX, 1214, TW, 44, "yu g", "center",
              "white-space:nowrap;line-height:1.12"), '</div>',
            f'<div class="rule" id="bl" style="left:{x0 - 24}px;top:{by + 10}px;width:{x1 - x0 + 48}px;height:1px;opacity:.35;transform-origin:left"></div>',
            bars,
            T("cn", spans("CONSISTENCY", "tx"), TX, 1100, TW, 84, "ar", "center", "white-space:nowrap"),
            T("ev", W("every single day", "", "ew"), TX, 1192, TW, 84, "bh w", "center", "white-space:nowrap"),
            ]
    js = [ambient(dur, (1, 1.035)), 'tl.set(["#g1","#g2","#g3"],{opacity:0},0);',
          words_on("#lab", [0.05], 0, .6), 'grow("#lr",.05,.8);',
          f'tl.fromTo("#far",{{x:-20,y:10,scale:1.03}},{{x:18,y:-10,scale:1,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#near",{{x:8}},{{x:-12,duration:{dur:.2f},ease:"none"}},0);',
          # bike
          f'tl.fromTo("#bks",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:1.0,ease:"expo.out"}},{t_ride - .35:.3f});',
          f'draw("#bks .d",{t_ride - .35:.3f},.9);draw("#gr",{t_ride - .2:.3f},1.0);',
          f'tl.fromTo("#g1",{{opacity:0}},{{opacity:.7,duration:.6}},{t_bike:.3f});',
          f'tl.fromTo("#wr",{{rotation:0}},{{rotation:720,svgOrigin:"55 110",duration:{dur - t_ride:.2f},ease:"power1.out"}},{t_ride - .3:.3f});',
          f'tl.fromTo("#wf",{{rotation:0}},{{rotation:720,svgOrigin:"185 110",duration:{dur - t_ride:.2f},ease:"power1.out"}},{t_ride - .3:.3f});',
          f'tl.fromTo("#crk",{{rotation:0}},{{rotation:540,svgOrigin:"115 110",duration:{dur - t_ride:.2f},ease:"power1.out"}},{t_ride - .3:.3f});',
          f'tl.fromTo("#bks .spd",{{opacity:0,x:30}},{{opacity:.6,x:-20,duration:.5,stagger:.08,ease:"power2.out",repeat:5,repeatDelay:.5}},{t_bike:.3f});',
          words_on("#cb", [t_ride], .06, .5),
          # NOT STRAIGHT AWAY
          words_on("#ns .nw", [t_s1 - .12, t_s1, t_a1], .06, .5),
          # plane
          f'tl.fromTo("#pls",{{opacity:0,x:-80,y:30}},{{opacity:1,x:0,y:0,duration:1.1,ease:"expo.out"}},{t_fly - .35:.3f});',
          f'draw("#pls .d",{t_fly - .35:.3f},.9);',
          f'tl.to("#ct1,#ct2",{{strokeDashoffset:0,duration:1.2,ease:"power2.out",stagger:.1}},{t_plane - .1:.3f});',
          f'tl.fromTo("#pls",{{rotation:0}},{{rotation:-5,y:-14,duration:{dur - t_plane:.2f},ease:"sine.inOut"}},{t_plane:.3f});',
          f'draw("#arc",{t_fly:.3f},1.6);',
          f'tl.fromTo("#g2",{{opacity:0}},{{opacity:.7,duration:.6}},{t_plane:.3f});',
          words_on("#cp", [t_fly], .06, .5),
          f'press("#ns",{t_s2:.3f});tl.fromTo("#ns",{{textShadow:"0 0 0px rgba(255,227,0,0)"}},{{textShadow:"0 0 30px rgba(255,227,0,.45)",duration:.4,yoyo:true,repeat:1}},{t_s2:.3f});',
          words_on("#rl .rw", tr, .05, .45, 14, 8),
          # consistency: the stack shrinks to the top, bars fill one by one and grow
          f'dim("#ns",{t_takes:.3f},.5,.5);out("#rl",{t_takes:.3f},.45);dim("#bks",{t_takes:.3f},.5,.5);dim("#pls",{t_takes:.3f},.5,.5);out("#cb,#cp",{t_takes:.3f},.45);',
          f'tl.to("#top",{{scale:.55,y:0,transformOrigin:"{CX}px {IY1}px",duration:.8,ease:"expo.inOut"}},{t_takes - .25:.3f});',
          f'tl.to("#far",{{opacity:0,duration:.6}},{t_takes - .25:.3f});',
          f'grow("#bl",{t_takes - .1:.3f},.7);',
          f'tl.to(".db",{{opacity:.25,duration:.3,stagger:.008}},{t_takes - .1:.3f});',
          ]
    span = te[2] + .5 - (t_con - .05)
    for i in range(N):
        h = 18 + (BH - 18) * (i / (N - 1)) ** 1.3
        t = t_con - .05 + span * i / (N - 1)
        js.append(f'tl.to("#db{i}",{{opacity:1,background:"{Y}",scaleY:{h / BH:.3f},boxShadow:"0 0 14px rgba(255,227,0,.6)",duration:.35,ease:"back.out(2)"}},{t:.3f});')
    js += [f'letters("#cn span",{t_con - .1:.3f},.03,.6);',
           f'tl.fromTo("#g3",{{opacity:0,scale:.7}},{{opacity:.8,scale:1,duration:1.0}},{t_con:.3f});',
           words_on("#ev .ew", te, .06, .55)]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("bike_p"); print(stills("bike_p"))
