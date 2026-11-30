"""THE AGREEMENT: an off-white paper contract. The clause writes in on the spoken words, a signature draws with a pen,
then on 'Until you understand adaptation' a strike crosses the clause and a yellow ADAPTATION stamp lands."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from kit import *


def build(name="agreement"):
    c = Cue(name); dur = c.dur
    t_when = c.at("When"); t_that = c.at("that", end=True); t_then = c.at("then"); t_sat = c.at("satisfied"); t_sat_e = c.at("satisfied", end=True, after=0)
    t_agr = c.at("agreement"); t_sounds = c.at("sounds"); t_reas = c.at("reasonable", end=True)
    t_until = c.at("Until"); t_adapt = c.at("adaptation")
    CX, CY, CW, CH = 340, 150, 1240, 780
    L1, L2, L3 = "WHEN I FINALLY GET THAT…", "…THEN I’LL ALLOW MYSELF", "TO BE "
    ty = [236, 340, 444]
    rules = "".join(f'<div class="a" style="left:110px;right:110px;top:{y+66}px;height:1px;background:rgba(0,0,0,.12)"></div>' for y in ty)
    sig = "M0 40 C20 -10 40 -6 34 30 C30 56 52 54 66 20 C76 -4 92 8 86 34 C82 52 104 46 118 22 C128 6 140 10 138 30 C136 46 156 44 176 28 C196 14 214 22 236 30 C262 38 300 26 330 18"
    body = [
        f'<div class="glow" id="gl" style="left:{CX-200}px;top:-60px;width:{CW+400}px;height:1200px;opacity:0"></div>',
        f'<div class="a wb" id="card" style="left:{CX}px;top:{CY}px;width:{CW}px;height:{CH}px;border-radius:6px;'
        f'box-shadow:0 40px 90px rgba(0,0,0,.7),0 0 0 1px rgba(255,255,255,.08)">'
        f'<div class="a cx ar k" style="left:0;width:{CW}px;top:72px;font-size:64px;letter-spacing:.01em" id="hd">THE AGREEMENT</div>'
        f'<div class="a" id="hr" style="left:{CW//2-140}px;top:162px;width:280px;height:3px;background:{K}"></div>'
        f'{rules}'
        f'<div class="a yu k" id="c1" style="left:110px;top:{ty[0]}px;font-size:72px;white-space:nowrap">{spans(L1)}</div>'
        f'<div class="a yu k" id="c2" style="left:110px;top:{ty[1]}px;font-size:72px;white-space:nowrap">{spans(L2)}</div>'
        f'<div class="a yu k" id="c3" style="left:110px;top:{ty[2]}px;font-size:72px;white-space:nowrap">{spans(L3)}'
        f'<span id="satw" style="display:inline-block;position:relative">'
        f'<span class="a yb" id="hl" style="left:-10px;right:-14px;top:6px;bottom:-4px;transform-origin:left;transform:scaleX(0)"></span>'
        f'<span style="position:relative">{spans("SATISFIED.", "sat")}</span></span></div>'
        f'<div class="a" id="sl" style="left:110px;top:{CH-150}px;width:560px;height:2px;background:{K};transform-origin:left;transform:scaleX(0)"></div>'
        f'<svg class="a" id="sg" viewBox="0 -20 340 90" style="left:150px;top:{CH-232}px;width:400px;height:106px;overflow:visible">'
        f'<path class="ln" pathLength="1" d="{sig}" stroke="{K}" stroke-width="4" style="stroke-dasharray:1 1;stroke-dashoffset:1"/></svg>'
        f'{ico("pen", "pen", 120, CH - 250, 64, K, 1.5)}'
        f'<div class="a strike" id="st1" style="left:96px;top:{ty[0]+31}px;width:1040px;transform:scaleX(0);background:{K};box-shadow:none"></div>'
        f'<div class="a strike" id="st2" style="left:96px;top:{ty[1]+31}px;width:990px;transform:scaleX(0);background:{K};box-shadow:none"></div>'
        f'<div class="a strike" id="st3" style="left:96px;top:{ty[2]+31}px;width:700px;transform:scaleX(0);background:{K};box-shadow:none"></div>'
        f'<div class="a" style="left:0;width:{CW}px;top:{CH-244}px;display:flex;justify-content:center"><div class="yb" id="stamp" style="padding:14px;border-radius:6px;opacity:0;box-shadow:0 14px 40px rgba(0,0,0,.35)">'
        f'<div style="border:4px solid {K};border-radius:3px;padding:22px 34px 16px" class="ar k"><div style="font-size:92px;line-height:.9">ADAPTATION</div></div></div></div>'
        f'</div>',
    ]
    n1, n2 = len(L1), len(L2) + len(L3) + len("SATISFIED.")
    st1 = max(.02, (t_that - t_when - .2) / n1); st2 = max(.02, (t_sat_e - t_then - .2) / n2)
    js = [f'push("#cam",{dur:.2f},1,1.05);', 'fadeIn("#gl",0,1.0);',
          f'tl.fromTo("#card",{{opacity:0,y:60,rotationX:12,filter:"blur(12px)"}},{{opacity:1,y:0,rotationX:0,filter:"blur(0px)",duration:.6,ease:"expo.out"}},0);',
          f'tl.fromTo("#card",{{y:0}},{{y:-14,duration:{dur-.6:.2f},ease:"sine.inOut"}},.6);',
          f'tl.fromTo("#hd",{{opacity:0,letterSpacing:".3em"}},{{opacity:1,letterSpacing:".01em",duration:.8,ease:"expo.out"}},.05);grow("#hr",.2,.7);',
          f'tl.fromTo("#c1 span",{{opacity:0,y:10,filter:"blur(6px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.3,ease:"power2.out",stagger:{st1:.3f}}},{max(t_when, .15):.2f});',
          f'tl.fromTo("#c2 span,#c3 > span:not(#satw),#c3 .sat",{{opacity:0,y:10,filter:"blur(6px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.3,ease:"power2.out",stagger:{st2:.3f}}},{t_then-.05:.2f});',
          f'tl.to("#hl",{{scaleX:1,duration:.5,ease:"expo.out"}},{t_sat:.2f});',
          # signature
          f'tl.to("#sl",{{scaleX:1,duration:.6,ease:"expo.inOut"}},{t_agr-.1:.2f});',
          f'tl.fromTo("#pen",{{opacity:0,x:0,y:-20}},{{opacity:1,y:0,duration:.3,ease:"power2.out"}},{t_agr:.2f});draw("#pen .d",{t_agr:.2f},.5);',
          f'tl.to("#sg path",{{strokeDashoffset:0,duration:{max(t_reas-t_sounds,.6):.2f},ease:"power1.inOut"}},{t_sounds:.2f});',
          f'tl.to("#pen",{{x:400,duration:{max(t_reas-t_sounds,.6):.2f},ease:"power1.inOut"}},{t_sounds:.2f});',
          f'tl.to("#pen",{{opacity:0,y:-30,duration:.3}},{t_sounds+max(t_reas-t_sounds,.6)+.05:.2f});',
          # strike + stamp
          f'tl.to("#st1",{{scaleX:1,duration:.35,ease:"expo.out"}},{t_until:.2f});tl.to("#st2",{{scaleX:1,duration:.35,ease:"expo.out"}},{t_until+.12:.2f});tl.to("#st3",{{scaleX:1,duration:.35,ease:"expo.out"}},{t_until+.24:.2f});',
          f'tl.to("#c1,#c2,#c3",{{opacity:.55,duration:.4}},{t_until+.2:.2f});',
          f'tl.fromTo("#stamp",{{opacity:0,scale:2.2,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.28,ease:"power4.in"}},{t_adapt-.22:.2f});',
          f'tl.fromTo("#card",{{scale:1}},{{scale:.985,duration:.07,yoyo:true,repeat:1,ease:"power2.out"}},{t_adapt+.06:.2f});',
          f'tl.fromTo("#gl",{{scale:1}},{{scale:1.25,duration:.6,ease:"expo.out"}},{t_adapt:.2f});',
          ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("agreement"); print(stills("agreement"))
