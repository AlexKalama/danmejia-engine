"""Ash: "You don't learn to ride a bike straight away. You don't learn to fly a plane straight away ... It takes consistency every
single day".  A thin-line bicycle (wheels turning, speed lines) and a line-art plane (gliding, contrail) draw in on their words,
NOT STRAIGHT AWAY lands on "straight away", then a row of 30 day bars fills one by one and grows like a chart:
CONSISTENCY / every single day."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

BIKE = ('<g id="bk">'
        '<g id="wr"><circle class="ln d" pathLength="1" cx="55" cy="110" r="42"/><path class="ln sp" d="M55 72V148M17 110H93M28 83L82 137M82 83L28 137" opacity=".35"/></g>'
        '<g id="wf"><circle class="ln d" pathLength="1" cx="185" cy="110" r="42"/><path class="ln sp" d="M185 72V148M147 110H223M158 83L212 137M212 83L158 137" opacity=".35"/></g>'
        '<path class="ln d" pathLength="1" d="M55 110L115 110L100 58Z"/><path class="ln d" pathLength="1" d="M100 58L168 58L115 110"/>'
        '<path class="ln d" pathLength="1" d="M164 46L185 110"/><path class="ln d" pathLength="1" d="M164 46L160 34L178 32"/>'
        '<path class="ln d" pathLength="1" d="M100 58L97 48M86 46H110"/>'
        '<g id="crk"><circle class="ln d" pathLength="1" cx="115" cy="110" r="8"/><path class="ln d" pathLength="1" d="M115 110L126 124M121 124H131"/></g></g>')
PLANE = ('<g id="pl"><path class="ln d" pathLength="1" d="M22 90Q30 78 58 78L192 78Q222 80 232 90Q222 102 192 102L58 102Q30 102 22 90Z"/>'
         '<path class="ln d" pathLength="1" d="M44 78L26 42L46 42L76 78"/>'
         '<path class="ln d" pathLength="1" d="M118 98L88 140L110 140L152 98"/>'
         '<path class="ln d" pathLength="1" d="M44 94L24 108L38 108L60 96"/>'
         '<path class="ln d" pathLength="1" d="M210 82Q222 84 226 90" stroke="#FFE300"/>'
         '<path class="ln win" d="M84 87H196" stroke-dasharray="3 9" opacity=".7"/></g>')


def build(name="bike"):
    c = Cue(name); dur = c.dur
    t_dont = c.at("don't"); t_ride = c.at("ride"); t_bike = c.at("bike"); t_s1, t_a1 = times(c, "straight away")
    t_fly = c.at("fly"); t_plane = c.at("plane"); t_s2, t_a2 = times(c, "straight away")
    tr = times(c, "You don't learn these things right away")
    t_takes = c.at("takes"); t_con = c.at("consistency"); te = times(c, "every single day")
    BXC, PXC, IY, S = 640, 1280, 250, 1.6        # icon centres, top, scale (240x160 units)
    N = 30; x0, x1, by = 330, 1590, 706
    bars = "".join(f'<div class="a db" id="db{i}" style="left:{x0 + (x1 - x0) * i / (N - 1) - 3:.0f}px;top:{by - 90}px;width:6px;height:90px;'
                   f'background:#FFFFFF;opacity:0;transform-origin:50% 100%;transform:scaleY({14 / 90:.3f});border-radius:3px"></div>' for i in range(N))
    speed = "".join(f'<path class="ln spd" d="M{-10 - k * 8} {70 + k * 22}H{-60 - k * 14}" stroke="#FFFFFF" opacity="0"/>' for k in range(3))
    body = [amb_html(960, 420, 1500), gl("g1", BXC, IY + 90, 520), gl("g2", PXC, IY + 90, 520), gl("g3", 960, 700, 1100),
            label("LEARNING", 130, 100, "lab", 24, Y),
            '<div class="rule" id="lr" style="left:130px;top:138px;width:190px;transform-origin:left"></div>',
            # far layer: faint horizon + dashed flight arc (blurred)
            '<div class="fs" id="far" style="filter:blur(2px)"><svg class="a" viewBox="0 0 1920 1080" style="left:0;top:0;width:1920px;height:1080px">'
            '<path d="M0 360H1920" stroke="#FFFFFF" stroke-width="1.5" opacity=".08"/>'
            '<path id="arc" class="ln" pathLength="1" d="M1000 400Q1280 120 1700 200" stroke="#FFFFFF" stroke-width="1.6" opacity=".18" style="stroke-dasharray:1 1;stroke-dashoffset:1"/></svg></div>',
            '<div class="fs" id="top"><div class="fs" id="near">',
            f'<svg class="a" id="bks" viewBox="0 0 240 160" style="left:{BXC - 120 * S:.0f}px;top:{IY}px;width:{240 * S:.0f}px;height:{160 * S:.0f}px;stroke:#FFFFFF;stroke-width:1.8">'
            f'<g style="stroke-dasharray:1 1">{speed}{BIKE}</g><path id="gr" class="ln" pathLength="1" d="M-40 153H280" stroke="{Y}" stroke-width="2" style="stroke-dasharray:1 1;stroke-dashoffset:1"/></svg>',
            f'<svg class="a" id="pls" viewBox="0 0 240 160" style="left:{PXC - 120 * S:.0f}px;top:{IY}px;width:{240 * S:.0f}px;height:{160 * S:.0f}px;stroke:#FFFFFF;stroke-width:1.8">'
            f'<path id="ct1" class="ln" pathLength="1" d="M24 86H-100" stroke="{Y}" stroke-width="2" opacity=".8" style="stroke-dasharray:1 1;stroke-dashoffset:-1"/>'
            f'<path id="ct2" class="ln" pathLength="1" d="M30 96H-70" stroke="#FFFFFF" stroke-width="1.4" opacity=".5" style="stroke-dasharray:1 1;stroke-dashoffset:-1"/>'
            f'<g style="stroke-dasharray:1 1">{PLANE}</g></svg>',
            T("cb", "RIDE A BIKE", BXC - 300, IY + 160 * S + 22, 600, 22, "mm g", "center"),
            T("cp", "FLY A PLANE", PXC - 300, IY + 160 * S + 22, 600, 22, "mm g", "center"),
            '</div>',
            T("ns", W("NOT", "ar", "nw") + " " + f'<span class="nw ar" style="display:inline-block;color:{Y}">STRAIGHT</span> '
              f'<span class="nw ar" style="display:inline-block;color:{Y}">AWAY</span>', 0, 600, 1920, 84, "w", "center", "white-space:nowrap"),
            T("rl", W("YOU DON'T LEARN THESE THINGS RIGHT AWAY.", "", "rw"), 0, 712, 1920, 34, "yu g", "center", "white-space:nowrap"), '</div>',
            f'<div class="rule" id="bl" style="left:{x0 - 20}px;top:{by + 8}px;width:{x1 - x0 + 40}px;height:1px;opacity:.35;transform-origin:left"></div>',
            bars,
            T("cn", spans("CONSISTENCY", "tx"), 0, 742, 1920, 104, "ar", "center", "white-space:nowrap"),
            T("ev", W("every single day", "", "ew"), 0, 852, 1920, 80, "bh w", "center", "white-space:nowrap"),
            ]
    js = [ambient(dur, (1, 1.04)), 'tl.set(["#g1","#g2","#g3"],{opacity:0},0);',
          words_on("#lab", [0.05], 0, .6), 'grow("#lr",.05,.8);',
          f'tl.fromTo("#far",{{x:-30,scale:1.03}},{{x:24,scale:1,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#near",{{x:10}},{{x:-14,duration:{dur:.2f},ease:"none"}},0);',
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
          # consistency: bars fill one by one and grow
          f'dim("#ns",{t_takes:.3f},.5,.5);dim("#rl",{t_takes:.3f},.35,.5);dim("#bks",{t_takes:.3f},.5,.5);dim("#pls",{t_takes:.3f},.5,.5);dim("#cb,#cp",{t_takes:.3f},.4,.5);',
          f'tl.to("#top",{{scale:.72,y:0,transformOrigin:"960px 150px",duration:.8,ease:"expo.inOut"}},{t_takes - .25:.3f});',
          f'grow("#bl",{t_takes - .1:.3f},.7);',
          f'tl.to(".db",{{opacity:.25,duration:.3,stagger:.008}},{t_takes - .1:.3f});',
          ]
    span = te[2] + .5 - (t_con - .05)
    for i in range(N):
        h = 14 + 76 * (i / (N - 1)) ** 1.3
        t = t_con - .05 + span * i / (N - 1)
        js.append(f'tl.to("#db{i}",{{opacity:1,background:"{Y}",scaleY:{h / 90:.3f},boxShadow:"0 0 14px rgba(255,227,0,.6)",duration:.35,ease:"back.out(2)"}},{t:.3f});')
    js += [f'letters("#cn span",{t_con - .1:.3f},.03,.6);',
           f'tl.fromTo("#g3",{{opacity:0,scale:.7}},{{opacity:.8,scale:1,duration:1.0}},{t_con:.3f});',
           words_on("#ev .ew", te, .06, .55)]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("bike"); print(stills("bike", 12))
