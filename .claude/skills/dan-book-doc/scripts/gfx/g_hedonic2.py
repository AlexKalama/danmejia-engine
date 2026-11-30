"""Emotional level line chart: flat BASELINE, EVENT marker drops, the line spikes on 'changes',
then eases back to the baseline 'over time' (ADJUSTING). A glowing yellow dot rides the line."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from kit import *


def build(name="hedonic2"):
    c = Cue(name); dur = c.dur
    t_hap = c.at("happens"); t_emo = c.at("emotional"); t_chg = c.at("changes"); t_over = c.at("over"); t_time = c.at("time")
    t_mind = c.at("mind"); t_adj = c.at("adjusting")
    x0, x1, yb, xe, xp, yp, xr = 240, 1680, 730, 700, 900, 300, 1440
    D = f"M{x0} {yb} L{xe} {yb} C{xe+70} {yb} {xp-110} {yp} {xp} {yp} C{xp+170} {yp} {xr-260} {yb} {xr} {yb} L{x1} {yb}"
    A = D + f" L{x1} {yb} L{x0} {yb} Z"
    body = [
        f'<div class="glow" id="gl" style="left:{xp-420}px;top:{yp-380}px;width:840px;height:760px;opacity:0"></div>',
        f'<svg class="a" style="left:0;top:0;width:1920px;height:1080px" viewBox="0 0 1920 1080">'
        f'<defs><linearGradient id="ag" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{Y}" stop-opacity=".28"/><stop offset="1" stop-color="{Y}" stop-opacity="0"/></linearGradient>'
        f'<clipPath id="cp"><rect id="cpr" x="{x0}" y="0" width="0" height="1080"/></clipPath></defs>'
        # axes
        f'<path id="yax" class="ln" pathLength="1" d="M{x0} {yb+40} V{yp-60}" stroke="rgba(255,255,255,.35)" stroke-width="2" style="stroke-dasharray:1 1"/>'
        f'<path id="yar" class="ln" d="M{x0-9} {yp-48} L{x0} {yp-62} L{x0+9} {yp-48}" stroke="rgba(255,255,255,.35)" stroke-width="2" opacity="0"/>'
        f'<path id="xax" class="ln" pathLength="1" d="M{x0} {yb+70} H{x1}" stroke="rgba(255,255,255,.35)" stroke-width="2" style="stroke-dasharray:1 1"/>'
        f'<path id="xar" class="ln" d="M{x1-14} {yb+61} L{x1} {yb+70} L{x1-14} {yb+79}" stroke="rgba(255,255,255,.35)" stroke-width="2" opacity="0"/>'
        f'<path id="ref" class="ln" pathLength="1" d="M{x0} {yb} H{x1}" stroke="rgba(255,255,255,.28)" stroke-width="2" stroke-dasharray="0.006 0.008" style="opacity:0"/>'
        f'<path d="{A}" fill="url(#ag)" clip-path="url(#cp)"/>'
        f'<path id="ev" class="ln" d="M{xe} {yp-40} V{yb+70}" stroke="{Y}" stroke-width="2" stroke-dasharray="8 10" opacity="0"/>'
        f'<path id="ln" class="ln" pathLength="1" d="{D}" stroke="{Y}" stroke-width="5" style="stroke-dasharray:1 1;stroke-dashoffset:1;filter:drop-shadow(0 0 10px rgba(255,227,0,.55))"/>'
        f'<g id="dot" opacity="0"><g id="dotin"><circle r="34" fill="rgba(255,227,0,.22)" style="filter:blur(8px)"/><circle r="12" fill="{Y}"/><circle r="5" fill="#fff"/></g></g>'
        f'<g id="evd" opacity="0"><path d="M{xe} {yb-14} L{xe+14} {yb} L{xe} {yb+14} L{xe-14} {yb} Z" fill="{K}" stroke="{Y}" stroke-width="3"/></g>'
        f'</svg>',
        label("EMOTIONAL EXPERIENCE", x0 + 28, yp - 78, "lemo", 24, WH),
        f'<div class="a mm y" id="lev" style="left:{xe-200}px;width:400px;text-align:center;top:{yb+92}px;font-size:26px">EVENT</div>',
        f'<div class="a mm" id="lbase" style="right:{1920-x1}px;top:{yb-52}px;font-size:24px;color:{GR};text-align:right">BASELINE</div>',
        f'<div class="a mm" id="ltime" style="right:{1920-x1}px;top:{yb+92}px;font-size:24px;color:{GR};text-align:right">TIME</div>',
        f'<div class="a" id="ladj" style="left:{xr-180}px;top:{yp+150}px;display:flex;align-items:center;gap:14px">'
        f'<svg viewBox="0 0 24 24" style="width:34px;height:34px;stroke:{Y};stroke-width:2"><path class="ln" d="M12 4v15M6 13l6 6 6-6"/></svg>'
        f'<div class="mm y" style="font-size:26px">ADJUSTING</div></div>',
    ]
    js = [
        f'push("#cam",{dur:.2f},1,1.05);',
        f'const P=document.querySelector("#ln"),L=P.getTotalLength();',
        'const pAtX=x=>{let a=0,b=L;for(let i=0;i<40;i++){const m=(a+b)/2;if(P.getPointAtLength(m).x<x)a=m;else b=m}return a/L};',
        'const S={p:0};const upd=()=>{const q=P.getPointAtLength(S.p*L);gsap.set("#ln",{strokeDashoffset:1-S.p});'
        'document.querySelector("#dot").setAttribute("transform",`translate(${q.x},${q.y})`);document.querySelector("#cpr").setAttribute("width",Math.max(0,q.x-' + str(x0) + '))};',
        'const go=(p,t,d,e)=>tl.to(S,{p:p,duration:d,ease:e,onUpdate:upd},t);upd();',
        # baseline in
        f'draw("#yax",0,.7);draw("#xax",.05,.8);tl.to("#yar,#xar",{{opacity:1,duration:.3}},.6);',
        f'tl.to("#ref",{{opacity:1,duration:.5}},.1);fadeIn("#lbase",.35,.5);fadeIn("#ltime",.5,.5);',
        f'tl.to("#dot",{{opacity:1,duration:.25}},.05);go(pAtX({xe}),.05,{max(t_hap-.15,.4):.2f},"power2.inOut");',
        # event marker drops
        f'tl.fromTo("#ev",{{opacity:0,y:-120}},{{opacity:1,y:0,duration:.6,ease:"bounce.out"}},{t_hap-.1:.2f});',
        f'tl.fromTo("#evd",{{opacity:0,scale:0,svgOrigin:"{xe} {yb}"}},{{opacity:1,scale:1,duration:.45,ease:"back.out(3)"}},{t_hap+.2:.2f});',
        f'blurIn("#lev",{t_hap-.05:.2f});',
        # spike
        f'blurIn("#lemo",{t_emo-.1:.2f});',
        f'go(pAtX({xp}),{t_emo:.2f},{t_chg+.3-t_emo:.2f},"power3.inOut");',
        f'tl.fromTo("#gl",{{opacity:0,scale:.6}},{{opacity:1,scale:1.1,duration:.5,ease:"expo.out"}},{t_chg:.2f});',
        f'tl.fromTo("#dotin",{{scale:1,svgOrigin:"0 0"}},{{scale:1.5,duration:.18,yoyo:true,repeat:1,ease:"power2.out"}},{t_chg+.25:.2f});',
        # back down over time
        f'go(pAtX({xr}),{t_over:.2f},{t_adj+.35-t_over:.2f},"sine.inOut");',
        f'tl.to("#gl",{{opacity:0,duration:{t_adj-t_over:.2f}}},{t_over:.2f});',
        f'tl.to("#ltime",{{color:"{Y}",duration:.3}},{t_time-.05:.2f});tl.to("#xax",{{stroke:"{Y}",duration:.3}},{t_time-.05:.2f});',
        f'blurIn("#ladj",{t_adj-.1:.2f});',
        f'tl.to("#ladj svg",{{y:10,duration:.5,yoyo:true,repeat:3,ease:"sine.inOut"}},{t_adj+.3:.2f});',
        f'go(1,{t_adj+.4:.2f},{max(dur-t_adj-.5,.3):.2f},"power1.out");',
        f'tl.to("#lbase",{{color:"{Y}",duration:.3}},{t_adj+.35:.2f});tl.to("#ref",{{stroke:"rgba(255,227,0,.6)",duration:.4}},{t_adj+.35:.2f});',
    ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("hedonic2"); print(stills("hedonic2"))
