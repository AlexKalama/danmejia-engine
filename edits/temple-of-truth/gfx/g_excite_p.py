"""PORTRAIT (9:16) port of g_excite for the Temple Shorts. Same words, same cue ("excite"), same beats.
The two sides are stacked vertically around ONE glowing heartbeat line: ANXIETY sits above it and drops a connector down onto
it, EXCITEMENT sits below it and raises a connector up onto the same line (comet pulse, blurred echo lines + monitor grid on a
far layer). On "same feeling" both turn yellow, the centre spike flares, the same / FEELING lands under the stack; then two tall
brackets close around the whole stack on "story": THE ONLY THING THAT HAPPENS IS / the story / WE'RE TELLING / AROUND THE FEELING.
Layout in the safe box x 64-888 / y 288-1600 (GFX_SAFE_CENTER scales it).
Run: cd gfx && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 <venv python> g_excite_p.py"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

B = 800                      # baseline y
X0, X1 = 64, 888
K = .8                       # horizontal scale of one beat vs the long-form
BEATS = [(190, 120), (476, 190), (762, 120)]
NA, NE = 330, 622            # node x for ANXIETY (above) / EXCITEMENT (below)
TX, TW = 64, 824             # centred text column
BT, BB = 438, 1158           # bracket top / bottom


def ecg(dy=0):
    b = B + dy; d = f"M{X0} {b}"
    for cx, h in BEATS:
        o = lambda v: f"{cx + v * K:.0f}"
        d += (f" L{o(-120)} {b} Q{o(-92)} {b - 20} {o(-64)} {b} L{o(-32)} {b} L{o(-24)} {b + 14} L{o(-12)} {b - h}"
              f" L{o(4)} {b + 0.4 * h:.0f} L{o(16)} {b} L{o(44)} {b} Q{o(74)} {b - 30} {o(104)} {b}")
    return d + f" L{X1} {b}"


def build(name="excite_p", key="excite"):
    c = Cue(key); dur = c.dur
    t_und = c.at("understand"); t_diff = c.at("difference"); t_anx = c.at("anxiety"); t_exc = c.at("excitement")
    t_th, t_same, t_feel = times(c, "the same feeling")
    tt = times(c, "the only thing that happens is")  # second "the only thing" (the first is followed by "the")
    t_story = c.at("story")
    ts = [t_story - 0.18] + [t_story] + times(c, "we're telling")
    ta = times(c, "around the feeling")
    D = ecg()
    grid = "".join(f'<path d="M{x} 160 V1760" stroke="#FFFFFF" stroke-width="1" opacity=".05"/>' for x in range(36, 940, 80)) + \
           "".join(f'<path d="M-40 {y} H1000" stroke="#FFFFFF" stroke-width="1" opacity=".05"/>' for y in range(200, 1720, 80))
    grad = (f'<defs><linearGradient id="fade" gradientUnits="userSpaceOnUse" x1="{X0}" y1="0" x2="{X1}" y2="0">'
            '<stop offset="0" stop-color="#FFE300" stop-opacity="0"/><stop offset=".08" stop-color="#FFE300"/>'
            '<stop offset=".92" stop-color="#FFE300"/><stop offset="1" stop-color="#FFE300" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="fadew" gradientUnits="userSpaceOnUse" x1="{X0}" y1="0" x2="{X1}" y2="0">'
            '<stop offset="0" stop-color="#FFFFFF" stop-opacity="0"/><stop offset=".1" stop-color="#FFFFFF"/>'
            '<stop offset=".9" stop-color="#FFFFFF"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient></defs>')
    br = lambda idn, x, s: (f'<path id="{idn}" class="ln" d="M{x + s * 46} {BT} H{x} V{BB} H{x + s * 46}" stroke="{Y}" stroke-width="4" '
                            f'style="filter:drop-shadow(0 0 12px rgba(255,227,0,.7))" opacity="0"/>')
    fade_mask = "mask-image:radial-gradient(ellipse 55% 42% at 44% 44%,#000 35%,transparent 100%);-webkit-mask-image:radial-gradient(ellipse 55% 42% at 44% 44%,#000 35%,transparent 100%);"
    bspan = lambda cls, w, sz: f'<span class="{cls} bh y" style="display:inline-block;font-size:{sz}px">{w}</span>'
    body = [f'<style>#cam{{transform-origin:540px 842px}}</style>',
            amb_html(476, 820, 1400), gl("gs", 476, B - 110, 480), gl("gb", 476, B, 1100),
            label("THE DIFFERENCE", 96, 300, "lab", 28, Y),
            '<div class="rule" id="lr" style="left:96px;top:344px;width:270px;transform-origin:left"></div>',
            # far: monitor grid + blurred echo lines (edges faded so the scaled layer never shows a border)
            f'<div class="fs" id="far" style="filter:blur(2.5px);{fade_mask}"><svg class="a" viewBox="0 0 1080 1920" style="left:0;top:0;width:1080px;height:1920px">{grid}'
            f'<path class="ln" d="{ecg(-90)}" stroke="#FFFFFF" stroke-width="2" opacity=".10"/><path class="ln" d="{ecg(100)}" stroke="#FFE300" stroke-width="2" opacity=".10"/></svg></div>',
            # near: the line, connectors from above (ANXIETY) and from below (EXCITEMENT), brackets
            f'<div class="fs" id="near"><svg class="a" viewBox="0 0 1080 1920" style="left:0;top:0;width:1080px;height:1920px">{grad}'
            f'<path id="lglow" class="ln" pathLength="1" d="{D}" stroke="url(#fade)" stroke-width="14" opacity=".35" style="filter:blur(8px);stroke-dasharray:1 1;stroke-dashoffset:1"/>'
            f'<path id="lcore" class="ln" pathLength="1" d="{D}" stroke="url(#fade)" stroke-width="4" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
            f'<path id="trail" class="ln" pathLength="1" d="{D}" stroke="url(#fadew)" stroke-width="5" opacity="0" style="stroke-dasharray:.07 1.2;stroke-dashoffset:.07;filter:drop-shadow(0 0 10px #fff)"/>'
            f'<path id="cA" class="ln" pathLength="1" d="M{NA} 572 V{B - 10}" stroke="#FFFFFF" stroke-width="2" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
            f'<path id="cE" class="ln" pathLength="1" d="M{NE} 1018 V{B + 10}" stroke="#FFFFFF" stroke-width="2" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
            f'<circle id="nA" cx="{NA}" cy="{B}" r="10" fill="#0B0B0B" stroke="#FFFFFF" stroke-width="3" opacity="0"/>'
            f'<circle id="nE" cx="{NE}" cy="{B}" r="10" fill="#0B0B0B" stroke="#FFFFFF" stroke-width="3" opacity="0"/>'
            + br("bl", 72, 1) + br("brr", 880, -1) + '</svg></div>',
            T("la", spans("ANXIETY"), TX, 472, TW, 92, "ar w", "center", "white-space:nowrap"),
            T("le", spans("EXCITEMENT"), TX, 1040, TW, 92, "ar w", "center", "white-space:nowrap"),
            # the same / FEELING
            '<div class="fs" id="sf">'
            + T("sf1", bspan("sw", "the", 124) + " " + bspan("sw", "same", 124), TX, 1206, TW, 124, "w", "center", "white-space:nowrap;line-height:1")
            + T("sf2", W("FEELING", "ar", "sw"), TX, 1340, TW, 120, "w", "center", "white-space:nowrap;line-height:1")
            + '</div>',
            T("on", W("THE ONLY THING THAT HAPPENS IS", "", "ow"), TX, 1204, TW, 46, "yu g", "center", "white-space:nowrap"),
            '<div class="fs" id="st">'
            + T("st1", bspan("tw", "the", 124) + " " + bspan("tw", "story", 124), TX, 1270, TW, 124, "w", "center", "white-space:nowrap;line-height:1")
            + T("st2", W("WE'RE TELLING", "ar", "tw"), TX, 1402, TW, 80, "w", "center", "white-space:nowrap;line-height:1")
            + '</div>',
            T("ar", W("AROUND THE FEELING", "", "rw"), TX, 1508, TW, 30, "mm y", "center", "white-space:nowrap"),
            ]
    js = [ambient(dur, (1, 1.035)), 'tl.set(["#gs","#gb"],{opacity:0},0);',
          words_on("#lab", [t_diff - .1], 0, .6), f'grow("#lr",{t_diff - .1:.3f},.8);',
          # the line draws in, then a comet pulse sweeps it (repeating)
          f'tl.to("#lcore,#lglow",{{strokeDashoffset:0,duration:1.4,ease:"power2.inOut"}},0);',
          f'tl.set("#trail",{{opacity:1}},1.4);',
          f'tl.fromTo("#trail",{{strokeDashoffset:.07}},{{strokeDashoffset:-1.13,duration:2.2,ease:"none",repeat:3}},1.4);',
          f'tl.fromTo("#far",{{x:-20,y:16,scale:1.03}},{{x:20,y:-16,scale:1,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#near",{{x:8}},{{x:-12,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#gb",{{opacity:0}},{{opacity:.55,duration:1.2}},.3);',
          # labels + connectors (ANXIETY drops down onto the line, EXCITEMENT rises up onto it)
          f'letters("#la span",{t_anx - .12:.3f},.035,.6);',
          f'tl.to("#cA",{{strokeDashoffset:0,duration:.45,ease:"power2.out"}},{t_anx + .2:.3f});popIn("#nA",{t_anx + .5:.3f});',
          f'letters("#le span",{t_exc - .15:.3f},.03,.6);',
          f'tl.to("#cE",{{strokeDashoffset:0,duration:.45,ease:"power2.out"}},{t_exc + .25:.3f});popIn("#nE",{t_exc + .55:.3f});',
          # same feeling: both go yellow, centre spike flares
          f'tl.to("#la,#le",{{color:"{Y}",textShadow:"0 0 26px rgba(255,227,0,.45)",duration:.4}},{t_same:.3f});',
          f'tl.to("#cA,#cE",{{stroke:"{Y}",duration:.3}},{t_same:.3f});tl.to("#nA,#nE",{{stroke:"{Y}",duration:.3}},{t_same:.3f});',
          f'press("#nA",{t_same:.3f});press("#nE",{t_same:.3f});',
          f'tl.fromTo("#gs",{{opacity:0,scale:.5}},{{opacity:1,scale:1.1,duration:.5,ease:"power2.out"}},{t_feel:.3f});tl.to("#gs",{{opacity:.35,duration:1.2}},{t_feel + .6:.3f});',
          f'tl.to("#lglow",{{opacity:.7,duration:.3}},{t_feel:.3f});tl.to("#lglow",{{opacity:.4,duration:1}},{t_feel + .4:.3f});',
          words_on("#sf .sw", [t_th, t_same, t_feel], .06, .55),
          # the only thing that happens...
          f'out("#sf",{tt[0] - .5:.3f},.4);',
          f'dim("#la",{tt[0]:.3f},.4,.6);dim("#le",{tt[0]:.3f},.4,.6);',
          words_on("#on .ow", tt, .05, .5, 18, 10),
          # story: brackets close around the stack
          f'tl.fromTo("#bl",{{x:-90,opacity:0,filter:"blur(10px)"}},{{x:0,opacity:1,filter:"blur(0px)",duration:.7,ease:"expo.out"}},{t_story - .15:.3f});',
          f'tl.fromTo("#brr",{{x:90,opacity:0,filter:"blur(10px)"}},{{x:0,opacity:1,filter:"blur(0px)",duration:.7,ease:"expo.out"}},{t_story - .15:.3f});',
          f'tl.to("#gb",{{opacity:1,scale:1.08,duration:1.0,ease:"power2.out"}},{t_story:.3f});',
          f'dim("#on",{t_story:.3f},.5,.5);',
          words_on("#st .tw", ts, .06, .55),
          words_on("#ar", [ta[0]], .06, .6),
          f'tl.fromTo("#ar",{{letterSpacing:"0.5em"}},{{letterSpacing:"0.24em",duration:1.0,ease:"expo.out"}},{ta[0] - .06:.3f});',
          ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("excite_p"); print(stills("excite_p"))
