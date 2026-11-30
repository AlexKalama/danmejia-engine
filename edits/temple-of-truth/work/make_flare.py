"""r3 (Dan 2026-11-25): branded switch transition - a fast anamorphic light streak (white core, #FFE300 glow) sweeps across,
a warm bloom peaks ON the cut frame (hides the cut), an amber light-leak edge breathes in and out. 18 frames, cut at frame 9.
-> full/fx/flare_lr.mov and flare_rl.mov (ProRes 4444 with alpha, 3840x2160)."""
import numpy as np, cv2, subprocess, os, proj
W, H, N, C = 3840, 2160, 18, 9
w, h = W // 4, H // 4                           # draw at quarter size (all soft light), upscale
xs = np.arange(w, dtype=np.float32)[None, :]; ys = np.arange(h, dtype=np.float32)[:, None]
Y = np.array([0, 227, 255], np.float32) / 255; WH = np.ones(3, np.float32); AMB = np.array([40, 150, 255], np.float32) / 255
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def frame(f, rev):
    u = ease(f / (N - 1)); cx = (-0.25 + 1.5 * u) * w; cy = 0.47 * h
    if rev: cx = w - cx
    env = float(np.exp(-((f - C) / 2.4) ** 2))
    dx = (xs - cx); dy = (ys - cy)
    core = np.exp(-(dy / 3.2) ** 2) * np.exp(-(dx / (0.55 * w)) ** 2)            # thin white line
    glow = np.exp(-(dy / 16) ** 2) * np.exp(-(dx / (0.42 * w)) ** 2)              # yellow anamorphic glow
    bloom = np.exp(-(dx ** 2 + (dy * 1.6) ** 2) / (2 * (0.30 * w) ** 2))          # warm bloom around the head of the streak
    side = (xs / w) if not rev else (1 - xs / w); leak = np.clip(1 - side * 1.6, 0, 1) ** 2   # light-leak from the entry edge
    L = (core[..., None] * WH * 1.4 * (0.4 + env) + glow[..., None] * Y * 0.9 * (0.35 + env)
         + bloom[..., None] * (0.55 * WH + 0.45 * Y) * 0.95 * env + leak[..., None] * AMB * 0.45 * env)
    a = np.clip(L.max(-1), 0, 1); col = np.clip(L / np.maximum(a[..., None], 1e-4), 0, 1)
    img = np.dstack([col * 255, a[..., None] * 255]).astype(np.float32)
    return cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 255).astype(np.uint8)
for rev, name in ((False, "flare_lr"), (True, "flare_rl")):
    out = f"full/fx/{name}.mov"
    p = subprocess.Popen([proj.ffmpeg, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                          "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", out], stdin=subprocess.PIPE)
    for f in range(N): p.stdin.write(frame(f, rev).tobytes())
    p.stdin.close(); p.wait(); print(out, os.path.getsize(out) // 1024, "KB")
