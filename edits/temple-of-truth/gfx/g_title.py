"""Title card (alpha, over a slow temple shot): small tracked label, HOW TO STOP RUNNING (white) / FROM ANXIETY (yellow,
textured, sheen), rule + streak + corner ticks, slow parallax. Same build as the book-doc series title."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from kit import *
def build(name="title"):
    dur = Cue(name).dur
    L1, L2 = "HOW TO STOP RUNNING", "FROM ANXIETY"
    y0 = 370
    body = [
        f'<div class="a" id="sc" style="left:0;top:{y0 - 170}px;width:1920px;height:640px;background:radial-gradient(ellipse at 50% 50%,rgba(0,0,0,.62),rgba(0,0,0,0) 68%);opacity:0"></div>',
        f'<div class="glow" id="gl" style="left:460px;top:{y0 - 330}px;width:1000px;height:980px;opacity:0"></div>',
        f'<div class="a cx mm y sh" id="lab" style="top:{y0}px;font-size:24px">DAN MEJIA &amp; ASH &middot; SANCTUARY OF TRUTH, PATTAYA</div>',
        f'<div class="rule" id="lr1" style="left:{960 - 700}px;top:{y0 + 12}px;width:120px;transform-origin:right;opacity:.85"></div>',
        f'<div class="rule" id="lr2" style="left:{960 + 580}px;top:{y0 + 12}px;width:120px;transform-origin:left;opacity:.85"></div>',
        f'<div class="a cx ar w sh" id="l1" style="top:{y0 + 56}px;font-size:100px;white-space:nowrap">{spans(L1)}</div>',
        f'<div class="a cx ar" id="l2" style="top:{y0 + 56 + 106}px;font-size:132px;white-space:nowrap;filter:drop-shadow(0 6px 22px rgba(0,0,0,.55))">{spans(L2, "tx")}</div>',
        f'<div class="a cx ar" id="sh2" style="top:{y0 + 56 + 106}px;font-size:132px;white-space:nowrap;'
        f'background:linear-gradient(100deg,rgba(255,255,255,0) 44%,rgba(255,255,255,.95) 50%,rgba(255,255,255,0) 56%);'
        f'background-size:250% 100%;background-position:100% 0;-webkit-background-clip:text;background-clip:text;color:transparent">{spans(L2)}</div>',
        f'<div class="rule" id="ru" style="left:300px;top:{y0 + 56 + 106 + 146}px;width:1320px;transform-origin:center"></div>',
        f'<div class="streak" id="stk" style="left:0;top:{y0 + 56 + 106 + 144}px;width:620px"></div>',
        f'<div class="a" id="tk" style="left:150px;top:{y0 - 70}px;width:1620px;height:{56 + 128 + 160 + 130}px">{ticks(0)}</div>',
    ]
    js = [f'fadeIn("#sc",0,.6);fadeIn("#gl",.1,1.4);drift("#gl",{dur:.2f},60,-30);',
          f'tl.fromTo("#lab",{{opacity:0,letterSpacing:"0.6em",filter:"blur(12px)"}},{{opacity:1,letterSpacing:"0.24em",filter:"blur(0px)",duration:1.3,ease:"expo.out"}},.1);',
          f'grow("#lr1",.35,.9);grow("#lr2",.35,.9);',
          f'letters("#l1 span",.35,.035,.8);letters("#l2 span",.85,.05,.8);',
          f'tl.set("#sh2",{{opacity:0}},0);tl.set("#sh2",{{opacity:1}},1.7);',
          f'tl.fromTo("#l1",{{x:12}},{{x:-14,duration:{dur:.2f},ease:"none"}},0);tl.fromTo("#l2,#sh2",{{x:-12}},{{x:14,duration:{dur:.2f},ease:"none"}},0);',
          f'grow("#ru",1.3,1.0);streak("#stk",1.4,-640,1940,1.2);',
          f'tl.fromTo("#tk .tick",{{opacity:0,scale:1.6}},{{opacity:.9,scale:1,duration:.7,ease:"expo.out",stagger:.06}},1.3);',
          f'tl.fromTo("#sh2",{{backgroundPosition:"100% 0"}},{{backgroundPosition:"0% 0",duration:1.3,ease:"power2.inOut"}},2.0);',
          f'tl.to("#root .a,#root .rule,#root .glow",{{opacity:0,filter:"blur(14px)",duration:.5,ease:"power2.in"}},{dur - .55:.2f});']
    write(name, "".join(body), "\n".join(js), dur, alpha=True)
if __name__ == "__main__":
    build(); render("title"); print(stills("title"))
