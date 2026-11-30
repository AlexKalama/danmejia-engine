"""usage: python tools/remap_cut.py edits/great-wall-N old_cut.json   (after build_cut.py wrote the new cut.json + cut_wide.mkv)
Maps every hard-coded cut-timeline time to the new cut through SOURCE time (t_src = old.a + (t - old.t0); t_new = new.t0 + t_src - new.a) and re-snaps his baked B-roll
edges (reframe.py WIN entries of mode card/ext, or stock east/west) to the true scene-cut frames of the new cut_wide.mkv. Rewrites: reframe.py WIN, make_dyn.py BROLL / ICONS,
assemble_final.py cuts. Other files (zoom beats etc.) read beats.json / ICONS: regenerate them after."""
import json, re, sys, cv2, numpy as np
from pathlib import Path
d = Path(sys.argv[1]); old = json.load(open(sys.argv[2]))["spans"]; new = json.load(open(d / "cut.json"))["spans"]
def MAP(t):
    k = max(i for i, s in enumerate(old) if s["t0"] <= t + 1e-9); src = old[k]["a"] + (t - old[k]["t0"])
    # the same source instant in the new cut (find the new span that contains it)
    for s in new:
        if s["a"] - 1e-6 <= src <= s["b"] + 1e-6: return s["t0"] + src - s["a"]
    j = min(range(len(new)), key=lambda i: min(abs(new[i]["a"] - src), abs(new[i]["b"] - src))); s = new[j]
    return s["t0"] + (0 if src < s["a"] else s["b"] - s["a"])
cap = cv2.VideoCapture(str(d / "cut_wide.mkv")); prev = None; D = []
while True:
    ok, f = cap.read()
    if not ok: break
    g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (192, 108)).astype(float)
    if prev is not None: D.append(np.abs(g - prev).mean())
    prev = g
SPK = [(i + 1) / 30 for i, v in enumerate(D) if v > 25]
def snap(t):
    m = MAP(t); b = min(SPK, key=lambda x: abs(x - m)); return round(b, 3) if abs(b - m) < 0.35 else round(m, 3)
src = (d / "reframe.py").read_text(); mm = re.search(r"^WIN = \[.*?\n(?=WINF)", src, re.S | re.M)
WIN = eval(mm.group(0).split("=", 1)[1], {"CARD": lambda r: ("card", r)}); nw = []
for a, b, m in WIN:
    baked = m[0] in ("card", "ext") or (m[0] == "stock" and m[1] in ("east", "west", "girl", "globe", "hour", "hourglass"))
    f = snap if baked else (lambda t: round(MAP(t), 3)); nw.append((0 if a == 0 else f(a), f(b), m))
(d / "reframe.py").write_text(src.replace(mm.group(0), "WIN = " + repr(nw) + "\n")); print("WIN", nw)
md = (d / "make_dyn.py").read_text(); bm = re.search(r"^BROLL = \[.*\]$", md, re.M)
if bm: md = md.replace(bm.group(0), "BROLL = " + repr([(a, b) for a, b, _ in nw]))
im = re.search(r"^ICONS = (\[.*\])", md, re.M)
if im:
    ic = eval(im.group(1), {}); ic2 = [tuple(list(i[:1]) + [round(MAP(i[1]), 2), round(MAP(i[2]), 2)] + list(i[3:])) for i in ic]; md = md.replace(im.group(0), "ICONS = " + repr(ic2))
(d / "make_dyn.py").write_text(md)
asm = (d / "assemble_final.py").read_text(); cm = re.search(r"^cuts = \[.*?\]\n", asm, re.S | re.M)
if cm: asm = asm.replace(cm.group(0), "cuts = " + repr([(round(MAP(t), 2), k, n) for t, k, n in eval(cm.group(0).split("=", 1)[1])]) + "\n"); (d / "assemble_final.py").write_text(asm)
print("remapped; spikes", [round(x, 2) for x in SPK][:40])
