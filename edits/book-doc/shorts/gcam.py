"""gcam.py: a virtual camera over a 16:9 explainer graphic for 9:16 Shorts (Dan 2026-11-21: graphics inside the frame and readable).
The film's explainers span ~1500 of 1920 px; shrinking the whole frame into the 824 px safe column made their labels unreadable.
Instead a ~1000 px window (scale ~0.82 instead of ~0.5) follows where new ink is drawing in (frame differences), with a smooth
critically damped glide, never leaves the graphic's drawn box, and lands in the safe box (x 64-888, y 288-1150) with soft edges."""
import subprocess, numpy as np, cv2, os
FF = os.path.expanduser("~/.local/bin/ffmpeg")
BX0, BY0, BW, BH = 64, 288, 824, 862          # the safe box the graphic lives in
A = BW / BH
TAGS = ["-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
_BOX = {}


def drawn_box(src):
    """where the graphic's ink ever is (pixels lit in >2 % of frames), padded"""
    if src not in _BOX:
        r = subprocess.run([FF, "-v", "error", "-i", src, "-vf", "fps=3,scale=480:270,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
        a = np.frombuffer(r, np.uint8).reshape(-1, 270, 480); m = (a > 120).mean(0) > .02
        ys, xs = np.where(m)
        _BOX[src] = (0, 0, 1920, 1080) if len(xs) == 0 else (max(0, xs.min() * 4 - 48), max(0, ys.min() * 4 - 48), min(1920, xs.max() * 4 + 52), min(1080, ys.max() * 4 + 52))
    return _BOX[src]


def path(src, off, nf):
    """per-frame window centre (source px) following the newest ink"""
    x0, y0, x1, y1 = drawn_box(src)
    ww = min(x1 - x0, 1000.0); wh = ww / A
    if wh > min(1080.0, (y1 - y0) + 120): wh = min(1080.0, (y1 - y0) + 120); ww = min(wh * A, x1 - x0)
    pre = min(off, 1.0)                                            # look 1 s before the segment so the camera starts on the right element
    r = subprocess.run([FF, "-v", "error", "-ss", f"{off - pre:.3f}", "-i", src, "-vf", "fps=30,scale=480:270,format=gray", "-frames:v", str(nf + int(pre * 30)),
                        "-f", "rawvideo", "-"], capture_output=True).stdout
    g = np.frombuffer(r, np.uint8).reshape(-1, 270, 480).astype(np.int16)
    ys, xs = np.mgrid[0:270, 0:480]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    tx, ty = cx, cy; tgt = []
    ink = (g[0] > 120)
    if ink.sum() > 30: tx, ty = xs[ink].mean() * 4, ys[ink].mean() * 4
    for k in range(len(g)):
        d = (g[k] - g[max(0, k - 6)]) > 28                         # what brightened in the last 0.2 s
        if d.sum() > 40: tx, ty = xs[d].mean() * 4, ys[d].mean() * 4
        tgt.append((tx, ty))
    # critically damped follow (~0.45 s), then clamp inside the drawn box
    px, py = tgt[0]; vx = vy = 0.0; w0 = 2 * np.pi / .9; dt = 1 / 30; out = []
    for tx, ty in tgt:
        ax = w0 * w0 * (tx - px) - 2 * w0 * vx; ay = w0 * w0 * (ty - py) - 2 * w0 * vy
        vx += ax * dt; vy += ay * dt; px += vx * dt; py += vy * dt
        qx = min(max(px, x0 + ww / 2), x1 - ww / 2) if x1 - x0 > ww else (x0 + x1) / 2
        qy = min(max(py, y0 + wh / 2), y1 - wh / 2) if y1 - y0 > wh else (y0 + y1) / 2
        qx = min(max(qx, ww / 2), 1920 - ww / 2); qy = min(max(qy, wh / 2), 1080 - wh / 2)
        out.append((qx, qy))
    return out[int(pre * 30):][:nf], ww, wh


def render(src, off, nf, o):
    cen, ww, wh = path(src, off, nf)
    fw = BW; fh = int(round(BW / (ww / wh))) // 2 * 2; fh = min(fh, BH)
    py0 = BY0 + (BH - fh) // 2
    feather = np.ones((fh, fw), np.float32); e = 34
    ramp = np.linspace(0, 1, e)
    feather[:e] *= ramp[:, None]; feather[-e:] *= ramp[::-1, None]; feather[:, :e] *= ramp[None]; feather[:, -e:] *= ramp[None, ::-1]
    feather = cv2.GaussianBlur(feather, (0, 0), 6)[..., None]
    dec = subprocess.Popen([FF, "-v", "error", "-ss", f"{off:.4f}", "-i", src, "-vf", "fps=30,format=rgb24", "-frames:v", str(nf), "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-vf", "noise=alls=3:allf=t",
                            "-c:v", "libx264", "-preset", "fast", "-crf", "16"] + TAGS + [o], stdin=subprocess.PIPE)
    base = np.full((1920, 1080, 3), 5, np.uint8); last = None; k = 0
    while k < nf:
        buf = dec.stdout.read(1920 * 1080 * 3)
        if len(buf) < 1920 * 1080 * 3:
            if last is None: break
            fr = last                                              # hold the last frame if the graphic is shorter than the shot
        else: fr = np.frombuffer(buf, np.uint8).reshape(1080, 1920, 3); last = fr
        cx, cy = cen[min(k, len(cen) - 1)]
        M = np.float32([[fw / ww, 0, -(cx - ww / 2) * fw / ww], [0, fh / wh, -(cy - wh / 2) * fh / wh]])
        crop = cv2.warpAffine(fr, M, (fw, fh), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=(5, 5, 5))
        img = base.copy(); reg = img[py0:py0 + fh, BX0:BX0 + fw].astype(np.float32)
        img[py0:py0 + fh, BX0:BX0 + fw] = (reg * (1 - feather) + crop.astype(np.float32) * feather).astype(np.uint8)
        enc.stdin.write(img.tobytes()); k += 1
    enc.stdin.close(); enc.wait(); dec.kill()
    return k
