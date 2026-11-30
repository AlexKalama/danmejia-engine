"""Dynamic text (alpha, left third): ANXIETY IS / Arising (Bodoni-H yellow key) on its words, with a soft yellow light that rises
behind the key word and a streak climbing the margin rule."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from ovl_dm import *
def build(name="arising"):
    c = Cue(name); t = times(c, "anxiety is arising")
    rows = [[("ANXIETY", "yu", 90, "w", t[0], 0), ("IS", "yu", 90, "w", t[1], 0)],
            [("Arising", "bh", 118, "y", t[2], 1)]]
    R = row_tops(rows); ky, kh = R[1]; top = R[0][0]; bot = ky + kh
    decor = (f'<div class="a" id="rise" style="left:40px;top:{ky - 120:.0f}px;width:640px;height:{kh + 240:.0f}px;opacity:0;'
             f'background:radial-gradient(closest-side,rgba(255,227,0,.2),rgba(255,227,0,.06) 55%,rgba(255,227,0,0))"></div>'
             f'<div class="a" id="vs" style="left:94px;top:{top:.0f}px;width:6px;height:140px;border-radius:3px;opacity:0;'
             f'background:linear-gradient(rgba(255,255,255,0),#fff 35%,{Y} 60%,rgba(255,227,0,0));filter:blur(1px);box-shadow:0 0 22px 6px rgba(255,227,0,.5)"></div>')
    dj = (f'tl.fromTo("#rise",{{opacity:0,y:120,scaleY:.6}},{{opacity:1,y:-10,scaleY:1,duration:1.4,ease:"expo.out"}},{t[2] - .1:.3f});'
          f'tl.to("#rise",{{y:-60,duration:1.6,ease:"sine.inOut"}},{t[2] + 1.0:.3f});'
          f'tl.fromTo("#vs",{{opacity:0,y:{bot - top - 60:.0f}}},{{opacity:1,y:-60,duration:.9,ease:"power2.inOut"}},{t[2] - .15:.3f});'
          f'tl.to("#vs",{{opacity:0,duration:.35,ease:"power2.out"}},{t[2] + .75:.3f});'
          f'tl.fromTo("#t1_0",{{y:70}},{{y:0,duration:1.1,ease:"expo.out"}},{t[2] - .05:.3f});'
          f'tl.to("#rise",{{opacity:0,duration:.45,ease:"power2.in"}},3.3);')
    kin_build(name, rows, 3.3, decor=decor, decor_js=dj)
if __name__ == "__main__":
    build(); run("arising")
