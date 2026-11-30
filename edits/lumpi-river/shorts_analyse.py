"""Pass over the proxy for one Short: both heads (YuNet, from the vendored face tool) and mouth motion per person, used to label who speaks each caption phrase."""
import json, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, "/Users/aktorking/Downloads/danmejia-engine/vendor/ai-video-editor/plugins/ai-editor/skills/style-edit/scripts")
import face as FACE, shorts_slate as SL
FF = "/Users/aktorking/.local/bin/ffmpeg"; PW, PH = 1280, 720; sid = sys.argv[1]
segs, N = SL.plan(sid); CH = SL.chunks(segs); det = FACE.detector(PW, PH)
L = np.zeros(N); R = np.zeros(N); heads = {"L": [], "R": []}; cur = {"L": None, "R": None}
def mouth(b):
    x, y, w, h = b; return int(x + .15 * w), int(y + .58 * h), int(x + .85 * w), int(y + 1.02 * h)
for f0, n, pf, raw in CH:
    r = subprocess.Popen([FF, "-v", "error", "-ss", f"{pf/30:.4f}", "-i", "proxy2.mp4", "-frames:v", str(n), "-vf", f"scale={PW}:{PH}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE); prev = None
    for i in range(n):
        b = r.stdout.read(PW * PH * 3)
        if len(b) < PW * PH * 3: break
        img = np.frombuffer(b, np.uint8).reshape(PH, PW, 3)
        if i % 5 == 0 or cur["L"] is None or cur["R"] is None:
            _, fs = det.detect(img)
            for q in (fs if fs is not None else []):
                x, y, w, h = [float(v) for v in q[:4]]
                if w < 34 or y > PH * .75: continue
                s = "L" if x + w / 2 < PW * .52 else "R"; cur[s] = (x, y, w, h); heads[s].append((f0 + i, (x + w / 2) / PW, y / PH, w / PW, h / PH))
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
        if prev is not None:
            for s, arr in (("L", L), ("R", R)):
                if cur[s] is None: continue
                x0, y0, x1, y1 = mouth(cur[s]); d = np.abs(g[y0:y1, x0:x1] - prev[y0:y1, x0:x1]); ch = np.abs(g[max(y0 - 40, 0):y0 - 8, x0:x1] - prev[max(y0 - 40, 0):y0 - 8, x0:x1]); arr[f0 + i] = max(d.mean() - .75 * ch.mean(), 0)
        prev = g
    r.kill()
PHS = SL.phrases(sid); mL, mR = np.median(L[L > 0]) + 1e-3, np.median(R[R > 0]) + 1e-3; lab = []
for p in PHS:
    a, b = int(p["a"] * 30), max(int(p["b"] * 30), int(p["a"] * 30) + 2); l = L[a:b].mean() / mL; r = R[a:b].mean() / mR; lab.append(dict(a=p["a"], b=p["b"], sp="dan" if l > r else "lp", l=round(float(l), 2), r=round(float(r), 2), t=p["plain"]))
json.dump(dict(heads=heads, lab=lab), open(f"shorts/{sid}_analysis.json", "w"))
print(sid, "done", len(heads["L"]), len(heads["R"]))
