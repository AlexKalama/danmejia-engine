"""VERTICAL (9:16) THE AGREEMENT: same off-white paper contract as g_agreement, re-laid out for Shorts.
The clause writes in on the spoken words (5 short lines instead of 3 long ones), a signature draws with a pen,
then on 'Until you understand adaptation' a strike crosses every line and a yellow ADAPTATION stamp lands.
Run: GFX_PORTRAIT=1 python3 v_agreement.py"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from kit import *

SAFE_C = (476, 719)   # centre of the Shorts safe box; the camera push scales around it


def build(name="v_agreement", key="agreement"):
    c = Cue(key); dur = c.dur
    t_when = c.at("When"); t_that = c.at("that", end=True); t_then = c.at("then"); t_sat = c.at("satisfied"); t_sat_e = c.at("satisfied", end=True, after=0)
    t_agr = c.at("agreement"); t_sounds = c.at("sounds"); t_reas = c.at("reasonable", end=True)
    t_until = c.at("Until"); t_adapt = c.at("adaptation")
    CW, CH = 784, 800
    CX, CY = SAFE_C[0] - CW // 2, 333
    FS, PX = 66, 60
    G1 = ["WHEN I FINALLY", "GET THAT…"]                       # written on "When I finally get that"
    G2 = ["…THEN I’LL ALLOW", "MYSELF TO BE"]                   # + SATISFIED. on "then I'll allow myself to be satisfied"
    ty = [170, 254, 338, 422, 506]
    rules = "".join(f'<div class="a" style="left:{PX}px;right:{PX}px;top:{y + 60}px;height:1px;background:rgba(0,0,0,.12)"></div>' for y in ty)
    sig = "M0 40 C20 -10 40 -6 34 30 C30 56 52 54 66 20 C76 -4 92 8 86 34 C82 52 104 46 118 22 C128 6 140 10 138 30 C136 46 156 44 176 28 C196 14 214 22 236 30 C262 38 300 26 330 18"

    def line(i, inner):   # wrapper = text width, so the strike always fits the words
        return (f'<div class="a" style="left:{PX}px;top:{ty[i]}px;white-space:nowrap">'
                f'<div class="yu k" id="c{i + 1}" style="font-size:{FS}px;white-space:nowrap">{inner}</div>'
                f'<div class="a strike" id="st{i + 1}" style="left:-14px;right:-14px;top:25px;width:auto;transform:scaleX(0);background:{K};box-shadow:none"></div></div>')
    lines = [line(0, spans(G1[0])), line(1, spans(G1[1])), line(2, spans(G2[0])), line(3, spans(G2[1])),
             line(4, f'<span id="satw" style="display:inline-block;position:relative">'
                     f'<span class="a yb" id="hl" style="left:-10px;right:-14px;top:6px;bottom:-4px;transform-origin:left;transform:scaleX(0)"></span>'
                     f'<span style="position:relative">{spans("SATISFIED.", "sat")}</span></span>')]
    body = [
        f'<style>#cam{{transform-origin:{SAFE_C[0]}px {SAFE_C[1]}px}}</style>',
        f'<div class="glow" id="gl" style="left:{CX - 260}px;top:{CY - 260}px;width:{CW + 520}px;height:{CH + 520}px;opacity:0"></div>',
        f'<div class="a wb" id="card" style="left:{CX}px;top:{CY}px;width:{CW}px;height:{CH}px;border-radius:6px;'
        f'box-shadow:0 40px 90px rgba(0,0,0,.7),0 0 0 1px rgba(255,255,255,.08)">'
        f'<div class="a ar k" style="left:0;width:{CW}px;text-align:center;top:60px;font-size:42px;letter-spacing:.01em;white-space:nowrap" id="hd">THE AGREEMENT</div>'
        f'<div class="a" id="hr" style="left:{CW // 2 - 110}px;top:126px;width:220px;height:3px;background:{K}"></div>'
        f'{rules}{"".join(lines)}'
        f'<div class="a" id="sl" style="left:{PX}px;top:{CH - 120}px;width:520px;height:2px;background:{K};transform-origin:left;transform:scaleX(0)"></div>'
        f'<svg class="a" id="sg" viewBox="0 -20 340 90" style="left:{PX + 40}px;top:{CH - 202}px;width:400px;height:106px;overflow:visible">'
        f'<path class="ln" pathLength="1" d="{sig}" stroke="{K}" stroke-width="4" style="stroke-dasharray:1 1;stroke-dashoffset:1"/></svg>'
        f'{ico("pen", "pen", PX + 10, CH - 220, 64, K, 1.5)}'
        f'<div class="a" style="left:0;width:{CW}px;top:{CH - 226}px;display:flex;justify-content:center"><div class="yb" id="stamp" style="padding:14px;border-radius:6px;opacity:0;box-shadow:0 14px 40px rgba(0,0,0,.35)">'
        f'<div style="border:4px solid {K};border-radius:3px;padding:20px 30px 14px" class="ar k"><div style="font-size:76px;line-height:.9">ADAPTATION</div></div></div></div>'
        f'</div>',
    ]
    n1 = sum(len(s) for s in G1); n2 = sum(len(s) for s in G2) + len("SATISFIED.")
    st1 = max(.02, (t_that - t_when - .2) / n1); st2 = max(.02, (t_sat_e - t_then - .2) / n2)
    js = [f'push("#cam",{dur:.2f},1,1.05);', 'fadeIn("#gl",0,1.0);',
          f'tl.fromTo("#card",{{opacity:0,y:60,rotationX:12,filter:"blur(12px)"}},{{opacity:1,y:0,rotationX:0,filter:"blur(0px)",duration:.6,ease:"expo.out"}},0);',
          f'tl.fromTo("#card",{{y:0}},{{y:-14,duration:{dur - .6:.2f},ease:"sine.inOut"}},.6);',
          f'tl.fromTo("#hd",{{opacity:0,letterSpacing:".3em"}},{{opacity:1,letterSpacing:".01em",duration:.8,ease:"expo.out"}},.05);grow("#hr",.2,.7);',
          f'tl.fromTo("#c1 span,#c2 span",{{opacity:0,y:10,filter:"blur(6px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.3,ease:"power2.out",stagger:{st1:.3f}}},{max(t_when, .15):.2f});',
          f'tl.fromTo("#c3 span,#c4 span,#c5 .sat",{{opacity:0,y:10,filter:"blur(6px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.3,ease:"power2.out",stagger:{st2:.3f}}},{t_then - .05:.2f});',
          f'tl.to("#hl",{{scaleX:1,duration:.5,ease:"expo.out"}},{t_sat:.2f});',
          # signature
          f'tl.to("#sl",{{scaleX:1,duration:.6,ease:"expo.inOut"}},{t_agr - .1:.2f});',
          f'tl.fromTo("#pen",{{opacity:0,x:0,y:-20}},{{opacity:1,y:0,duration:.3,ease:"power2.out"}},{t_agr:.2f});draw("#pen .d",{t_agr:.2f},.5);',
          f'tl.to("#sg path",{{strokeDashoffset:0,duration:{max(t_reas - t_sounds, .6):.2f},ease:"power1.inOut"}},{t_sounds:.2f});',
          f'tl.to("#pen",{{x:400,duration:{max(t_reas - t_sounds, .6):.2f},ease:"power1.inOut"}},{t_sounds:.2f});',
          f'tl.to("#pen",{{opacity:0,y:-30,duration:.3}},{t_sounds + max(t_reas - t_sounds, .6) + .05:.2f});',
          # strike + stamp (5 lines struck in the same 0.24 s sweep the 3 landscape lines used, +0.06 s each)
          "".join(f'tl.to("#st{i + 1}",{{scaleX:1,duration:.35,ease:"expo.out"}},{t_until + .06 * i:.2f});' for i in range(5)),
          f'tl.to("#c1,#c2,#c3,#c4,#c5",{{opacity:.55,duration:.4}},{t_until + .2:.2f});',
          f'tl.fromTo("#stamp",{{opacity:0,scale:2.2,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.28,ease:"power4.in"}},{t_adapt - .22:.2f});',
          f'tl.fromTo("#card",{{scale:1}},{{scale:.985,duration:.07,yoyo:true,repeat:1,ease:"power2.out"}},{t_adapt + .06:.2f});',
          f'tl.fromTo("#gl",{{scale:1}},{{scale:1.25,duration:.6,ease:"expo.out"}},{t_adapt:.2f});',
          ]
    write(name, "".join(body), "\n".join(js), dur)


if __name__ == "__main__":
    build(); render("v_agreement"); print(stills("v_agreement"))
