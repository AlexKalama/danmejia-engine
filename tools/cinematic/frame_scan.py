"""Scans EVERY frame of a render. Sampling misses these: a stock clip once carried two baked-in 'Media Offline' frames. Reports the dark-red slate and any one- or two-frame flash that is unlike both its neighbours."""
import subprocess, sys
import numpy as np
FF = "/Users/aktorking/.local/bin/ffmpeg"; W, H = 320, 180
r = subprocess.Popen([FF, "-v", "error", "-i", sys.argv[1], "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
F = []; off = []; k = 0
while True:
    b = r.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    a = np.frombuffer(b, np.uint8).reshape(H, W, 3); F.append(a[::3, ::3].astype(np.float32).mean(axis=2))
    x = a.astype(int); red = ((x[..., 0] > 190) & (x[..., 1] < 75) & (x[..., 2] < 95)).mean() * 100; wash = ((x[..., 0] > 25) & (x[..., 0] < 95) & (x[..., 1] < 28) & (x[..., 2] < 28)).mean() * 100   # the slate is bright red text on a flat dark-red field
    if red > .7 and wash > 50: off.append(round(k / 30, 2))
    k += 1
F = np.array(F); flash = []
for i in range(1, len(F) - 2):
    near = np.abs(F[i - 1] - F[i + 1]).mean(); near2 = np.abs(F[i - 1] - F[i + 2]).mean(); d = np.abs(F[i] - F[i - 1]).mean()
    if d > 24 and min(near, near2) < 6: flash.append(round(i / 30, 2))
print("frames", k, "OFFLINE", len(off), off[:20]); print("flashes", len(flash), flash[:40])
