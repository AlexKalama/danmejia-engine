"""PORTRAIT (9:16) port of g_body for the Temple Shorts. Same words, same cue ("body"), same beats.
Three stacked rows, each a live thin-line instrument in a 200 px icon column (left) with its words in two big lines (right):
a heart beating fast (pulse rings) / HEART / RACES UP, a short jagged breath wave scrolling in a little window / YOUR BREATHING /
SHORT AND / SHALLOW, three tilted orbit rings spinning (3D) / MIND IS / RACING.  Under the rows: sit with it. / focus on your
breath,  then on "slow" the breath wave stretches across the whole row into one long slow yellow sine, the heart beats slowly,
the rings settle and align, and slow / YOUR BREATH / DOWN lands under the rows.
Layout in the safe box x 64-888 / y 288-1600 (GFX_SAFE_CENTER scales it).
Run: cd gfx && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 <venv python> g_body_p.py"""
import sys, math; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *
from g_body import jag_path, sine_path, ring

IX = 89           # icon box left (200 px box, drawn at 1.25x about its centre -> x 64-314)
IW = 200          # icon column width
TXX = 340         # text column left
TXW = 888 - TXX
ROWS = [540, 850, 1160]
IS = 1.25         # icon scale
TS = 70           # row text size
TX, TW = 64, 824  # centred column


def build(name="body_p", key="body"):
    c = Cue(key); dur = c.dur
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
    SX0, SX1 = 64, 888
    PER = 300
    sine = sine_path(SX0 - 60, SX1 + PER + 120, by, 46, PER)
    far_rings = "".join(f'<circle cx="{IX + IW / 2}" cy="{by}" r="{r}" fill="none" stroke="#FFFFFF" stroke-width="1.5" opacity=".07"/>' for r in range(160, 1000, 110))
    fade_mask = "mask-image:radial-gradient(ellipse 52% 40% at 40% 42%,#000 40%,transparent 100%);-webkit-mask-image:radial-gradient(ellipse 52% 40% at 40% 42%,#000 40%,transparent 100%);"
    two = lambda idn, a, b, pre: T(idn, W(a, "", pre) + "<br>" + W(b, "", pre), TXX, 0, TXW, TS, "ar w", "left",
                                   "white-space:nowrap;line-height:.98")
    rowtext = lambda idn, y, a, b, pre: two(idn, a, b, pre).replace("top:0px", f"top:{y - TS:.0f}px")
    body = [f'<style>#cam{{transform-origin:540px 842px}}</style>',
            amb_html(420, 820, 1400), gl("gh", IX + IW / 2, hy, 340), gl("gs", 476, by, 1000),
            label("ANXIETY", 96, 300, "lab", 28, Y),
            '<div class="rule" id="lr" style="left:96px;top:344px;width:170px;transform-origin:left"></div>',
            f'<div class="fs" id="far" style="filter:blur(3px);{fade_mask}"><svg class="a" viewBox="0 0 1080 1920" style="left:0;top:0;width:1080px;height:1920px">{far_rings}</svg></div>',
            '<div class="fs" id="near">',
            # row separators
            *[f'<div class="rule" id="sp{k}" style="left:64px;top:{y}px;width:{888 - 64}px;height:1px;opacity:.22;background:#fff;transform-origin:left"></div>'
              for k, y in enumerate([672, 1005])],
            # heart
            f'<div class="fs" style="transform-origin:{IX + 100}px {hy}px;transform:scale({IS})">' +
            f'<svg class="a" id="hs" viewBox="0 0 200 200" style="left:{IX}px;top:{hy - 100}px;width:200px;height:200px">'
            + "".join(f'<circle id="pr{k}" cx="100" cy="100" r="46" fill="none" stroke="{Y}" stroke-width="2" opacity="0"/>' for k in range(4))
            + f'<g id="hrt" style="transform-origin:100px 100px"><g transform="translate(34 32) scale(5.5)">'
              f'<path class="ln d" pathLength="1" d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.2 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z" stroke="#FFFFFF" stroke-width=".5" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
              f'<path class="ln d" pathLength="1" d="M6.2 12.2h3l1.2-2.4 1.8 4.6 1.4-3.2h4.2" stroke="{Y}" stroke-width=".55" style="stroke-dasharray:1 1;stroke-dashoffset:1;filter:drop-shadow(0 0 1px #FFE300)"/></g></g></svg></div>',
            # breath window (scrolling jagged wave)
            f'<div class="fs" style="transform-origin:{IX + 100}px {by}px;transform:scale({IS})">' +
            f'<svg class="a" id="bw" viewBox="0 0 200 120" style="left:{IX}px;top:{by - 60}px;width:200px;height:120px;overflow:hidden">'
            f'<defs><linearGradient id="ef" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".2" stop-color="#fff"/>'
            f'<stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<mask id="em"><rect width="200" height="120" fill="url(#ef)"/></mask></defs>'
            f'<g mask="url(#em)"><g id="jg"><path class="ln" id="jgp" pathLength="1" d="{jag}" stroke="#FFFFFF" stroke-width="2.4" style="stroke-dasharray:1 1;stroke-dashoffset:1"/></g></g></svg></div>',
            # the long slow sine (appears on "slow"), masked to the safe column
            f'<svg class="a" id="sn" viewBox="0 0 1080 1920" style="left:0;top:0;width:1080px;height:1920px;">'
            f'<defs><linearGradient id="sf" gradientUnits="userSpaceOnUse" x1="{SX0}" x2="{SX1}" y1="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            f'<stop offset=".12" stop-color="#fff"/><stop offset=".88" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<mask id="smk" maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1920"><rect x="0" y="0" width="1080" height="1920" fill="url(#sf)"/></mask></defs>'
            f'<g mask="url(#smk)"><g id="sng"><path id="snglow" class="ln" pathLength="1" d="{sine}" stroke="{Y}" stroke-width="12" opacity=".35" style="filter:blur(7px);stroke-dasharray:1 1;stroke-dashoffset:1"/>'
            f'<path id="snp" class="ln" pathLength="1" d="{sine}" stroke="{Y}" stroke-width="4" style="stroke-dasharray:1 1;stroke-dashoffset:1"/></g></g></svg>',
            # orbit rings (3D)
            f'<div class="fs" style="transform-origin:{IX + 100}px {my}px;transform:scale({IS})">' +
            f'<div class="a" id="orb" style="left:{IX}px;top:{my - 100}px;width:200px;height:200px;perspective:520px;transform-style:preserve-3d">'
            + ring("r1", 86, "300 40 60 40", 64, 12) + ring("r2", 64, "180 30", 58, -24) + ring("r3", 42, "90 24 30 24", 70, 30)
            + f'<div class="a" id="core" style="left:92px;top:92px;width:16px;height:16px;border-radius:50%;background:{Y};box-shadow:0 0 18px 4px rgba(255,227,0,.6)"></div></div></div>',
            # row text (two lines each)
            rowtext("t1", hy, "HEART", "RACES UP", "a1"),
            rowtext("t2", by, "SHORT AND", "SHALLOW", "a2"),
            rowtext("t3", my, "MIND IS", "RACING", "a3"),
            label("YOUR BREATHING", TXX + 4, by - TS - 46, "lb2", 28, GR),
            '</div>',
            T("sit", W("sit with it.", "", "sw") + "<br>" + W("focus on your breath,", "", "sw"), TX, 1316, TW, 64, "bh g", "center",
              "white-space:nowrap;line-height:1.12"),
            T("fin", f'<span class="fw bh y" id="slw" style="display:inline-block;font-size:150px;line-height:1">slow</span><br>'
              + W("YOUR BREATH", "ar", "fw") + "<br>" + W("DOWN", "ar", "fw"),
              TX, 1268, TW, 84, "w", "center", "white-space:nowrap;line-height:1"),
            ]
    js = [ambient(dur, (1, 1.035)), 'tl.set(["#gh","#gs"],{opacity:0},0);',
          words_on("#lab", [t_anx], 0, .6), f'grow("#lr",{t_anx:.3f},.8);',
          f'tl.fromTo("#far",{{x:-20,y:14,scale:1.04}},{{x:20,y:-14,scale:1,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#near",{{x:6}},{{x:-10,duration:{dur:.2f},ease:"none"}},0);',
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
          f'tl.fromTo("#sng",{{x:0}},{{x:-{PER},duration:3.2,ease:"none",repeat:1}},{t_slow - .05:.3f});',
          f'tl.fromTo("#gs",{{opacity:0,scale:.6}},{{opacity:.9,scale:1,duration:1.2,ease:"power2.out"}},{t_slow:.3f});',
          # rings settle and align
          f'tl.to("#r1",{{rotationZ:"+=160",duration:2.2,ease:"power3.out"}},{t_slow:.3f});',
          f'tl.to("#r2",{{rotationZ:"-=120",duration:2.2,ease:"power3.out"}},{t_slow:.3f});',
          f'tl.to("#r3",{{rotationZ:"+=90",duration:2.2,ease:"power3.out"}},{t_slow:.3f});',
          f'tl.to("#r1t,#r2t,#r3t",{{rotationX:70,rotationY:0,duration:1.8,ease:"power3.inOut"}},{t_slow:.3f});',
          f'tl.to("#r1,#r2,#r3",{{rotationZ:"+=20",duration:{max(dur - t_slow - 2.2, .3):.2f},ease:"none"}},{t_slow + 2.2:.3f});',
          f'tl.to("#hs",{{opacity:.85,duration:.5}},{t_slow:.3f});',
          words_on("#fin .fw", tsl, .06, .55),
          f'tl.fromTo("#slw",{{textShadow:"0 0 0px rgba(255,227,0,0)"}},{{textShadow:"0 0 34px rgba(255,227,0,.6)",duration:.8}},{t_slow + .1:.3f});',
          ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("body_p"); print(stills("body_p"))
