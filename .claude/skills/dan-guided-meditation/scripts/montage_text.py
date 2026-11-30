"""Hook-montage text in the APPROVED non-monk Shorts style (YU-Helvetica Bold white line, Bodoni-H bold italic / Bodoni 72 book italic yellow emphasis,
tight tracking, soft shadow, no glitch entrances), 1920x1080. Times are montage times (0 = first frame of the video)."""
import json, re
from PIL import ImageFont
FONTS = "dyn_montage/fonts"
_yu = ImageFont.truetype(FONTS + "/YUHelveticaBold.ttf", 200); _bh = ImageFont.truetype(FONTS + "/BodoniHBoldItalic.ttf", 200); _bm = ImageFont.truetype(FONTS + "/Bodoni72BookItalic.ttf", 200)
SM, EH, EI = 104, 176, 176; SM_TR, EH_TR, EI_TR = -.075, -.09, -.03
UNITS = json.load(open("montage_units.json"))      # [{first, emph, t0, te, t1, fam, in_w, in_e}]
import os
# edits/great-wall (make_dyn.py) no longer exists; the skill ships the CSS inside the approved montage page (assets/dyn_montage/index.html)
_GW = "../great-wall/make_dyn.py"; _SK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets/dyn_montage/index.html")
CSS = (open(_GW).read().split('CSS = """')[1].split('"""')[0] if os.path.exists(_GW) else
       open(os.environ.get("DAN_MONTAGE_CSS_HTML", _SK if os.path.exists(_SK) else "assets/dyn_montage/index.html")).read().split("<style>")[1].split("</style>")[0])
CSS = CSS.replace("width:1080px;height:1920px", "width:1920px;height:1080px").replace(".sm{font-size:76px;letter-spacing:-.075em;height:76px;line-height:76px}", f".sm{{font-size:{SM}px;letter-spacing:{SM_TR}em;height:{SM}px;line-height:{SM}px}}")
SHW_W = "0px 3px 8px rgba(0,0,0,.55),0px 0px 2px rgba(0,0,0,.35)"; SHW_Y = "3px 4px 0px rgba(30,28,0,.9),0px 0px 12px rgba(0,0,0,.6)"
def in_js(tid, var, t, d):
    x = f"#{tid}x"
    if var == "rise": return f'tl.fromTo("{x}",{{opacity:0,y:40}},{{opacity:1,y:0,duration:{d:.2f},ease:"expo.out"}},{t:.3f});'
    if var == "blur": return f'tl.fromTo("{x}",{{opacity:0,filter:"blur(16px)",scale:1.05}},{{opacity:1,filter:"blur(0px)",scale:1,duration:{d:.2f},ease:"expo.out"}},{t:.3f});'
    if var == "softrise": return f'tl.fromTo("{x}",{{opacity:0,y:30,filter:"blur(12px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{d:.2f},ease:"expo.out"}},{t:.3f});'
    raise ValueError(var)
body, js = [], []; DUR = max(u["t1"] for u in UNITS) + 0.2
for k, u in enumerate(UNITS):
    lines = []; n = 0
    first = u["first"][0].upper() + u["first"][1:]
    lines.append(f'<div class="ln sm rel" id="u{k}a"><span class="tx" id="u{k}ax">{first}</span></div>')
    js.append(f'tl.set("#u{k}ax",{{opacity:0}},0);' + in_js(f"u{k}a", u["in_w"], u["t0"] + 0.04, 0.28))
    emph = u["emph"][0].upper() + u["emph"][1:]; fam = u["fam"]; fnt = _bh if fam == "eh" else _bm; size = EH if fam == "eh" else EI
    tr_ = EH_TR if fam == "eh" else EI_TR
    while fnt.getlength(emph) / 200 * size + len(emph) * tr_ * size > 1500 and size > 90: size -= 4
    lines.append(f'<div class="ln em {fam}" id="u{k}b" style="font-size:{size}px;line-height:{size}px;height:{size}px;"><span class="rw"><span class="tx" id="u{k}bx">{emph}</span></span></div>')
    js.append(f'tl.set("#u{k}bx",{{opacity:0}},0);' + in_js(f"u{k}b", u["in_e"], u["te"], 0.34))
    body.append(f'<div class="clip" data-start="{u["t0"]:.3f}" data-duration="{u["t1"]-u["t0"]+0.1:.3f}" data-track-index="1"><div class="blk" id="b{k}" style="top:{u.get("top", 620)}px">{"".join(lines)}</div></div>')
    js.append(f'tl.to("#b{k}",{{opacity:0,filter:"blur(14px)",duration:0.2,ease:"power2.in"}},{u["t1"]-0.22:.3f});')
html = f"""<!doctype html><html><head><meta charset="UTF-8"/><meta name="viewport" content="width=1920, height=1080"/><title>montage</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-width="1920" data-height="1080" data-duration="{DUR:.3f}">
{"".join(body)}
</div><script>window.__timelines=window.__timelines||{{}};
const tl=gsap.timeline({{paused:true}});
{chr(10).join(js)}
window.__timelines["main"]=tl;</script></body></html>"""
open("dyn_montage/index.html", "w").write(html); print("ok", DUR)
