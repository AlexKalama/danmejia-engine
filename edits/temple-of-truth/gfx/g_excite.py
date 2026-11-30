"""Ash: "do you understand the difference between anxiety and excitement because they're both the same feeling ... the only thing
that happens is the story we're telling around the feeling".
One glowing heartbeat line runs across the frame (a comet pulse travels it, blurred echo lines + monitor grid on a far layer);
ANXIETY (left) and EXCITEMENT (right) drop connectors onto the same line; on "same feeling" both turn yellow and the centre
spike flares, THE SAME FEELING lands; then two brackets close around the line on "story": THE STORY WE'RE TELLING / AROUND THE FEELING."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *

B = 560                      # baseline y
X0, X1 = 140, 1780
BEATS = [(330, 100), (960, 150), (1590, 100)]
NA, NE = 560, 1360           # node x for ANXIETY / EXCITEMENT


def ecg(dy=0):
    b = B + dy; d = f"M{X0} {b}"
    for cx, h in BEATS:
        d += (f" L{cx - 120} {b} Q{cx - 92} {b - 20} {cx - 64} {b} L{cx - 32} {b} L{cx - 24} {b + 14} L{cx - 12} {b - h}"
              f" L{cx + 4} {b + 0.4 * h} L{cx + 16} {b} L{cx + 44} {b} Q{cx + 74} {b - 30} {cx + 104} {b}")
    return d + f" L{X1} {b}"


def build(name="excite"):
    c = Cue(name); dur = c.dur
    t_und = c.at("understand"); t_diff = c.at("difference"); t_anx = c.at("anxiety"); t_exc = c.at("excitement")
    t_th, t_same, t_feel = times(c, "the same feeling")
    tt = times(c, "the only thing that happens is")  # second "the only thing" (the first is followed by "the")
    t_story = c.at("story")
    ts = [t_story - 0.18] + [t_story] + times(c, "we're telling")
    ta = times(c, "around the feeling")
    D = ecg()
    grid = "".join(f'<path d="M{x} 0 V1080" stroke="#FFFFFF" stroke-width="1" opacity=".05"/>' for x in range(0, 1921, 80)) + \
           "".join(f'<path d="M0 {y} H1920" stroke="#FFFFFF" stroke-width="1" opacity=".05"/>' for y in range(40, 1080, 80))
    grad = ('<defs><linearGradient id="fade" gradientUnits="userSpaceOnUse" x1="140" y1="0" x2="1780" y2="0">'
            '<stop offset="0" stop-color="#FFE300" stop-opacity="0"/><stop offset=".1" stop-color="#FFE300"/>'
            '<stop offset=".9" stop-color="#FFE300"/><stop offset="1" stop-color="#FFE300" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="fadew" gradientUnits="userSpaceOnUse" x1="140" y1="0" x2="1780" y2="0">'
            '<stop offset="0" stop-color="#FFFFFF" stop-opacity="0"/><stop offset=".12" stop-color="#FFFFFF"/>'
            '<stop offset=".88" stop-color="#FFFFFF"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient></defs>')
    br = lambda idn, x, s: (f'<path id="{idn}" class="ln" d="M{x + s * 46} 400 H{x} V720 H{x + s * 46}" stroke="{Y}" stroke-width="4" '
                            f'style="filter:drop-shadow(0 0 12px rgba(255,227,0,.7))" opacity="0"/>')
    body = [amb_html(960, 560, 1500), gl("gs", 960, 440, 520), gl("gb", 960, 560, 1300),
            label("THE DIFFERENCE", 130, 100, "lab", 24, Y),
            '<div class="rule" id="lr" style="left:130px;top:138px;width:250px;transform-origin:left"></div>',
            # far: monitor grid + blurred echo lines
            f'<div class="fs" id="far" style="filter:blur(2.5px)"><svg class="a" viewBox="0 0 1920 1080" style="left:0;top:0;width:1920px;height:1080px">{grid}'
            f'<path class="ln" d="{ecg(-70)}" stroke="#FFFFFF" stroke-width="2" opacity=".10"/><path class="ln" d="{ecg(80)}" stroke="#FFE300" stroke-width="2" opacity=".10"/></svg></div>',
            # near: the line
            f'<div class="fs" id="near"><svg class="a" viewBox="0 0 1920 1080" style="left:0;top:0;width:1920px;height:1080px">{grad}'
            f'<path id="lglow" class="ln" pathLength="1" d="{D}" stroke="url(#fade)" stroke-width="14" opacity=".35" style="filter:blur(8px);stroke-dasharray:1 1;stroke-dashoffset:1"/>'
            f'<path id="lcore" class="ln" pathLength="1" d="{D}" stroke="url(#fade)" stroke-width="4" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
            f'<path id="trail" class="ln" pathLength="1" d="{D}" stroke="url(#fadew)" stroke-width="5" opacity="0" style="stroke-dasharray:.07 1.2;stroke-dashoffset:.07;filter:drop-shadow(0 0 10px #fff)"/>'
            f'<path id="cA" class="ln" pathLength="1" d="M{NA} 392 V{B - 10}" stroke="#FFFFFF" stroke-width="2" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
            f'<path id="cE" class="ln" pathLength="1" d="M{NE} 392 V{B - 10}" stroke="#FFFFFF" stroke-width="2" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
            f'<circle id="nA" cx="{NA}" cy="{B}" r="9" fill="#0B0B0B" stroke="#FFFFFF" stroke-width="3" opacity="0"/>'
            f'<circle id="nE" cx="{NE}" cy="{B}" r="9" fill="#0B0B0B" stroke="#FFFFFF" stroke-width="3" opacity="0"/>'
            + br("bl", 196, 1) + br("brr", 1724, -1) + '</svg></div>',
            T("la", spans("ANXIETY"), 150, 300, 800, 80, "ar w", "left", "white-space:nowrap"),
            T("le", spans("EXCITEMENT"), 970, 300, 800, 80, "ar w", "right", "white-space:nowrap"),
            T("sf", '<span class="sw bh y" style="display:inline-block;font-size:100px">the</span> <span class="sw bh y" style="display:inline-block;font-size:100px">same</span> '
              + W("FEELING", "ar", "sw"), 0, 740, 1920, 92, "w", "center", "white-space:nowrap;line-height:1"),
            T("on", W("THE ONLY THING THAT HAPPENS IS", "", "ow"), 0, 752, 1920, 40, "yu g", "center", "white-space:nowrap"),
            T("st", '<span class="tw bh y" style="display:inline-block;font-size:100px">the</span> <span class="tw bh y" style="display:inline-block;font-size:100px">story</span> '
              + W("WE'RE TELLING", "ar", "tw"), 0, 808, 1920, 84, "w", "center", "white-space:nowrap;line-height:1"),
            T("ar", W("AROUND THE FEELING", "", "rw"), 0, 930, 1920, 24, "mm y", "center", "white-space:nowrap"),
            ]
    js = [ambient(dur, (1, 1.04)), 'tl.set(["#gs","#gb"],{opacity:0},0);',
          words_on("#lab", [t_diff - .1], 0, .6), f'grow("#lr",{t_diff - .1:.3f},.8);',
          # the line draws in, then a comet pulse sweeps it (repeating)
          f'tl.to("#lcore,#lglow",{{strokeDashoffset:0,duration:1.4,ease:"power2.inOut"}},0);',
          f'tl.set("#trail",{{opacity:1}},1.4);',
          f'tl.fromTo("#trail",{{strokeDashoffset:.07}},{{strokeDashoffset:-1.13,duration:2.2,ease:"none",repeat:3}},1.4);',
          f'tl.fromTo("#far",{{x:-30,scale:1.03}},{{x:30,scale:1,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#near",{{x:10}},{{x:-16,duration:{dur:.2f},ease:"none"}},0);',
          f'tl.fromTo("#gb",{{opacity:0}},{{opacity:.55,duration:1.2}},.3);',
          # labels + connectors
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
          f'out("#sf",{tt[0] - .3:.3f},.4);',
          f'dim("#la",{tt[0]:.3f},.4,.6);dim("#le",{tt[0]:.3f},.4,.6);',
          words_on("#on .ow", tt, .05, .5, 18, 10),
          # story: brackets close around the line
          f'tl.fromTo("#bl",{{x:-180,opacity:0,filter:"blur(10px)"}},{{x:0,opacity:1,filter:"blur(0px)",duration:.7,ease:"expo.out"}},{t_story - .15:.3f});',
          f'tl.fromTo("#brr",{{x:180,opacity:0,filter:"blur(10px)"}},{{x:0,opacity:1,filter:"blur(0px)",duration:.7,ease:"expo.out"}},{t_story - .15:.3f});',
          f'tl.to("#gb",{{opacity:1,scale:1.08,duration:1.0,ease:"power2.out"}},{t_story:.3f});',
          f'dim("#on",{t_story:.3f},.5,.5);',
          words_on("#st .tw", ts, .06, .55),
          words_on("#ar", [ta[0]], .06, .6),
          f'tl.fromTo("#ar",{{letterSpacing:"0.6em"}},{{letterSpacing:"0.24em",duration:1.0,ease:"expo.out"}},{ta[0] - .06:.3f});',
          ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("excite"); print(stills("excite", 12))
