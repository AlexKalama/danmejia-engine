"""Ash: "anxiety is your heart races up, your breathing is short and shallow, and your mind is racing ... sit with it. Focus on your
breath, slow your breath down".  Three rows, each a live thin-line instrument: a heart beating fast (pulse rings), a short jagged
breath wave scrolling in a little window, three tilted orbit rings spinning (3D).  On "slow" the breath wave stretches across the
row into one long slow yellow sine, the heart beats slowly, the rings settle and align; final line SLOW YOUR BREATH DOWN."""
import sys, math; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

IX = 360          # icon column left
IW = 200          # icon column width
TXX = 620         # text column
ROWS = [320, 525, 730]


def jag_path(n=14, P=34, a=26, x0=0, cy=60):
    d = f"M{x0} {cy}"
    for k in range(n):
        x = x0 + k * P
        d += f" L{x + P * .25:.0f} {cy - a * (1 if k % 3 else .6)} L{x + P * .5:.0f} {cy + 6} L{x + P * .75:.0f} {cy - a * .45} L{x + P:.0f} {cy}"
    return d


def sine_path(x0, x1, cy, amp, per, steps=240):
    pts = []
    for i in range(steps + 1):
        x = x0 + (x1 - x0) * i / steps
        pts.append(f"{x:.1f} {cy - amp * math.sin(2 * math.pi * (x - x0) / per):.1f}")
    return "M" + " L".join(pts)


def ring(idn, r, dash, rx, ry):
    return (f'<div class="a" id="{idn}t" style="left:{100 - r}px;top:{100 - r}px;width:{2 * r}px;height:{2 * r}px;transform-style:preserve-3d;transform:rotateX({rx}deg) rotateY({ry}deg)">'
            f'<svg id="{idn}" viewBox="0 0 {2 * r} {2 * r}" style="width:{2 * r}px;height:{2 * r}px"><circle cx="{r}" cy="{r}" r="{r - 3}" fill="none" stroke="#FFFFFF" stroke-width="2" opacity=".85" stroke-dasharray="{dash}"/>'
            f'<circle cx="{r}" cy="3" r="5" fill="{Y}"/></svg></div>')


def build(name="body"):
    c = Cue(name); dur = c.dur
    t_anx = c.at("anxiety")
    th = times(c, "heart races up")
    tb = c.at("breathing"); ts = times(c, "short and shallow")
    tm = times(c, "mind is racing")
    tsit = times(c, "sit with it")
    tf = times(c, "focus on your breath")
    tsl = times(c, "slow your breath down")
    t_slow = tsl[0]
    hy, by, my = ROWS
    # heart beats: fast until "slow", then slow
    beats = []; t = th[0] - .1
    while t < t_slow: beats.append(t); t += .43
    t = t_slow + .5
    while t < dur - .4: beats.append(t); t += 1.25
    hb_js = []
    for i, bt in enumerate(beats):
        slow = bt > t_slow
        hb_js.append(f'tl.to("#hrt",{{scale:{1.10 if slow else 1.16},duration:{.18 if slow else .08},ease:"power2.out"}},{bt:.3f});'
                     f'tl.to("#hrt",{{scale:1,duration:{.6 if slow else .26},ease:"power2.inOut"}},{bt + (.18 if slow else .08):.3f});'
                     f'tl.fromTo("#pr{i % 4}",{{attr:{{r:46}},opacity:.7}},{{attr:{{r:{100 if slow else 84}}},opacity:0,duration:{1.2 if slow else .5},ease:"power2.out"}},{bt:.3f});')
    jag = jag_path()
    SX0, SX1 = IX, 1560
    sine = sine_path(SX0 - 60, SX1 + 460, by, 46, 400)
    far_rings = "".join(f'<circle cx="{IX + IW / 2}" cy="{by}" r="{r}" fill="none" stroke="#FFFFFF" stroke-width="1.5" opacity=".07"/>' for r in range(160, 1300, 110))
    body = [amb_html(700, 520, 1500), gl("gh", IX + IW / 2, hy, 340), gl("gs", 960, by, 1100),
            label("ANXIETY", 130, 100, "lab", 24, Y),
            '<div class="rule" id="lr" style="left:130px;top:138px;width:170px;transform-origin:left"></div>',
            f'<div class="fs" id="far" style="filter:blur(3px)"><svg class="a" viewBox="0 0 1920 1080" style="left:0;top:0;width:1920px;height:1080px">{far_rings}</svg></div>',
            '<div class="fs" id="near">',
            # row separators
            *[f'<div class="rule" id="sp{k}" style="left:{IX}px;top:{y}px;width:{1560 - IX}px;height:1px;opacity:.22;background:#fff;transform-origin:left"></div>'
              for k, y in enumerate([(hy + by) / 2, (by + my) / 2])],
            # heart
            f'<svg class="a" id="hs" viewBox="0 0 200 200" style="left:{IX}px;top:{hy - 100}px;width:200px;height:200px">'
            + "".join(f'<circle id="pr{k}" cx="100" cy="100" r="46" fill="none" stroke="{Y}" stroke-width="2" opacity="0"/>' for k in range(4))
            + f'<g id="hrt" style="transform-origin:100px 100px"><g transform="translate(34 32) scale(5.5)">'
              f'<path class="ln d" pathLength="1" d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.2 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z" stroke="#FFFFFF" stroke-width=".5" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
              f'<path class="ln d" pathLength="1" d="M6.2 12.2h3l1.2-2.4 1.8 4.6 1.4-3.2h4.2" stroke="{Y}" stroke-width=".55" style="stroke-dasharray:1 1;stroke-dashoffset:1;filter:drop-shadow(0 0 1px #FFE300)"/></g></g></svg>',
            # breath window (scrolling jagged wave)
            f'<svg class="a" id="bw" viewBox="0 0 200 120" style="left:{IX}px;top:{by - 60}px;width:200px;height:120px;overflow:hidden">'
            f'<defs><linearGradient id="ef" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".2" stop-color="#fff"/>'
            f'<stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<mask id="em"><rect width="200" height="120" fill="url(#ef)"/></mask></defs>'
            f'<g mask="url(#em)"><g id="jg"><path class="ln" id="jgp" pathLength="1" d="{jag}" stroke="#FFFFFF" stroke-width="2.4" style="stroke-dasharray:1 1;stroke-dashoffset:1"/></g></g></svg>',
            # the long slow sine (appears on "slow")
            f'<svg class="a" id="sn" viewBox="0 0 1920 1080" style="left:0;top:0;width:1920px;height:1080px;">'
            f'<defs><linearGradient id="sf" gradientUnits="userSpaceOnUse" x1="{SX0 - 60}" x2="{SX1 + 60}" y1="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            f'<stop offset=".12" stop-color="#fff"/><stop offset=".88" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<mask id="smk" maskUnits="userSpaceOnUse" x="0" y="0" width="1920" height="1080"><rect x="0" y="0" width="1920" height="1080" fill="url(#sf)"/></mask></defs>'
            f'<g mask="url(#smk)"><g id="sng"><path id="snglow" class="ln" pathLength="1" d="{sine}" stroke="{Y}" stroke-width="12" opacity=".35" style="filter:blur(7px);stroke-dasharray:1 1;stroke-dashoffset:1"/>'
            f'<path id="snp" class="ln" pathLength="1" d="{sine}" stroke="{Y}" stroke-width="4" style="stroke-dasharray:1 1;stroke-dashoffset:1"/></g></g></svg>',
            # orbit rings (3D)
            f'<div class="a" id="orb" style="left:{IX}px;top:{my - 100}px;width:200px;height:200px;perspective:520px;transform-style:preserve-3d">'
            + ring("r1", 86, "300 40 60 40", 64, 12) + ring("r2", 64, "180 30", 58, -24) + ring("r3", 42, "90 24 30 24", 70, 30)
            + f'<div class="a" id="core" style="left:92px;top:92px;width:16px;height:16px;border-radius:50%;background:{Y};box-shadow:0 0 18px 4px rgba(255,227,0,.6)"></div></div>',
            # row text
            T("t1", W("HEART RACES UP", "", "a1"), TXX, hy - 34, 1100, 66, "ar w", "left", "white-space:nowrap"),
            T("t2", W("SHORT AND SHALLOW", "", "a2"), TXX, by - 34, 1100, 66, "ar w", "left", "white-space:nowrap"),
            T("t3", W("MIND IS RACING", "", "a3"), TXX, my - 34, 1100, 66, "ar w", "left", "white-space:nowrap"),
            label("YOUR BREATHING", TXX + 4, by - 76, "lb2", 20, GR),
            '</div>',
            T("sit", W("sit with it. focus on your breath,", "", "sw"), 0, 866, 1920, 62, "bh g", "center", "white-space:nowrap"),
            T("fin", f'<span class="fw bh y" style="display:inline-block;font-size:118px">slow</span> ' + W("YOUR BREATH DOWN", "ar", "fw"),
              0, 856, 1920, 78, "w", "center", "white-space:nowrap;line-height:1"),
            ]
    js = [ambient(dur, (1, 1.04)), 'tl.set(["#gh","#gs"],{opacity:0},0);',
          words_on("#lab", [t_anx], 0, .6), f'grow("#lr",{t_anx:.3f},.8);',
          f'tl.fromTo("#far",{{x:-30,scale:1.04}},{{x:30,scale:1,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#near",{{x:8}},{{x:-12,duration:{dur:.2f},ease:"none"}},0);',
          f'grow("#sp0",{tb - .2:.3f},.8);grow("#sp1",{tm[0] - .2:.3f},.8);',
          # heart
          f'draw("#hs .d",{th[0] - .45:.3f},.6);tl.fromTo("#hs",{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.5,ease:"back.out(2)"}},{th[0] - .45:.3f});',
          f'tl.fromTo("#gh",{{opacity:0}},{{opacity:.8,duration:.5}},{th[1]:.3f});',
          words_on("#t1 .a1", th, .06, .5),
          *hb_js,
          # breath window: draw + scroll fast
          f'tl.fromTo("#bw",{{opacity:0,scale:.8}},{{opacity:1,scale:1,duration:.5,ease:"back.out(2)"}},{tb - .2:.3f});',
          f'tl.to("#jgp",{{strokeDashoffset:0,duration:.6,ease:"power2.out"}},{tb - .2:.3f});',
          f'tl.fromTo("#jg",{{x:0}},{{x:-136,duration:.55,ease:"none",repeat:{int((t_slow - tb) / .55) + 1}}},{tb - .2:.3f});',
          words_on("#lb2", [tb], .06, .5), words_on("#t2 .a2", ts, .06, .5),
          # orbit rings spin fast
          f'tl.fromTo("#orb",{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.6,ease:"back.out(1.8)"}},{tm[0] - .3:.3f});',
          f'tl.fromTo("#r1",{{rotationZ:0}},{{rotationZ:{(t_slow - tm[0]) * 420:.0f},duration:{t_slow - tm[0] + .3:.2f},ease:"none"}},{tm[0] - .3:.3f});',
          f'tl.fromTo("#r2",{{rotationZ:0}},{{rotationZ:{-(t_slow - tm[0]) * 560:.0f},duration:{t_slow - tm[0] + .3:.2f},ease:"none"}},{tm[0] - .3:.3f});',
          f'tl.fromTo("#r3",{{rotationZ:0}},{{rotationZ:{(t_slow - tm[0]) * 700:.0f},duration:{t_slow - tm[0] + .3:.2f},ease:"none"}},{tm[0] - .3:.3f});',
          f'tl.fromTo("#orb",{{x:0}},{{x:3,duration:.06,ease:"steps(1)",repeat:{int((t_slow - tm[0]) / .06)},yoyo:true}},{tm[0]:.3f});',
          words_on("#t3 .a3", tm, .06, .5),
          # sit with it / focus on your breath
          words_on("#sit .sw", tsit + tf, .05, .5, 18, 10),
          f'dim("#t1",{tsit[0]:.3f},.55,.6);dim("#t3",{tsit[0]:.3f},.55,.6);',
          # SLOW: breath wave stretches into a long slow yellow sine
          f'out("#sit",{t_slow - .25:.3f},.35);',
          f'tl.to("#bw",{{opacity:0,scaleX:2.2,filter:"blur(6px)",transformOrigin:"0% 50%",duration:.5,ease:"power2.in"}},{t_slow - .1:.3f});',
          f'out("#t2,#lb2",{t_slow - .15:.3f},.4);out("#sp0,#sp1",{t_slow:.3f},.5);',
          f'tl.to("#snp,#snglow",{{strokeDashoffset:0,duration:1.4,ease:"power2.inOut"}},{t_slow - .05:.3f});',
          f'tl.fromTo("#sng",{{x:0}},{{x:-400,duration:3.2,ease:"none",repeat:1}},{t_slow - .05:.3f});',
          f'tl.fromTo("#gs",{{opacity:0,scale:.6}},{{opacity:.9,scale:1,duration:1.2,ease:"power2.out"}},{t_slow:.3f});',
          # rings settle and align
          f'tl.to("#r1",{{rotationZ:"+=160",duration:2.2,ease:"power3.out"}},{t_slow:.3f});',
          f'tl.to("#r2",{{rotationZ:"-=120",duration:2.2,ease:"power3.out"}},{t_slow:.3f});',
          f'tl.to("#r3",{{rotationZ:"+=90",duration:2.2,ease:"power3.out"}},{t_slow:.3f});',
          f'tl.to("#r1t,#r2t,#r3t",{{rotationX:70,rotationY:0,duration:1.8,ease:"power3.inOut"}},{t_slow:.3f});',
          f'tl.to("#r1,#r2,#r3",{{rotationZ:"+=20",duration:{max(dur - t_slow - 2.2, .3):.2f},ease:"none"}},{t_slow + 2.2:.3f});',
          f'tl.to("#hs",{{opacity:.85,duration:.5}},{t_slow:.3f});',
          words_on("#fin .fw", tsl, .06, .55),
          f'tl.fromTo("#fin .fw:first-child",{{textShadow:"0 0 0px rgba(255,227,0,0)"}},{{textShadow:"0 0 34px rgba(255,227,0,.6)",duration:.8}},{t_slow + .1:.3f});',
          ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("body"); print(stills("body", 12))
