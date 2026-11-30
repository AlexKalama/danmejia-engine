"""VERTICAL (9:16) moving finish line: same perspective running track as g_finish, re-laid out for Shorts.
Headline stacked on top (THE FINISH LINE / moves), the track below it inside the safe box, centred on x 476.
A glowing runner dot closes in on the finish tape ('that'); on 'move' and 'finish' the tape slides further away.
Run: GFX_PORTRAIT=1 python3 v_finish.py"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from kit import *

SAFE_C = (476, 719)        # centre of the Shorts safe box; camera push scales around it
VX = 476                   # vanishing x
H, Y0 = 700, 1096          # horizon y, near y
EDGE = (92, 860)           # near track edges
PH = 170                   # post height at depth 0
RS = 1.0                   # runner size at depth 0


def py(d): return H + (Y0 - H) / (1 + d)
def px(d, x): return VX + (x - VX) / (1 + d)


def build(name="v_finish", key="finish"):
    c = Cue(key); dur = c.dur
    t_that = c.at("that"); t_move = c.at("move"); t_the = c.at("the"); t_fin = c.at("finish")
    lanes = [EDGE[0] + (EDGE[1] - EDGE[0]) * k / 4 for k in range(5)]
    svg = [f'<svg class="a" style="left:0;top:0;width:1080px;height:1920px" viewBox="0 0 1080 1920">',
           f'<defs><linearGradient id="fade" gradientUnits="userSpaceOnUse" x1="0" y1="{Y0 + 40}" x2="0" y2="{H}"><stop offset="0" stop-color="#fff" stop-opacity=".8"/>'
           f'<stop offset=".8" stop-color="#fff" stop-opacity=".3"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
           f'<linearGradient id="hz" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{Y}" stop-opacity="0"/><stop offset=".5" stop-color="{Y}" stop-opacity=".8"/>'
           f'<stop offset="1" stop-color="{Y}" stop-opacity="0"/></linearGradient></defs>',
           f'<path id="hzl" d="M{EDGE[0]} {H} H{EDGE[1]}" stroke="url(#hz)" stroke-width="2" opacity="0"/>']
    for i, x in enumerate(lanes):
        svg.append(f'<path class="ln tr" pathLength="1" d="M{x:.1f} {Y0 + 40} L{px(60, x):.1f} {py(60):.1f}" stroke="url(#fade)" stroke-width="{3 if i in (0, 4) else 2}" style="stroke-dasharray:1 1;stroke-dashoffset:1"/>')
    for d in (.35, .8, 1.5, 2.6, 4.2, 7, 12):
        svg.append(f'<path class="ln mk" d="M{px(d, EDGE[0]):.1f} {py(d):.1f} H{px(d, EDGE[1]):.1f}" stroke="rgba(255,255,255,{.34 / (1 + d * .2):.3f})" stroke-width="1.5" opacity="0"/>')
    svg += [f'<line id="p0" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity="0"/><line id="p1" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity="0"/>',
            f'<line id="tp" stroke="{Y}" stroke-width="5" stroke-linecap="round" opacity="0" style="filter:drop-shadow(0 0 10px rgba(255,227,0,.8))"/>',
            f'<g id="tr2" opacity=".18"><circle r="22" fill="{Y}" style="filter:blur(6px)"/></g><g id="tr1" opacity=".3"><circle r="22" fill="{Y}" style="filter:blur(4px)"/></g>',
            f'<g id="rn" opacity="0"><circle r="54" fill="rgba(255,227,0,.25)" style="filter:blur(14px)"/><circle r="22" fill="{Y}"/><circle r="9" fill="#fff"/></g></svg>']
    body = [f'<style>#cam{{transform-origin:{SAFE_C[0]}px {SAFE_C[1]}px}}</style>',
            f'<div class="glow" id="gl" style="left:{VX - 450}px;top:{H - 380}px;width:900px;height:760px;opacity:0"></div>', *svg,
            f'<div class="a" id="tl" style="left:0;top:0;width:400px"><div class="mm y" id="tli" style="text-align:center;font-size:34px;opacity:0">THAT</div></div>',
            f'<div class="a" id="hd" style="left:64px;width:824px;text-align:center;top:322px">'
            f'<div><span class="yu w" id="h1" style="display:inline-block;font-size:96px;white-space:nowrap">{spans("THE FINISH LINE")}</span></div>'
            f'<div style="margin-top:2px"><span class="bh y" id="h2" style="display:inline-block;font-size:190px;text-shadow:0 0 34px rgba(255,227,0,.35)">moves</span></div></div>']
    js = [f'push("#cam",{dur:.2f},1,1.05);', 'fadeIn("#gl",0,1.0);',
          'const S={tape:1.1,run:0.0};',
          f'const PY=d=>{H}+({Y0}-{H})/(1+d),PX=(d,x)=>{VX}+(x-{VX})/(1+d);',
          'const at=(id,o)=>{const e=document.getElementById(id);for(const k in o)e.setAttribute(k,o[k])};',
          f'const R=()=>{{const d=S.tape,y=PY(d),xa=PX(d,{EDGE[0]}),xb=PX(d,{EDGE[1]}),ph={PH}/(1+d);'
          'at("tp",{x1:xa,y1:y-ph*.62,x2:xb,y2:y-ph*.62});at("p0",{x1:xa,y1:y,x2:xa,y2:y-ph});at("p1",{x1:xb,y1:y,x2:xb,y2:y-ph});'
          f'gsap.set("#tl",{{x:{VX}-200,y:y-ph-58}});'
          f'const r=S.run;[["rn",r],["tr1",Math.max(0,r-.18)],["tr2",Math.max(0,r-.36)]].forEach(([id,q])=>{{const s=Math.max(.3,{RS}/(1+q));'
          f'document.getElementById(id).setAttribute("transform",`translate({VX},${{PY(q)-14/(1+q)}}) scale(${{s}})`)}})}};',
          'tl.eventCallback("onUpdate",R);R();',
          'tl.fromTo(".tr",{strokeDashoffset:1},{strokeDashoffset:0,duration:.9,ease:"expo.out",stagger:.05},0);',
          'tl.to(".mk",{opacity:1,duration:.5,stagger:.05},.2);tl.to("#hzl",{opacity:1,duration:.8},.1);',
          'tl.to("#tp,#p0,#p1",{opacity:1,duration:.35},.25);',
          f'tl.to("#rn",{{opacity:1,duration:.3}},.05);',
          f'blurIn("#tli",{t_that - .08:.2f});',
          # runner closes in, tape escapes twice
          f'tl.to(S,{{run:.95,duration:{t_move - .05:.2f},ease:"power1.inOut"}},.05);',
          f'tl.to(S,{{tape:3.6,duration:.7,ease:"expo.out"}},{t_move - .05:.2f});',
          f'tl.to(S,{{run:2.9,duration:{max(t_fin - t_move, .3):.2f},ease:"power1.in"}},{t_move:.2f});',
          f'tl.to(S,{{tape:11,duration:.7,ease:"expo.out"}},{t_fin - .05:.2f});',
          f'tl.to(S,{{run:6.5,duration:{max(dur - t_fin, .3):.2f},ease:"power1.inOut"}},{t_fin:.2f});',
          f'tl.fromTo("#gl",{{y:0,scale:1}},{{y:-60,scale:.75,duration:{dur - t_move:.2f},ease:"power2.out"}},{t_move:.2f});',
          f'tl.fromTo("#tp",{{strokeWidth:5}},{{strokeWidth:9,duration:.15,yoyo:true,repeat:1}},{t_move - .05:.2f});',
          f'tl.fromTo("#tp",{{strokeWidth:5}},{{strokeWidth:9,duration:.15,yoyo:true,repeat:1}},{t_fin - .05:.2f});',
          # headline
          f'tl.fromTo("#h2",{{opacity:0,x:60,filter:"blur(16px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:.55,ease:"expo.out"}},{t_move - .08:.2f});',
          f'letters("#h1 span",{t_the - .1:.2f},.025,.5);',
          f'tl.fromTo("#h2",{{x:0}},{{x:26,duration:{max(dur - t_move - .6, .3):.2f},ease:"sine.out"}},{t_move + .5:.2f});',
          ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("v_finish"); print(stills("v_finish"))
