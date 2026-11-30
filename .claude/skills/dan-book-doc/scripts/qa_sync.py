"""qa_sync.py: the finished master vs body.mp4 (the plan) every 5 s, both decoded from frame 0 (no seeking).
A large difference means the picture drifted (the v1 1:44 bug). Overlays/captions cause small differences only."""
import json, subprocess, sys, numpy as np
FF = "/Users/aktorking/.local/bin/ffmpeg"
M = sys.argv[1] if len(sys.argv) > 1 else "out/WHY YOUR MIND ALWAYS WANTS MORE (4K).mp4"
OFF = int(sys.argv[2]) if len(sys.argv) > 2 else 0          # frames before the body (v2 intro = 645)
S = json.load(open("shots.json"))
def grab(p, off=0):
    r = subprocess.run([FF, "-v", "error", "-hwaccel", "videotoolbox", "-i", p, "-vf", f"select='gte(n\\,{off})*not(mod(n-{off}\\,150))',scale=96:54,format=gray", "-vsync", "0", "-f", "rawvideo", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, 54, 96).astype(float)
a = grab("body.mp4"); b = grab(M, OFF); n = min(len(a), len(b)); print("samples", len(a), len(b))
bad = []
for i in range(n):
    # compare the top 70% of the frame (captions sit low), normalised correlation
    x = a[i, :38].ravel(); y = b[i, :38].ravel(); x = x - x.mean(); y = y - y.mean()
    c = float((x * y).sum() / (np.sqrt((x * x).sum() * (y * y).sum()) + 1e-6))
    t = i * 5
    if c < .55 and x.std() > 4: bad.append((t, round(c, 2), next(s["key"] for s in S if s["f0"] <= i * 150 < s["f1"])))
print("low-match points (t s, corr, planned shot):", bad if bad else "none")
