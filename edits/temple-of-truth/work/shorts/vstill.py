"""stills of vertical specs at one raw time: vstill.py clip t out.jpg  (tries pair sizes + singles)"""
import sys, os, json, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from vgeo import *
c, t, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
st = R.OFF[c]["start"] + t
b = subprocess.run([R.FF, "-v", "error", "-ss", f"{st:.3f}", "-i", R.X, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
eq = np.frombuffer(b, np.uint8).reshape(R.EH, R.EW, 3)
g = pair_geo(c, t - .5, t + .5); print({k: round(v, 1) for k, v in g.items() if isinstance(v, float)})
tiles = []
for lab, yaw, half, hroom in [("pairA", g["mid"], g["gap90"] / 2 + 15, 22), ("pairB", g["mid"], g["gap90"] / 2 + 22, 22), ("pairG", g["mid"], g["gap90"] / 2 + 18, 44),
                              ("dan", g["dan"], 34, 22), ("ash", g["ash"], 34, 22)]:
    hu = max(hu_for(half), 1.8); top = top_of(g["P"], g["FW"], hroom)
    img = R.remap(eq, 1080, 1920, ("level", hu, top - hu / 2), yaw, 0.0)
    cv2.putText(img, f"{lab} hu{hu:.2f}", (30, 1880), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 255), 4)
    for y_ in (288, 1215): cv2.line(img, (0, y_), (1080, y_), (0, 0, 255), 2)
    cv2.line(img, (888, 0), (888, 1920), (0, 0, 255), 2)
    tiles.append(cv2.resize(img, (432, 768)))
cv2.imwrite(out, np.hstack(tiles))
