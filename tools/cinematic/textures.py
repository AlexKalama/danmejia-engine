"""Print-shop textures for the motion graphics: inked yellow / black / off-white paper, ink-breakup mask, film-edge marks, halftone stills. All procedural, so nothing looks like a flat fill."""
import numpy as np, cv2, subprocess, os
from PIL import Image, ImageDraw, ImageFont
os.makedirs("mg/tex", exist_ok=True)
W, H = 1920, 1080; rng = np.random.default_rng(7)
def noise(sig, w=W, h=H):
    n = rng.normal(0, 1, (h, w)).astype(np.float32); n = cv2.GaussianBlur(n, (0, 0), sig) if sig > 0 else n
    return (n - n.mean()) / (n.std() + 1e-6)
fibre = cv2.blur(rng.normal(0, 1, (H, W)).astype(np.float32), (41, 1)); fibre = (fibre - fibre.mean()) / fibre.std()
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); vig = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
def creases(n=5, amp=0.05):
    c = np.zeros((H, W), np.float32)
    for _ in range(n):
        p = (int(rng.integers(0, W)), 0); q = (int(rng.integers(0, W)), H)
        l = np.zeros((H, W), np.uint8); cv2.line(l, p, q, 255, 1, cv2.LINE_AA)
        c += cv2.GaussianBlur(l.astype(np.float32) / 255, (0, 0), 1.2) * float(rng.choice([-1, 1]))
    return c * amp * 3
def paper(rgb, grain, fib, cloud, vg, spk_col, spk):
    t = 1 + grain * noise(0.6) + fib * fibre + cloud * noise(90) + creases() - vg * np.clip(vig - 0.45, 0, 1) ** 1.4
    a = np.dstack([np.full((H, W), c, np.float32) for c in rgb]) * t[..., None]
    mask = (noise(0.9) > spk).astype(np.float32); mask = cv2.GaussianBlur(mask, (0, 0), 0.7)[..., None]
    a = a * (1 - mask) + np.array(spk_col, np.float32) * mask
    return np.clip(a, 0, 255).astype(np.uint8)
Image.fromarray(paper((255, 226, 0), 0.05, 0.035, 0.05, 0.28, (70, 55, 0), 3.3)).save("mg/tex/paper_y.jpg", quality=93)
Image.fromarray(paper((13, 13, 12), 0.75, 0.25, 0.55, 0.65, (150, 145, 130), 3.5)).save("mg/tex/paper_k.jpg", quality=93)
Image.fromarray(paper((240, 236, 225), 0.035, 0.03, 0.04, 0.25, (60, 55, 50), 3.4)).save("mg/tex/paper_w.jpg", quality=93)
# ink break-up: letters look printed, not vector-flat (alpha map, white)
n = noise(1.1); m = noise(14); holes = ((n + 0.75 * m) > 2.0).astype(np.float32); holes = cv2.GaussianBlur(holes, (0, 0), 0.6)
dry = np.clip((noise(40) - 1.15) * 0.5, 0, 0.45) * (noise(0.8) > 0.0)
al = np.clip(1 - holes - dry, 0, 1)
Image.fromarray(np.dstack([np.full((H, W, 3), 255, np.uint8), (al * 255).astype(np.uint8)]), "RGBA").save("mg/tex/ink.png")
# film edge marks
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype("mg/fonts/YUHelveticaBold.ttf", 15)
for y, lab in ((14, "DAN FREE MIND  5219"), (1050, "SAMADHI  REEL 03")):
    for i, x in enumerate(range(40, W - 100, 300)):
        d.text((x, y), f"{lab}   {12 + i}A", font=f, fill=(255, 230, 0, 150))
        for k in range(6): d.rectangle((x + 215 + k * 11, y + 2, x + 221 + k * 11, y + 12), fill=(255, 255, 255, 60))
im.save("mg/tex/filmedge.png")
# halftone stills for the cinematic list
def still(path, t, out, ink, bg, cell=7):
    raw = subprocess.run(["/Users/aktorking/.local/bin/ffmpeg", "-v", "error", "-ss", str(t), "-i", path, "-frames:v", "1", "-vf", "scale=760:320:force_original_aspect_ratio=increase,crop=760:320", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    g = np.frombuffer(raw, np.uint8).reshape(320, 760).astype(np.float32) / 255; g = np.clip((g - 0.08) / 0.8, 0, 1) ** 0.9
    h, w = g.shape; S = 3; yy, xx = np.mgrid[0:h * S, 0:w * S].astype(np.float32) / S
    a = np.deg2rad(45); u = (xx * np.cos(a) + yy * np.sin(a)) / cell; v = (-xx * np.sin(a) + yy * np.cos(a)) / cell
    dots = (np.cos(2 * np.pi * u) + np.cos(2 * np.pi * v)) / 4 + 0.5
    gg = cv2.resize(g, (w * S, h * S), interpolation=cv2.INTER_LINEAR)
    on = (gg > 1 - dots).astype(np.float32); on = cv2.resize(on, (w, h), interpolation=cv2.INTER_AREA)[..., None]
    rgb = np.array(bg, np.float32) * (1 - on) + np.array(ink, np.float32) * on
    rgb *= (1 + 0.04 * cv2.resize(noise(0.7), (w, h))[..., None])
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(out, quality=92)
B = "broll/"
for key, f_, t in (("t0", "s02_bigwaves.mp4", 6), ("t1", "s10_droplet.mp4", 4), ("t2", "s12_mirrorlake.mp4", 8), ("t3", "s17_candle.mp4", 4)):
    still(B + f_, t, f"mg/tex/{key}.jpg", (255, 228, 0), (12, 12, 11))
print("textures ok", os.listdir("mg/tex"))
