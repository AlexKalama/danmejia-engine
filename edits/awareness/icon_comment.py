"""Keynote-style beat for the 3D comment icon (same recipe as the Great Wall Shorts): background dims + vignette, warm glow,
icon springs in with a small tilt settle, one light sweep, slow float, soft exit.  Writes icon_comment.mov (1920x1080 RGBA, 30 fps)
that assemble.py overlays at ICON_T0 (body time)."""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

W, H, FPS = 1920, 1080, 30
T0, T1 = 861.70, 864.45            # body time window of the whole beat (dim in .. dim out)
A, B = 862.00, 864.15              # icon visible from A to B ("put it in your comments" .. before "subscribe")
CX, CY, SIZE = 1540, 365, 430      # right of Dan, above the caption line
FF = "/Users/aktorking/.local/bin/ffmpeg"

ic = Image.open("assets3d/comment.png").convert("RGBA"); ic = ic.crop(ic.getbbox()); s = SIZE / max(ic.size); ic = ic.resize((round(ic.width * s), round(ic.height * s)), Image.LANCZOS)
pad = 120; base = Image.new("RGBA", (ic.width + 2 * pad, ic.height + 2 * pad), (0, 0, 0, 0)); base.paste(ic, (pad, pad))

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = np.clip((np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) - 0.55) / 0.9, 0, 1) ** 1.6   # 0 centre .. 1 corners
gd = np.hypot(xx - CX, yy - CY)
glow_shape = np.clip(1 - gd / 470, 0, 1) ** 2.2

def u8(c):
    c = c.copy(); c[..., 3] *= 255; return c.clip(0, 255).astype(np.uint8)

def smooth(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def spring(t, d=0.55):   # 0 -> 1 with ~9 % overshoot
    if t <= 0: return 0.0
    if t >= d: return 1.0
    x = t / d; return 1 - math.exp(-6.0 * x) * math.cos(9.0 * x)

n = round((T1 - T0) * FPS)
p = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "icon_comment.mov"], stdin=subprocess.PIPE)
for k in range(n):
    t = T0 + k / FPS
    dim = smooth((t - T0) / 0.5) * (1 - smooth((t - (T1 - 0.5)) / 0.5))          # 0..1..0
    sc = spring(t - A) * (1 - 0.12 * smooth((t - (B - 0.3)) / 0.3))
    al = smooth((t - A) / 0.14) * (1 - smooth((t - (B - 0.3)) / 0.3))
    rot = -11 * (1 - spring(t - A, 0.7)) + 1.6 * math.sin((t - A) * 1.7)
    fl = 7 * math.sin((t - A) * 2.1)
    # layers (float32 premultiplied-free RGBA compose by hand)
    canvas = np.zeros((H, W, 4), np.float32)
    a_dim = (0.22 * dim + 0.30 * dim * vig)
    canvas[..., 3] = a_dim                                                         # black dim + vignette
    g = glow_shape * 0.80 * smooth((t - A - 0.05) / 0.5) * (1 - smooth((t - (B - 0.4)) / 0.4)) * (0.92 + 0.08 * math.sin((t - A) * 3))
    ga = np.clip(g, 0, 1)
    col = np.array([255, 232, 120], np.float32)
    ca = canvas[..., 3]; out_a = ga + ca * (1 - ga)
    canvas[..., :3] = (col * ga[..., None]) / np.maximum(out_a, 1e-6)[..., None] * (ga[..., None] > 0)
    canvas[..., 3] = out_a
    if sc > 0.01 and al > 0.01:
        im = base.resize((max(2, round(base.width * sc)), max(2, round(base.height * sc))), Image.BICUBIC).rotate(rot, resample=Image.BICUBIC, expand=True)
        # soft drop shadow
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.split()[-1].point(lambda v: int(v * 0.55))); sh = sh.filter(ImageFilter.GaussianBlur(26))
        # light sweep once (0.45 s after the spring), clipped to the icon silhouette
        sw = (t - (A + 0.55)) / 0.55
        if 0 <= sw <= 1:
            sheen = np.zeros((im.height, im.width), np.float32); xs = np.arange(im.width, dtype=np.float32)
            line = np.clip(1 - np.abs((xs - (-0.2 + 1.4 * sw) * im.width) / (0.14 * im.width)), 0, 1)
            sheen[:] = line[None, :] * 0.75
            arr = np.asarray(im).astype(np.float32); m = arr[..., 3:4] / 255
            arr[..., :3] = arr[..., :3] + (255 - arr[..., :3]) * sheen[..., None] * m
            im = Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGBA")
        ox = round(CX - im.width / 2); oy = round(CY - im.height / 2 + fl)
        layer = Image.fromarray(u8(canvas), "RGBA")
        sh2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh2.paste(sh, (ox, oy + 34), sh)
        ia = im.split()[-1].point(lambda v: int(v * al)); im.putalpha(ia)
        ic2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ic2.paste(im, (ox, oy), im)
        sh2.putalpha(sh2.split()[-1].point(lambda v: int(v * al)))
        layer = Image.alpha_composite(Image.alpha_composite(layer, sh2), ic2)
        frame = np.asarray(layer)
    else:
        frame = u8(canvas)
    p.stdin.write(frame.tobytes())
p.stdin.close(); p.wait(); print("icon_comment.mov", n, "frames", T0, "->", T1)
