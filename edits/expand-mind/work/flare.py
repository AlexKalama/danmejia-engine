"""flare.py : track the iPhone sun-ghost dot (a ~34 px yellow disk that sits on Luang Pi Peem's sleeve and drifts down as the sun rises)
once a second inside x 2150-2750, y 1150-1750 (4K) -> flare.json [[t, cx, cy, d] | [t, None...]]"""
import json, subprocess, numpy as np, cv2
FF = "/Users/aktorking/.local/bin/ffmpeg"; X0, Y0, CW, CH = 2150, 1150, 600, 600
p = subprocess.Popen([FF, "-v", "error", "-i", "../raw/IMG_4949.MOV", "-vf", f"fps=1,crop={CW}:{CH}:{X0}:{Y0}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
out = []; t = 0; prev = None
while True:
    b = p.stdout.read(CW * CH * 3)
    if len(b) < CW * CH * 3: break
    img = np.frombuffer(b, np.uint8).reshape(CH, CW, 3); hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 0] >= 22) & (hsv[..., 0] <= 34) & (hsv[..., 1] >= 55) & (hsv[..., 1] <= 150) & (hsv[..., 2] >= 205)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(m); best = None
    for i in range(1, n):
        a = st[i, 4]; w_, h_ = st[i, 2], st[i, 3]
        if 150 <= a <= 2500 and .6 < w_ / max(h_, 1) < 1.6:
            c = (cen[i][0] + X0, cen[i][1] + Y0); d = 0 if prev is None else np.hypot(c[0] - prev[0], c[1] - prev[1])
            if (prev is None or d < 80) and (best is None or a > best[2]): best = (c[0], c[1], a, max(w_, h_))
    if best: prev = best[:2]; out.append([t + .5, round(best[0]), round(best[1]), int(best[3])])
    else: out.append([t + .5, None, None, None])
    t += 1
json.dump(out, open("flare.json", "w"))
got = [r for r in out if r[1] is not None]
print(len(got), "/", len(out)); 
for r in out[::40]: print(r)
