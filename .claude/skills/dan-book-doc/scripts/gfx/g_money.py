"""The money ladder: $5,000 / MONTH, LIFE / EXPENSES / EXPECTATIONS expand, five dims, the number climbs a ladder
(10k, 20k, 50k) while SATISFIED always sits one rung above and slides up; the rungs blur; giant MORE."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from kit import *


def build(name="money"):
    c = Cue(name); dur = c.dur
    t_five = c.at("five"); t_life = c.at("Life"); t_exp = c.at("Expenses"); t_xpt = c.at("Expectations")
    t_doesnt = c.at("doesn't"); t_any = c.at("anymore"); t_now = c.at("Now"); t_if = c.at("If"); t_ten = c.at("ten")
    t_20 = c.at("twenty"); t_50 = c.at("fifty"); t_num = c.at("number"); t_chg = c.at("changes")
    t_but = c.at("But"); sw = ["something", "inside", "keeps", "saying"]; ts = [c.at(w) for w in sw]; t_more = c.at("More")
    CX = 520                                   # counter column centre
    RX0, RX1 = 1160, 1440                       # ladder rails
    rungs = [880, 720, 560, 400, 240]           # 5k, 10k, 20k, 50k, (next)
    vals = ["$5K", "$10K", "$20K", "$50K"]
    bars = [("home", "LIFE", t_life, .58), ("dollar", "EXPENSES", t_exp, .74), ("eye", "EXPECTATIONS", t_xpt, .9)]
    BX, BW = 1080, 680
    body = [f'<div class="glow" id="gl" style="left:{CX-520}px;top:0;width:1040px;height:1000px;opacity:0"></div>',
            f'<div class="fs" id="cnt">'
            f'<div class="a me y" id="num" style="left:{CX-500}px;width:1000px;text-align:center;top:400px;font-size:176px;font-variant-numeric:tabular-nums;'
            f'text-shadow:0 0 40px rgba(255,227,0,.25)">$5,000</div>'
            f'<div class="a mm w" id="mo" style="left:{CX-300}px;width:600px;text-align:center;top:600px;font-size:30px">/ MONTH</div>'
            f'<div class="rule" id="cr" style="left:{CX-150}px;top:580px;width:300px"></div></div>',
            '<div class="fs" id="bars">']
    for i, (k, lab, t, f) in enumerate(bars):
        y = 300 + i * 200
        body.append(f'<div class="a" id="bl{i}" style="left:{BX}px;top:{y}px;display:flex;align-items:center;gap:16px;opacity:0">'
                    f'{ico(k, f"bi{i}", 0, 0, 44, WH, 1.5, "position:relative")}<div class="mm w" style="font-size:26px">{lab}</div></div>'
                    f'<div class="a" style="left:{BX}px;top:{y+74}px;width:{BW}px;height:2px;background:rgba(255,255,255,.14)" id="bt{i}"></div>'
                    f'<div class="a yb" id="bf{i}" style="left:{BX}px;top:{y+66}px;width:{BW}px;height:18px;border-radius:2px;transform-origin:left;transform:scaleX(0);'
                    f'box-shadow:0 0 22px rgba(255,227,0,.35)"></div>')
    body.append('</div>')
    # ladder
    lad = [f'<div class="fs" id="lad"><svg class="a" style="left:0;top:0;width:1920px;height:1080px" viewBox="0 0 1920 1080">'
           f'<defs><linearGradient id="rf" gradientUnits="userSpaceOnUse" x1="0" y1="960" x2="0" y2="90"><stop offset="0" stop-color="#fff" stop-opacity=".7"/><stop offset=".75" stop-color="#fff" stop-opacity=".5"/>'
           f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
           f'<path id="r0" class="ln" pathLength="1" d="M{RX0} 960 V90" stroke="url(#rf)" stroke-width="3" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>'
           f'<path id="r1" class="ln" pathLength="1" d="M{RX1} 960 V90" stroke="url(#rf)" stroke-width="3" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>']
    for j, y in enumerate(rungs):
        lad.append(f'<path id="g{j}" class="ln rg" pathLength="1" d="M{RX0} {y} H{RX1}" stroke="rgba(255,255,255,{.7 - .1*j:.2f})" stroke-width="3" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>')
    lad.append(f'<g id="cur" opacity="0"><rect x="{RX0}" y="-4" width="{RX1-RX0}" height="8" fill="{Y}" style="filter:drop-shadow(0 0 10px rgba(255,227,0,.8))"/></g></svg>')
    for j, v in enumerate(vals):
        lad.append(f'<div class="a me rl" id="v{j}" style="right:{1920-RX0+28}px;top:{rungs[j]-22}px;font-size:40px;color:{GR};opacity:0">{v}</div>')
    lad.append(f'<div class="a" id="flag" style="left:{RX1+26}px;top:0;display:flex;align-items:center;gap:12px;opacity:0">'
               f'{ico("flag", "fi", 0, 0, 46, Y, 1.6, "position:relative")}<div class="mm y" style="font-size:26px">SATISFIED</div></div></div>')
    body += lad
    body += [f'<div class="a cx yu w" id="sks" style="top:480px;font-size:72px;white-space:nowrap">' +
             " ".join(f'<span id="s{i}" style="display:inline-block;opacity:0">{w.upper()}{":" if w == "saying" else ""}</span>' for i, w in enumerate(sw)) + '</div>',
             f'<div class="fs yb" id="fl" style="opacity:0"></div>',
             f'<div class="glow" id="gl2" style="left:160px;top:-260px;width:1600px;height:1600px;opacity:0"></div>',
             f'<div class="a cx ar tx" id="more" style="top:{540-380*.47:.0f}px;font-size:380px;opacity:0">MORE.</div>']
    fy = lambda j: rungs[j] - 23
    js = [f'push("#cam",{dur:.2f},1,1.05);', 'fadeIn("#gl",0,1.2);',
          'const NV={v:5000};const NE=document.querySelector("#num");tl.eventCallback("onUpdate",()=>{NE.textContent="$"+Math.round(NV.v).toLocaleString("en-US")});',
          f'tl.fromTo("#num",{{opacity:0,scale:1.3,filter:"blur(18px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.6,ease:"expo.out"}},{t_five-.1:.2f});',
          f'grow("#cr",{t_five+.1:.2f},.6);blurIn("#mo",{t_five+.15:.2f});']
    for i, (k, lab, t, f) in enumerate(bars):
        js.append(f'blurIn("#bl{i}",{t-.1:.2f});{ico_in(f"bi{i}", t - .1, .7)}grow("#bt{i}",{t-.1:.2f},.5);'
                  f'tl.to("#bf{i}",{{scaleX:{f},duration:.8,ease:"expo.out"}},{t:.2f});'
                  f'tl.to("#bf{i}",{{scaleX:{min(f + .1, 1)},duration:{max(t_now-t-.8,.3):.2f},ease:"none"}},{t+.8:.2f});')
    js += [f'dim("#num",{t_doesnt:.2f},.3,.6);tl.to("#mo,#cr",{{opacity:.3,duration:.6}},{t_doesnt:.2f});',
           f'tl.to("#gl",{{opacity:.3,duration:.8}},{t_doesnt:.2f});',
           f'tl.to("#bars",{{opacity:0,filter:"blur(14px)",x:40,duration:.5,ease:"power2.in"}},{t_now-.1:.2f});',
           # ladder builds
           f'draw("#r0",{t_now+.2:.2f},1.0,"expo.out");draw("#r1",{t_now+.28:.2f},1.0,"expo.out");',
           f'tl.fromTo(".rg",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:.5,ease:"expo.out",stagger:.1}},{t_now+.35:.2f});',
           f'tl.set("#cur",{{attr:{{transform:"translate(0,{rungs[0]})"}}}},0);tl.to("#cur",{{opacity:1,duration:.3}},{t_now+.5:.2f});',
           f'blurIn("#v0",{t_now+.45:.2f});tl.to("#v0",{{color:"{Y}",duration:.3}},{t_now+.5:.2f});',
           f'tl.set("#flag",{{y:{fy(1)}}},0);tl.fromTo("#flag",{{opacity:0,x:-20}},{{opacity:1,x:0,duration:.5,ease:"expo.out"}},{t_now+.7:.2f});{ico_in("fi", t_now + .7, .7)}',
           f'tl.to("#num",{{opacity:1,filter:"blur(0px)",duration:.4}},{t_if:.2f});tl.to("#mo,#cr",{{opacity:1,duration:.4}},{t_if:.2f});tl.to("#gl",{{opacity:1,duration:.6}},{t_if:.2f});']
    for j, (t, a, b) in enumerate([(t_ten, 5000, 10000), (t_20, 10000, 20000), (t_50, 20000, 50000)], start=1):
        js.append(f'tl.fromTo(NV,{{v:{a}}},{{v:{b},duration:.55,ease:"power2.out",immediateRender:false}},{t-.05:.2f});press("#num",{t+.45:.2f});')
        js.append(f'tl.to("#cur",{{attr:{{transform:"translate(0,{rungs[j]})"}},duration:.55,ease:"expo.out"}},{t-.05:.2f});')
        js.append(f'tl.to("#v{j-1}",{{color:"{GR}",duration:.3}},{t:.2f});blurIn("#v{j}",{t-.05:.2f});tl.to("#v{j}",{{color:"{Y}",duration:.2}},{t:.2f});')
        js.append(f'tl.to("#flag",{{y:{fy(j+1)},duration:.6,ease:"expo.inOut"}},{t+.05:.2f});')
    js += [f'tl.to("#lad svg path,.rl",{{filter:"blur(7px)",opacity:.35,duration:.5,ease:"power2.out"}},{t_num-.05:.2f});',
           f'tl.to("#num",{{filter:"blur(4px)",opacity:.6,duration:.4}},{t_chg:.2f});',
           f'tl.to("#cnt,#lad",{{opacity:.08,filter:"blur(10px)",duration:.6,ease:"power2.out"}},{t_but:.2f});']
    for i, t in enumerate(ts):
        js.append(f'blurIn("#s{i}",{t-.06:.2f},.4,18);')
    js += [f'tl.to("#sks",{{opacity:0,filter:"blur(16px)",scale:.9,duration:.25,ease:"power2.in"}},{t_more-.2:.2f});',
           f'tl.fromTo("#fl",{{opacity:0}},{{opacity:.7,duration:.05}},{t_more-.03:.2f});tl.to("#fl",{{opacity:0,duration:.45}},{t_more+.03:.2f});',
           f'tl.fromTo("#more",{{opacity:0,scale:1.5,filter:"blur(24px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.45,ease:"expo.out"}},{t_more-.05:.2f});',
           f'tl.fromTo("#more",{{letterSpacing:"-0.02em"}},{{letterSpacing:"0.01em",duration:{max(dur-t_more,.3):.2f},ease:"none"}},{t_more:.2f});',
           f'tl.fromTo("#gl2",{{opacity:0}},{{opacity:1,duration:.5}},{t_more:.2f});']
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("money"); print(stills("money"))
