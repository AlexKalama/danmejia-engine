"""The adaptation loop: WANT -> GET -> EXCITEMENT -> ADAPT -> WANT MORE, twice (second pass faster). cues = 10 word times (s from start)."""
import sys, math, json; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from kit import *
def build(cues=None, dur=None, name="loop"):
    if cues is None:
        c = Cue(name); dur = c.dur; ks = ["Want", "Get", "Excitement", "Adapt", "Want more"]; cues = [c.at(k) for k in ks] + [c.at(k) for k in ks]
    W = ["WANT", "GET", "EXCITEMENT", "ADAPT", "WANT MORE"]; cx, cy, R = 960, 560, 350
    ang = [-90, -18, 54, 126, 198]
    body = [f'<div class="glow" id="gl" style="left:{cx-520}px;top:{cy-520}px;width:1040px;height:1040px;opacity:0"></div>',
            label("THE ADAPTATION LOOP", 96, 88, "lab", 24), f'<div class="rule" id="lr" style="left:96px;top:124px;width:240px;transform-origin:left"></div>',
            f'<svg class="a" style="left:0;top:0;width:1920px;height:1080px" viewBox="0 0 1920 1080">'
            f'<circle id="ring0" cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="rgba(255,255,255,.10)" stroke-width="2"/>'
            f'<circle id="ring" class="ln" pathLength="1" cx="{cx}" cy="{cy}" r="{R}" stroke="{Y}" stroke-width="3" style="stroke-dasharray:1 1;stroke-dashoffset:1" transform="rotate(-90 {cx} {cy})"/>'
            f'<g id="comet"><circle r="26" fill="rgba(255,227,0,.25)" style="filter:blur(6px)"/><circle r="9" fill="{Y}"/><circle r="4" fill="#fff"/></g></svg>']
    for i, (w, a) in enumerate(zip(W, ang)):
        x = cx + R * math.cos(math.radians(a)); y = cy + R * math.sin(math.radians(a))
        lx = x + (70 if math.cos(math.radians(a)) > .2 else -70 if math.cos(math.radians(a)) < -.2 else 0)
        ly = y + (-62 if a == -90 else 0)
        al = "left" if lx > x else "right" if lx < x else "center"
        tx = f"left:{lx:.0f}px" if al == "left" else f"right:{1920-lx:.0f}px" if al == "right" else f"left:{lx-300:.0f}px;width:600px"
        body.append(f'<div class="a" id="n{i}" style="left:{x-11:.0f}px;top:{y-11:.0f}px;width:22px;height:22px;border-radius:50%;background:{K};border:3px solid {Y};opacity:0"></div>')
        body.append(f'<div class="a yu w" id="t{i}" style="{tx};top:{ly-22:.0f}px;font-size:40px;text-align:{al};opacity:0">{w}</div>')
    body.append(f'<div class="a cx" id="big" style="top:{cy-80}px;height:160px"></div>')
    for i, w in enumerate(["WANT", "GET", "EXCITEMENT", "ADAPT", "MORE"]):
        fs = {"WANT":150,"GET":160,"MORE":150,"ADAPT":124,"EXCITEMENT":74}[w]
        body.append(f'<div class="a cx ar tx" id="b{i}" style="top:{cy-fs*.47:.0f}px;font-size:{fs}px;opacity:0">{w}</div>')
    body.append(f'<div class="a cx mm g" id="again" style="top:{cy+120}px;font-size:22px;opacity:0">AGAIN</div>')
    js = ['push("#cam",%.2f,1,1.06);' % dur, 'fadeIn("#gl",0,1.2);', 'blurIn("#lab",.1);grow("#lr",.2);',
          'tl.set("#comet",{opacity:0},0);']
    path = []   # comet along the ring, node to node
    def pos(a): return cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))
    js.append(f'tl.to("#ring",{{strokeDashoffset:0,duration:{max(cues[4]-cues[0],1):.2f},ease:"none"}},{cues[0]:.2f});')
    x0, y0 = pos(-90); js.append(f'tl.set("#comet",{{x:{x0:.1f},y:{y0:.1f},opacity:1}},{cues[0]-.05:.2f});')
    o = "{}"
    for k in range(10):
        i = k % 5; t = cues[k]; nxt = cues[k + 1] if k < 9 else dur - .6
        js.append(f'popIn("#n{i}",{t:.2f},.45);tl.to("#t{i}",{{opacity:1,color:"{Y}",duration:.25}},{t:.2f});tl.to("#t{i}",{{color:"#FFFFFF",duration:.4}},{min(nxt, t+.9):.2f});')
        js.append(f'tl.fromTo("#b{i}",{{opacity:0,scale:1.18,filter:"blur(16px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.4,ease:"expo.out"}},{t:.2f});')
        if k < 9: js.append(f'tl.to("#b{i}",{{opacity:0,scale:.92,filter:"blur(10px)",duration:.22,ease:"power2.in"}},{nxt-.2:.2f});')
        if k < 9:   # comet arc to next node
            a0 = ang[i]; a1 = ang[(i + 1) % 5] + (360 if (i + 1) % 5 == 0 else 0)
            js.append(f'(()=>{{const o={{a:{a0}}};tl.to(o,{{a:{a1},duration:{max(nxt-t-.05,.2):.2f},ease:"power2.inOut",onUpdate:()=>{{gsap.set("#comet",{{x:{cx}+{R}*Math.cos(o.a*Math.PI/180),y:{cy}+{R}*Math.sin(o.a*Math.PI/180)}})}}}},{t+.02:.2f})}})();')
    # second pass: ring glows brighter, AGAIN label
    js.append(f'blurIn("#again",{cues[5]-.5:.2f});out("#again",{cues[6]+.6:.2f});tl.to("#ring",{{strokeWidth:5,duration:.6}},{cues[5]:.2f});tl.to("#gl",{{scale:1.25,opacity:1,duration:2}},{cues[5]:.2f});')
    js.append(f'flash("#gl",{cues[9]:.2f});tl.to("#b4",{{scale:1.12,duration:{dur-cues[9]:.2f},ease:"power1.out"}},{cues[9]+.4:.2f});')
    js.append(f'out("#cam",{dur-.45:.2f},.45);')
    write(name, "".join(body), "\n".join(js), dur)
if __name__ == "__main__":
    c = [.6, 1.5, 2.4, 3.6, 4.6, 6.2, 7.0, 7.6, 8.2, 9.0]; build(c, 11.0, "loop_test"); render("loop_test"); print(stills("loop_test"))
