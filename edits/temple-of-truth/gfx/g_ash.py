"""Name stamp for Ash (alpha, top-left, same family as g_place): a yellow breath-wave line icon draws in and keeps breathing,
ASH (Archivo) letters in, BREATHWORK FACILITATOR / FORMER BUDDHIST MONK track in (facts Dan gives in the intro), rule + streak."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from ovl_dm import *
WAVE = ('<path class="ln d" pathLength="1" d="M1.5 12c1.75-4.2 3.5-4.2 5.25 0s3.5 4.2 5.25 0 3.5-4.2 5.25 0 3.5 4.2 5.25 0"/>'
        '<path class="ln d" pathLength="1" style="opacity:.45" d="M4 17.5c1.3-2 2.7-2 4 0s2.7 2 4 0 2.7-2 4 0 2.7 2 4 0"/>')
def build(name="ash"):
    dur = Cue(name).dur
    X, Y0 = 110, 92; R = 1920 - X      # r3 (Dan 1:30): top-RIGHT, Ash stands on the right of the frame here; mirrored layout, text right-aligned
    body = [f'<div class="a" id="bk" style="left:1130px;top:30px;width:760px;height:250px;border-radius:24px;'
            f'background:radial-gradient(ellipse at 70% 48%,rgba(0,0,0,.6),rgba(0,0,0,.28) 48%,rgba(0,0,0,0) 72%);opacity:0"></div>',
            f'<svg class="a" id="wv" viewBox="0 0 24 24" style="left:{R - 62}px;top:{Y0 + 2}px;width:66px;height:66px;stroke:{Y};stroke-width:1.6;'
            f'filter:drop-shadow(0 0 10px rgba(255,227,0,.6))"><g id="wg" style="stroke-dasharray:1 1;transform-origin:12px 12px">{WAVE}</g></svg>',
            f'<div class="a ar w sh" id="t1" style="right:{X + 84}px;text-align:right;top:{Y0 - 6}px;font-size:70px;white-space:nowrap">{spans("ASH")}</div>',
            f'<div class="a mm y sh" id="t2" style="right:{X + 84}px;text-align:right;top:{Y0 + 70}px;font-size:19px;white-space:nowrap">BREATHWORK FACILITATOR</div>',
            f'<div class="a mm y sh" id="t3" style="right:{X + 84}px;text-align:right;top:{Y0 + 98}px;font-size:19px;white-space:nowrap;opacity:.9">FORMER BUDDHIST MONK</div>',
            f'<div class="rule" id="ru" style="left:{R - 84 - 380}px;top:{Y0 + 134}px;width:380px;transform-origin:right;box-shadow:0 0 12px rgba(255,227,0,.5)"></div>',
            f'<div class="streak" id="stk" style="left:0;top:{Y0 + 132}px;width:240px;height:4px"></div>']
    js = [JS_OV, 'fadeIn("#bk",0,.5);',
          'draw("#wv .d",.05,1.0);tl.fromTo("#wv",{opacity:0,x:14,filter:"blur(8px)"},{opacity:1,x:0,filter:"blur(0px)",duration:.7,ease:"expo.out"},.05);',
          'tl.fromTo("#wg",{scaleY:1},{scaleY:.55,duration:1.1,ease:"sine.inOut",yoyo:true,repeat:2},1.0);',
          'tl.fromTo("#t1 span",{opacity:0,y:30,rotationX:-70,transformPerspective:800,transformOrigin:"50% 100%",filter:"blur(12px)"},'
          '{opacity:1,y:0,rotationX:0,filter:"blur(0px)",duration:.8,ease:"expo.out",stagger:.07},.2);',
          'tl.fromTo("#t1",{letterSpacing:"0.12em"},{letterSpacing:"-0.02em",duration:1.2,ease:"expo.out"},.2);',
          'tl.fromTo("#t2",{opacity:0,letterSpacing:"0.6em",filter:"blur(10px)"},{opacity:1,letterSpacing:"0.24em",filter:"blur(0px)",duration:1.1,ease:"expo.out"},.5);',
          'tl.fromTo("#t3",{opacity:0,letterSpacing:"0.6em",filter:"blur(10px)"},{opacity:.9,letterSpacing:"0.24em",filter:"blur(0px)",duration:1.1,ease:"expo.out"},.68);',
          f'grow("#ru",.8,.9);streak("#stk",.95,{R - 84 - 620},{R - 84 - 240},.9);',
          f'tl.to("#wv,#t1,#t2,#t3,#ru",{{opacity:0,filter:"blur(12px)",y:-8,duration:.45,ease:"power2.in",stagger:.04}},{dur - .75:.3f});',
          f'tl.to("#bk",{{opacity:0,duration:.5,ease:"power2.in"}},{dur - .7:.3f});']
    write(name, "".join(body), "\n".join(js), dur, alpha=True)
if __name__ == "__main__":
    build(); run("ash")
