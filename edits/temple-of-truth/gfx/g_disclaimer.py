"""Calm 'not medical advice' notice (alpha, top-left): thin yellow circled i draws in, NOT MEDICAL ADVICE (Archivo, white)
and TALK TO YOUR DOCTOR (tracked yellow) fade in over 0.6 s with a soft de-blur, hold, fade out. Deliberately quiet."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from ovl_dm import *
INFO = ('<circle class="ln d" pathLength="1" cx="12" cy="12" r="9.5"/><path class="ln d" pathLength="1" d="M12 10.8v6"/>'
        '<path class="ln d" pathLength="1" d="M12 7.3v.25"/>')
def build(name="disclaimer"):
    dur = Cue(name).dur
    X, Y0 = 110, 96
    body = [f'<div class="a" id="bk" style="left:30px;top:36px;width:760px;height:190px;'
            f'background:radial-gradient(ellipse at 30% 48%,rgba(0,0,0,.55),rgba(0,0,0,.25) 48%,rgba(0,0,0,0) 72%);opacity:0"></div>',
            f'<svg class="a" id="ic" viewBox="0 0 24 24" style="left:{X}px;top:{Y0 + 4}px;width:46px;height:46px;stroke:{Y};stroke-width:1.4;'
            f'filter:drop-shadow(0 0 8px rgba(255,227,0,.45))"><g style="stroke-dasharray:1 1">{INFO}</g></svg>',
            f'<div class="a ar w sh" id="t1" style="left:{X + 70}px;top:{Y0}px;font-size:30px;white-space:nowrap">NOT MEDICAL ADVICE</div>',
            f'<div class="a mm y sh" id="t2" style="left:{X + 72}px;top:{Y0 + 40}px;font-size:19px;white-space:nowrap">TALK TO YOUR DOCTOR</div>',
            f'<div class="rule" id="ru" style="left:{X + 72}px;top:{Y0 + 74}px;width:240px;height:1.5px;opacity:.7;transform-origin:left"></div>']
    js = ['tl.fromTo("#bk",{opacity:0},{opacity:1,duration:.6,ease:"power2.out"},.2);',
          'tl.fromTo("#ic",{opacity:0},{opacity:1,duration:.6,ease:"power2.out"},.2);draw("#ic .d",.2,1.1);',
          'tl.fromTo("#t1",{opacity:0,y:8,filter:"blur(8px)"},{opacity:1,y:0,filter:"blur(0px)",duration:.6,ease:"power2.out"},.3);',
          'tl.fromTo("#t2",{opacity:0,letterSpacing:"0.36em",filter:"blur(6px)"},{opacity:1,letterSpacing:"0.24em",filter:"blur(0px)",duration:.9,ease:"power2.out"},.45);',
          'grow("#ru",.6,1.0);',
          f'tl.to("#ic,#t1,#t2,#ru",{{opacity:0,filter:"blur(10px)",duration:.6,ease:"power2.in",stagger:.03}},{dur - .8:.3f});',
          f'tl.to("#bk",{{opacity:0,duration:.6,ease:"power2.in"}},{dur - .75:.3f});']
    write(name, "".join(body), "\n".join(js), dur, alpha=True)
if __name__ == "__main__":
    build(); run("disclaimer")
