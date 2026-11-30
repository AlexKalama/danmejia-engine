"""Closing hero line (alpha, left third): THE BREATH / IS THE / Key. (big Bodoni-H yellow, glow bloom, two sheen sweeps, rule + streak)
then IT IS THE CENTER FOCUS. smaller, each word on its spoken time; holds through '...change your life', out before 'today'."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from ovl_dm import *
def build(name="breathkey"):
    c = Cue(name); t = times(c, "the breath is the key"); u = times(c, "it is the center focus")
    mt = {3: 34}
    rows = [[("THE", "yu", 78, "w", t[0], 0), ("BREATH", "yu", 78, "w", t[1], 0)],
            [("IS", "yu", 78, "w", t[2], 0), ("THE", "yu", 78, "w", t[3], 0)],
            [("Key.", "bh", 190, "y", t[4], 1)],
            [("IT", "yu", 39, "w", u[0], 0), ("IS", "yu", 39, "w", u[1], 0), ("THE", "yu", 39, "w", u[2], 0),
             ("CENTER", "yu", 39, "y", u[3], 0), ("FOCUS.", "yu", 39, "y", u[4], 0)]]
    R = row_tops(rows, mt=mt); ky, kh = R[2]; ry = ky + kh + 16
    decor = (f'<div class="glow" id="hg" style="left:-240px;top:{ky - 300:.0f}px;width:800px;height:{kh + 600:.0f}px;opacity:0"></div>'
             f'<div class="rule" id="kr" style="left:124px;top:{ry:.0f}px;width:380px;transform-origin:left;box-shadow:0 0 14px rgba(255,227,0,.6)"></div>'
             f'<div class="streak" id="ks" style="left:0;top:{ry - 2:.0f}px;width:220px;height:4px"></div>')
    dj = (f'tl.fromTo("#hg",{{opacity:0,scale:.6}},{{opacity:.85,scale:1,duration:1.2,ease:"expo.out"}},{t[4] - .1:.3f});'
          f'tl.to("#hg",{{opacity:.5,scale:1.06,duration:2.4,ease:"sine.inOut",yoyo:true,repeat:1}},{t[4] + 1.1:.3f});'
          f'grow("#kr",{t[4] + .2:.3f},.9);streak("#ks",{t[4] + .3:.3f},100,560,.9);'
          f'sheen("#t2_0 .shn",{u[3] + .9:.3f},1.3);'
          f'tl.to("#hg,#kr",{{opacity:0,filter:"blur(10px)",duration:.5,ease:"power2.in"}},8.35);')
    kin_build(name, rows, 8.3, decor=decor, decor_js=dj, mt=mt)
if __name__ == "__main__":
    build(); run("breathkey")
