"""Dynamic text (alpha, left third): THE BREATH IS / THAT + a thin-line anchor icon drawing in / Anchor (Bodoni-H yellow key)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0]); from ovl_dm import *
ANCHOR = ('<circle class="ln d" pathLength="1" cx="12" cy="4.2" r="2"/><path class="ln d" pathLength="1" d="M12 6.2V21.5"/>'
          '<path class="ln d" pathLength="1" d="M8.2 9.6h7.6"/>'
          '<path class="ln d" pathLength="1" d="M4.2 13.6c.3 4.4 3.6 7.9 7.8 7.9s7.5-3.5 7.8-7.9"/>'
          '<path class="ln d" pathLength="1" d="M2.6 15.4l1.6-1.8 1.9 1.5M21.4 15.4l-1.6-1.8-1.9 1.5"/>')
def build(name="anchor"):
    c = Cue(name); t = times(c, "the breath is that anchor")
    rows = [[("THE", "yu", 65, "w", t[0], 0), ("BREATH", "yu", 65, "w", t[1], 0), ("IS", "yu", 65, "w", t[2], 0)],
            [("THAT", "yu", 65, "w", t[3], 0)],
            [("Anchor", "bh", 118, "y", t[4], 1)]]
    R = row_tops(rows); y1, h1 = R[1]
    ix = 124 + tw("THAT", "yu", 65) + 26
    decor = (f'<svg class="a" id="anc" viewBox="0 0 24 24" style="left:{ix:.0f}px;top:{y1 - 16:.0f}px;width:{h1 + 26:.0f}px;height:{h1 + 26:.0f}px;stroke:{Y};'
             f'stroke-width:1.3;filter:drop-shadow(0 0 10px rgba(255,227,0,.55)) drop-shadow(0 2px 6px rgba(0,0,0,.6))">'
             f'<g style="stroke-dasharray:1 1">{ANCHOR}</g></svg>')
    dj = (f'tl.fromTo("#anc",{{opacity:0,y:-18,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.8,ease:"expo.out"}},{t[4] - .05:.3f});'
          f'draw("#anc .d",{t[4]:.3f},1.2);'
          f'tl.fromTo("#anc",{{rotation:-5,transformOrigin:"50% 15%"}},{{rotation:5,duration:1.6,ease:"sine.inOut",yoyo:true,repeat:2}},{t[4] + .9:.3f});'
          f'tl.to("#anc",{{opacity:0,filter:"blur(12px)",y:-12,duration:.45,ease:"power2.in"}},4.95);')
    kin_build(name, rows, 4.9, decor=decor, decor_js=dj)
if __name__ == "__main__":
    build(); run("anchor")
