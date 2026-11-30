"""Vertical (1080x1920) emotional level line chart: flat BASELINE, EVENT marker drops, the line spikes on 'changes',
then eases back to the baseline 'over time' (ADJUSTING). Same look and cue timing as g_hedonic2.py; the chart is
narrower and taller to fill the safe column (x 64-888, y 288-1150)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from kit import *

CXS, CYS = 476, 719                              # safe-box centre = camera push origin


def build(name="v_hedonic2"):
    c = Cue("hedonic2"); dur = c.dur
    t_hap = c.at("happens"); t_emo = c.at("emotional"); t_chg = c.at("changes"); t_over = c.at("over"); t_time = c.at("time")
    t_mind = c.at("mind"); t_adj = c.at("adjusting")
    k = .518                                     # horizontal squeeze of the landscape chart (1440 -> 746 px)
    x0, x1, yb, yp = 100, 846, 960, 520
    xe, xp, xr = x0 + 460 * k, x0 + 660 * k, x0 + 1200 * k
    f = lambda v: f"{v:.1f}"
    D = (f"M{x0} {yb} L{f(xe)} {yb} C{f(xe+70*k)} {yb} {f(xp-110*k)} {yp} {f(xp)} {yp} "
         f"C{f(xp+170*k)} {yp} {f(xr-260*k)} {yb} {f(xr)} {yb} L{x1} {yb}")
    A = D + f" L{x1} {yb} L{x0} {yb} Z"
    body = [
        f'<div class="glow" id="gl" style="left:{xp-420:.0f}px;top:{yp-380}px;width:840px;height:760px;opacity:0"></div>',
        f'<svg class="a" style="left:0;top:0;width:1080px;height:1920px" viewBox="0 0 1080 1920">'
        f'<defs><linearGradient id="ag" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{Y}" stop-opacity=".28"/><stop offset="1" stop-color="{Y}" stop-opacity="0"/></linearGradient>'
        f'<clipPath id="cp"><rect id="cpr" x="{x0}" y="0" width="0" height="1920"/></clipPath></defs>'
        # axes
        f'<path id="yax" class="ln" pathLength="1" d="M{x0} {yb+40} V{yp-60}" stroke="rgba(255,255,255,.35)" stroke-width="2" style="stroke-dasharray:1 1"/>'
        f'<path id="yar" class="ln" d="M{x0-9} {yp-48} L{x0} {yp-62} L{x0+9} {yp-48}" stroke="rgba(255,255,255,.35)" stroke-width="2" opacity="0"/>'
        f'<path id="xax" class="ln" pathLength="1" d="M{x0} {yb+70} H{x1}" stroke="rgba(255,255,255,.35)" stroke-width="2" style="stroke-dasharray:1 1"/>'
        f'<path id="xar" class="ln" d="M{x1-14} {yb+61} L{x1} {yb+70} L{x1-14} {yb+79}" stroke="rgba(255,255,255,.35)" stroke-width="2" opacity="0"/>'
        f'<path id="ref" class="ln" pathLength="1" d="M{x0} {yb} H{x1}" stroke="rgba(255,255,255,.28)" stroke-width="2" stroke-dasharray="0.006 0.008" style="opacity:0"/>'
        f'<path d="{A}" fill="url(#ag)" clip-path="url(#cp)"/>'
        f'<path id="ev" class="ln" d="M{f(xe)} {yp-40} V{yb+70}" stroke="{Y}" stroke-width="2" stroke-dasharray="8 10" opacity="0"/>'
        f'<path id="ln" class="ln" pathLength="1" d="{D}" stroke="{Y}" stroke-width="5" style="stroke-dasharray:1 1;stroke-dashoffset:1;filter:drop-shadow(0 0 10px rgba(255,227,0,.55))"/>'
        f'<g id="dot" opacity="0"><g id="dotin"><circle r="34" fill="rgba(255,227,0,.22)" style="filter:blur(8px)"/><circle r="12" fill="{Y}"/><circle r="5" fill="#fff"/></g></g>'
        f'<g id="evd" opacity="0"><path d="M{f(xe)} {yb-14} L{f(xe+14)} {yb} L{f(xe)} {yb+14} L{f(xe-14)} {yb} Z" fill="{K}" stroke="{Y}" stroke-width="3"/></g>'
        f'</svg>',
        label("EMOTIONAL EXPERIENCE", x0 + 28, yp - 104, "lemo", 34, WH),
        f'<div class="a mm y" id="lev" style="left:{xe-200:.0f}px;width:400px;text-align:center;top:{yb+92}px;font-size:38px">EVENT</div>',
        f'<div class="a mm" id="lbase" style="right:{1080-x1}px;top:{yb+14}px;font-size:34px;color:{GR};text-align:right">BASELINE</div>',
        f'<div class="a mm" id="ltime" style="right:{1080-x1}px;top:{yb+92}px;font-size:34px;color:{GR};text-align:right">TIME</div>',
        f'<div class="a" id="ladj" style="left:{xr-206:.0f}px;top:{yp-20}px;display:flex;align-items:center;gap:14px">'
        f'<svg viewBox="0 0 24 24" style="width:40px;height:40px;stroke:{Y};stroke-width:2"><path class="ln" d="M12 4v15M6 13l6 6 6-6"/></svg>'
        f'<div class="mm y" style="font-size:34px">ADJUSTING</div></div>',
    ]
    js = [
        f'tl.set("#cam",{{transformOrigin:"{CXS}px {CYS}px"}},0);push("#cam",{dur:.2f},1,1.05);',
        f'const P=document.querySelector("#ln"),L=P.getTotalLength();',
        'const pAtX=x=>{let a=0,b=L;for(let i=0;i<40;i++){const m=(a+b)/2;if(P.getPointAtLength(m).x<x)a=m;else b=m}return a/L};',
        'const S={p:0};const upd=()=>{const q=P.getPointAtLength(S.p*L);gsap.set("#ln",{strokeDashoffset:1-S.p});'
        'document.querySelector("#dot").setAttribute("transform",`translate(${q.x},${q.y})`);document.querySelector("#cpr").setAttribute("width",Math.max(0,q.x-' + str(x0) + '))};',
        'const go=(p,t,d,e)=>tl.to(S,{p:p,duration:d,ease:e,onUpdate:upd},t);upd();',
        # baseline in
        f'draw("#yax",0,.7);draw("#xax",.05,.8);tl.to("#yar,#xar",{{opacity:1,duration:.3}},.6);',
        f'tl.to("#ref",{{opacity:1,duration:.5}},.1);fadeIn("#lbase",.35,.5);fadeIn("#ltime",.5,.5);',
        f'tl.to("#dot",{{opacity:1,duration:.25}},.05);go(pAtX({xe:.1f}),.05,{max(t_hap-.15,.4):.2f},"power2.inOut");',
        # event marker drops
        f'tl.fromTo("#ev",{{opacity:0,y:-120}},{{opacity:1,y:0,duration:.6,ease:"bounce.out"}},{t_hap-.1:.2f});',
        f'tl.fromTo("#evd",{{opacity:0,scale:0,svgOrigin:"{xe:.1f} {yb}"}},{{opacity:1,scale:1,duration:.45,ease:"back.out(3)"}},{t_hap+.2:.2f});',
        f'blurIn("#lev",{t_hap-.05:.2f});',
        # spike
        f'blurIn("#lemo",{t_emo-.1:.2f});',
        f'go(pAtX({xp:.1f}),{t_emo:.2f},{t_chg+.3-t_emo:.2f},"power3.inOut");',
        f'tl.fromTo("#gl",{{opacity:0,scale:.6}},{{opacity:1,scale:1.1,duration:.5,ease:"expo.out"}},{t_chg:.2f});',
        f'tl.fromTo("#dotin",{{scale:1,svgOrigin:"0 0"}},{{scale:1.5,duration:.18,yoyo:true,repeat:1,ease:"power2.out"}},{t_chg+.25:.2f});',
        # back down over time
        f'go(pAtX({xr:.1f}),{t_over:.2f},{t_adj+.35-t_over:.2f},"sine.inOut");',
        f'tl.to("#gl",{{opacity:0,duration:{t_adj-t_over:.2f}}},{t_over:.2f});',
        f'tl.to("#ltime",{{color:"{Y}",duration:.3}},{t_time-.05:.2f});tl.to("#xax",{{stroke:"{Y}",duration:.3}},{t_time-.05:.2f});',
        f'blurIn("#ladj",{t_adj-.1:.2f});',
        f'tl.to("#ladj svg",{{y:10,duration:.5,yoyo:true,repeat:3,ease:"sine.inOut"}},{t_adj+.3:.2f});',
        f'go(1,{t_adj+.4:.2f},{max(dur-t_adj-.5,.3):.2f},"power1.out");',
        f'tl.to("#lbase",{{color:"{Y}",duration:.3}},{t_adj+.35:.2f});tl.to("#ref",{{stroke:"rgba(255,227,0,.6)",duration:.4}},{t_adj+.35:.2f});',
    ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("v_hedonic2"); print(stills("v_hedonic2"))
