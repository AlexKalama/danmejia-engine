#!/usr/bin/env -S python3 -W ignore
"""Saffron-pixel outfit score: share of pixels in the monk-robe orange band, mean over 8 frames.
   python3 outfit.py <video>  -> prints score (>= 0.08 = monk). Needs ffmpeg + Pillow."""
import subprocess, sys, colorsys
from PIL import Image
import io
v = sys.argv[1]
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v]).decode().strip() or 1)
scores = []
for k in range(8):
    t = dur * (k + 0.5) / 8
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", v, "-frames:v", "1", "-vf", "scale=96:-2", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    if not png: continue
    im = Image.open(io.BytesIO(png)).convert("RGB")
    px = list(im.convert("RGB").tobytes()); px = list(zip(px[0::3], px[1::3], px[2::3])); n = 0
    for r, g, b in px:
        h, s, val = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if 0.04 <= h <= 0.11 and s >= 0.6 and val >= 0.45: n += 1
    scores.append(n / len(px))
print(round(sum(scores) / max(1, len(scores)), 3))
