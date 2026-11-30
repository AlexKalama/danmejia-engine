"""VERTICAL (9:16) adaptation loop: same ring, comet, nodes and centre words as g_loop, re-laid out for Shorts.
WANT -> GET -> EXCITEMENT -> ADAPT -> WANT MORE, twice (second pass faster), every node on its spoken word via Cue("loop").
Ring centred on x 476 inside the safe box; node labels placed so none crosses the ring or leaves the safe box.
Run: GFX_PORTRAIT=1 python3 v_loop.py"""
import sys, math; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from kit import *

SAFE_C = (476, 719)


def build(name="v_loop", key="loop"):
    c = Cue(key); dur = c.dur; ks = ["Want", "Get", "Excitement", "Adapt", "Want more"]; cues = [c.at(k) for k in ks] + [c.at(k) for k in ks]
    W = ["WANT", "GET", "EXCITEMENT", "ADAPT", "WANT<br>MORE"]; cx, cy, R = 476, 780, 270
    ang = [-90, -18, 54, 126, 198]
    LS = 38                                   # node label size
    def pos(a): return cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))
    body = [f'<style>#cam{{transform-origin:{SAFE_C[0]}px {SAFE_C[1]}px}}</style>',
            f'<div class="glow" id="gl" style="left:{cx - 420}px;top:{cy - 420}px;width:840px;height:840px;opacity:0"></div>',
            label("THE ADAPTATION LOOP", 92, 300, "lab", 34), f'<div class="rule" id="lr" style="left:92px;top:350px;width:240px;transform-origin:left"></div>',
            f'<svg class="a" style="left:0;top:0;width:1080px;height:1920px" viewBox="0 0 1080 1920">'
            f'<circle id="ring0" cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="rgba(255,255,255,.10)" stroke-width="2"/>'
            f'<circle id="ring" class="ln" pathLength="1" cx="{cx}" cy="{cy}" r="{R}" stroke="{Y}" stroke-width="3" style="stroke-dasharray:1 1;stroke-dashoffset:1" transform="rotate(-90 {cx} {cy})"/>'
            f'<g id="comet"><circle r="26" fill="rgba(255,227,0,.25)" style="filter:blur(6px)"/><circle r="9" fill="{Y}"/><circle r="4" fill="#fff"/></g></svg>']
    for i, (w, a) in enumerate(zip(W, ang)):
        x, y = pos(a)
        if i == 0:   # top: centred above the node
            st = f"left:{x - 300:.0f}px;width:600px;text-align:center;top:{y - 62 - LS * .5:.0f}px"
        elif i == 1:  # upper right: right of the node
            st = f"left:{x + 40:.0f}px;text-align:left;top:{y - LS * .5:.0f}px"
        elif i == 2:  # lower right: below-right, clear of the ring
            st = f"left:{x - 35:.0f}px;text-align:left;top:{y + 30:.0f}px"
        elif i == 3:  # lower left: mirror of 2
            st = f"right:{1080 - (x + 35):.0f}px;text-align:right;top:{y + 30:.0f}px"
        else:         # upper left: two lines, up-left of the node
            st = f"right:{1080 - (x - 8):.0f}px;text-align:right;top:{y - 18 - LS * .92 * 2:.0f}px"
        body.append(f'<div class="a" id="n{i}" style="left:{x - 11:.0f}px;top:{y - 11:.0f}px;width:22px;height:22px;border-radius:50%;background:{K};border:3px solid {Y};opacity:0"></div>')
        body.append(f'<div class="a yu w" id="t{i}" style="{st};font-size:{LS}px;white-space:nowrap;opacity:0">{w}</div>')
    k = R / 350   # centre words scale with the ring (landscape R 350)
    for i, w in enumerate(["WANT", "GET", "EXCITEMENT", "ADAPT", "MORE"]):
        fs = round({"WANT": 150, "GET": 160, "MORE": 150, "ADAPT": 124, "EXCITEMENT": 74}[w] * k)
        body.append(f'<div class="a ar tx" id="b{i}" style="left:{cx - 412}px;width:824px;text-align:center;top:{cy - fs * .47:.0f}px;font-size:{fs}px;opacity:0">{w}</div>')
    body.append(f'<div class="a mm g" id="again" style="left:{cx - 412}px;width:824px;text-align:center;top:{cy + 96}px;font-size:34px;opacity:0">AGAIN</div>')
    js = ['push("#cam",%.2f,1,1.06);' % dur, 'fadeIn("#gl",0,1.2);', 'blurIn("#lab",.1);grow("#lr",.2);',
          'tl.set("#comet",{opacity:0},0);']
    js.append(f'tl.to("#ring",{{strokeDashoffset:0,duration:{max(cues[4] - cues[0], 1):.2f},ease:"none"}},{cues[0]:.2f});')
    x0, y0 = pos(-90); js.append(f'tl.set("#comet",{{x:{x0:.1f},y:{y0:.1f},opacity:1}},{cues[0] - .05:.2f});')
    for kk in range(10):
        i = kk % 5; t = cues[kk]; nxt = cues[kk + 1] if kk < 9 else dur - .6
        js.append(f'popIn("#n{i}",{t:.2f},.45);tl.to("#t{i}",{{opacity:1,color:"{Y}",duration:.25}},{t:.2f});tl.to("#t{i}",{{color:"#FFFFFF",duration:.4}},{min(nxt, t + .9):.2f});')
        js.append(f'tl.fromTo("#b{i}",{{opacity:0,scale:1.18,filter:"blur(16px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.4,ease:"expo.out"}},{t:.2f});')
        if kk < 9: js.append(f'tl.to("#b{i}",{{opacity:0,scale:.92,filter:"blur(10px)",duration:.22,ease:"power2.in"}},{nxt - .2:.2f});')
        if kk < 9:   # comet arc to next node
            a0 = ang[i]; a1 = ang[(i + 1) % 5] + (360 if (i + 1) % 5 == 0 else 0)
            js.append(f'(()=>{{const o={{a:{a0}}};tl.to(o,{{a:{a1},duration:{max(nxt - t - .05, .2):.2f},ease:"power2.inOut",onUpdate:()=>{{gsap.set("#comet",{{x:{cx}+{R}*Math.cos(o.a*Math.PI/180),y:{cy}+{R}*Math.sin(o.a*Math.PI/180)}})}}}},{t + .02:.2f})}})();')
    js.append(f'blurIn("#again",{cues[5] - .5:.2f});out("#again",{cues[6] + .6:.2f});tl.to("#ring",{{strokeWidth:5,duration:.6}},{cues[5]:.2f});tl.to("#gl",{{scale:1.25,opacity:1,duration:2}},{cues[5]:.2f});')
    js.append(f'flash("#gl",{cues[9]:.2f});tl.to("#b4",{{scale:1.12,duration:{dur - cues[9]:.2f},ease:"power1.out"}},{cues[9] + .4:.2f});')
    js.append(f'out("#cam",{dur - .45:.2f},.45);')
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("v_loop"); print(stills("v_loop"))
