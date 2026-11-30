"""Location stamp (alpha, top-left, over the opening two-shot): pin draws in, SANCTUARY OF TRUTH letters in, PATTAYA · THAILAND
tracks out, a yellow rule grows with a streak; soft shadow so it reads on the bright temple."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from gx8 import *
PIN = ('<path class="ln d" pathLength="1" d="M12 21.5s-6.5-6.1-6.5-11.2a6.5 6.5 0 0 1 13 0c0 5.1-6.5 11.2-6.5 11.2z"/>'
       '<circle class="ln d" pathLength="1" cx="12" cy="10.2" r="2.4"/>')
def build(name="place"):
    dur = Cue(name).dur
    X, Y0 = 110, 92
    body = [f'<div class="a" id="bk" style="left:40px;top:40px;width:760px;height:190px;border-radius:24px;'
            f'background:radial-gradient(ellipse at 30% 50%,rgba(0,0,0,.55),rgba(0,0,0,0) 70%);opacity:0"></div>',
            f'<svg class="a" id="pin" viewBox="0 0 24 24" style="left:{X}px;top:{Y0 + 4}px;width:64px;height:64px;stroke:{Y};stroke-width:1.7;'
            f'filter:drop-shadow(0 0 10px rgba(255,227,0,.6))"><g style="stroke-dasharray:1 1">{PIN}</g></svg>',
            f'<div class="a ar w sh" id="t1" style="left:{X + 84}px;top:{Y0}px;font-size:50px;white-space:nowrap">{spans("SANCTUARY OF TRUTH")}</div>',
            f'<div class="a mm y sh" id="t2" style="left:{X + 88}px;top:{Y0 + 62}px;font-size:21px;white-space:nowrap">PATTAYA &middot; THAILAND</div>',
            f'<div class="rule" id="ru" style="left:{X + 86}px;top:{Y0 + 100}px;width:420px;transform-origin:left;box-shadow:0 0 12px rgba(255,227,0,.5)"></div>',
            f'<div class="streak" id="stk" style="left:0;top:{Y0 + 98}px;width:260px;height:4px"></div>']
    js = [f'fadeIn("#bk",0,.5);', f'draw("#pin .d",.05,.9);tl.fromTo("#pin",{{opacity:0,y:-18,scale:.7}},{{opacity:1,y:0,scale:1,duration:.7,ease:"back.out(2.2)"}},.05);',
          f'letters("#t1 span",.25,.03,.7);',
          f'tl.fromTo("#t2",{{opacity:0,letterSpacing:"0.6em",filter:"blur(10px)"}},{{opacity:1,letterSpacing:"0.24em",filter:"blur(0px)",duration:1.1,ease:"expo.out"}},.55);',
          f'grow("#ru",.6,.9);streak("#stk",.75,{X},{X + 520},.9);',
          f'tl.to("#pin,#t1,#t2,#ru,#bk",{{opacity:0,filter:"blur(12px)",y:-8,duration:.45,ease:"power2.in",stagger:.04}},{dur - .6:.3f});']
    write(name, "".join(body), "\n".join(js), dur, alpha=True)

if __name__ == "__main__":
    build(); render("place"); print(stills("place"))
