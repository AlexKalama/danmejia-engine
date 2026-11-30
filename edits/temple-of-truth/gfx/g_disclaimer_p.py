"""Calm 'not medical advice' notice, 9:16 portrait port (alpha, centred in the top band of the Short: final x 192-888, y 300-560).
Same quiet beats and timing as g_disclaimer.py: thin yellow circled i draws in, NOT MEDICAL ADVICE (Archivo, white) and
TALK TO YOUR DOCTOR (tracked yellow) fade in with a soft de-blur, a short yellow rule grows from the centre, hold, fade out.
Stacked and centred on x 540 (layout x 476) instead of the 16:9 top-left row."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from ovl_dm_p import *
from g_disclaimer import INFO


def build(name="disclaimer", cy=456):
    dur = Cue(name).dur
    IC, T1, T2 = 52, 48, 26
    H = IC + 16 + T1 * .9 + 16 + T2 + 18 + 2
    top = cy - H / 2; bot = top + H
    w1 = tw("NOT MEDICAL ADVICE", "ar", T1)
    print(f"{name}_p layout y {top:.0f}-{bot:.0f} -> final {fy(top):.0f}-{fy(bot):.0f}; title width {w1:.0f} -> final {w1 * .8447:.0f}", flush=True)
    y1 = top + IC + 16; y2 = y1 + T1 * .9 + 16; yr = y2 + T2 + 18
    body = [backing(max(top - 30, BY0), bot + 30, a=.6),
            f'<svg class="a" id="ic" viewBox="0 0 24 24" style="left:{CX - IC / 2:.0f}px;top:{top:.0f}px;width:{IC}px;height:{IC}px;stroke:{Y};stroke-width:1.4;'
            f'filter:drop-shadow(0 0 8px rgba(255,227,0,.45)) drop-shadow(0 2px 6px rgba(0,0,0,.6))"><g style="stroke-dasharray:1 1">{INFO}</g></svg>',
            f'<div class="a ar w sh" id="t1" style="left:{BX0}px;width:{BX1 - BX0}px;top:{y1:.0f}px;font-size:{T1}px;text-align:center;white-space:nowrap">NOT MEDICAL ADVICE</div>',
            f'<div class="a mm y sh" id="t2" style="left:{BX0}px;width:{BX1 - BX0}px;top:{y2:.0f}px;font-size:{T2}px;line-height:1;text-align:center;white-space:nowrap;'
            f'padding-left:.24em;box-sizing:border-box">TALK TO YOUR DOCTOR</div>',
            f'<div class="rule" id="ru" style="left:{CX - 130}px;top:{yr:.0f}px;width:260px;height:2px;opacity:.75;transform-origin:center;'
            f'box-shadow:0 0 10px rgba(255,227,0,.45)"></div>']
    js = ['tl.fromTo("#bk",{opacity:0},{opacity:1,duration:.6,ease:"power2.out"},.2);',
          'tl.fromTo("#ic",{opacity:0},{opacity:1,duration:.6,ease:"power2.out"},.2);draw("#ic .d",.2,1.1);',
          'tl.fromTo("#t1",{opacity:0,y:8,filter:"blur(8px)"},{opacity:1,y:0,filter:"blur(0px)",duration:.6,ease:"power2.out"},.3);',
          'tl.fromTo("#t2",{opacity:0,letterSpacing:"0.36em",paddingLeft:"0.36em",filter:"blur(6px)"},'
          '{opacity:1,letterSpacing:"0.24em",paddingLeft:"0.24em",filter:"blur(0px)",duration:.9,ease:"power2.out"},.45);',
          'grow("#ru",.6,1.0);',
          f'tl.to("#ic,#t1,#t2,#ru",{{opacity:0,filter:"blur(10px)",duration:.6,ease:"power2.in",stagger:.03}},{dur - .8:.3f});',
          f'tl.to("#bk",{{opacity:0,duration:.6,ease:"power2.in"}},{dur - .75:.3f});']
    write(f"{name}_p", "".join(body), "\n".join(js), dur, alpha=True)


if __name__ == "__main__":
    build(); run("disclaimer_p")
