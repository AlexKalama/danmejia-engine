"""Clean cut-outs and layered compositing (numpy): alpha levels, island removal, colour-keyed tree removal near the heads, guided-filter edges, light temporal smoothing."""
import subprocess, numpy as np, cv2
import sys as _sys, os as _os; _sys.path.append(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))); from venc import x264  # DAN_VENC encoder switch (tools/venc.py); unset = libx264, args unchanged
FF = "/Users/aktorking/.local/bin/ffmpeg"; W, H = 1920, 1080
def reader(path, fmt, n):
    return subprocess.Popen([FF, "-v", "error", "-i", str(path), "-frames:v", str(n), "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", fmt, "-s", f"{W}x{H}", "-"], stdout=subprocess.PIPE)
def guided(I, p, r=6, eps=2e-3):
    b = lambda x: cv2.blur(x, (2 * r + 1, 2 * r + 1)); mI, mp = b(I), b(p); a = (b(I * p) - mI * mp) / (b(I * I) - mI * mI + eps); return b(a) * I + b(mp - a * mI)
def refine(alpha, bgr, kill_rects=(), head_rects=(), min_area=9000, prev=None):
    a = np.clip((alpha.astype(np.float32) / 255 - .5) / .38, 0, 1)
    for x0, y0, x1, y1 in kill_rects: a[max(y0, 0):max(y1, 0), max(x0, 0):max(x1, 0)] = 0
    if head_rects:
        hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
        for x0, y0, x1, y1 in head_rects:
            x0, y0 = max(x0, 0), max(y0, 0); roi = hsv[y0:y1, x0:x1]
            if roi.size == 0: continue
            leaf = ((roi[..., 1] > 165) & (roi[..., 2] > 95)) | ((roi[..., 1] > 110) & (roi[..., 0] < 8) & (roi[..., 2] > 150))   # autumn leaves: much more saturated than skin
            leaf = cv2.dilate(leaf.astype(np.uint8), np.ones((5, 5), np.uint8)); a[y0:y1, x0:x1] *= (1 - leaf)
    bw = (a > .5).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(bw, 8)
    keep = np.zeros_like(bw)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= min_area: keep[lab == i] = 1
    keep = cv2.dilate(keep, np.ones((9, 9), np.uint8)); a *= keep
    a = cv2.erode(a, np.ones((3, 3), np.uint8)); g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    a = np.clip(guided(g, a), 0, 1); a = np.clip((a - .08) / .84, 0, 1)
    if prev is not None: a = np.minimum(a, .55 * a + .45 * prev + .25)
    return a
def over(bg, fg_bgr, a): return bg * (1 - a[..., None]) + fg_bgr * a[..., None]
def composite(base, out, n, back=None, matte=None, front=None, silhouette=False, kill=lambda k: (), heads=lambda k: (), post=None, vf=None, alphas=None, enc=(*x264("-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p"),)):
    rb = reader(base, "bgr24", n); rB = reader(back, "bgra", n) if back else None; rF = reader(matte, "bgra", n) if matte else None; rT = reader(front, "bgra", n) if front else None
    wr = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", *(["-vf", vf] if vf else []), "-an", *enc, "-r", "30", str(out)], stdin=subprocess.PIPE)
    sz3, sz4 = W * H * 3, W * H * 4; prev = None; lastB = lastF = lastT = None
    for k in range(n):
        b = rb.stdout.read(sz3)
        if len(b) < sz3: raise RuntimeError(f"base short at {k}: {base}")
        f = np.frombuffer(b, np.uint8).reshape(H, W, 3); img = f.astype(np.float32)
        if rB:
            x = rB.stdout.read(sz4); lastB = np.frombuffer(x, np.uint8).reshape(H, W, 4) if len(x) == sz4 else lastB
            if lastB is not None: img = over(img, lastB[..., :3].astype(np.float32), lastB[..., 3].astype(np.float32) / 255)
        if alphas is not None:
            if alphas[k] is not None: img = over(img, np.zeros_like(img) if silhouette else f.astype(np.float32), alphas[k])
        if rF:
            x = rF.stdout.read(sz4); lastF = np.frombuffer(x, np.uint8).reshape(H, W, 4) if len(x) == sz4 else lastF
            if lastF is not None:
                a = refine(lastF[..., 3], f, kill(k), heads(k), prev=prev); prev = a
                img = over(img, np.zeros_like(img) if silhouette else f.astype(np.float32), a)
        if rT:
            x = rT.stdout.read(sz4); lastT = np.frombuffer(x, np.uint8).reshape(H, W, 4) if len(x) == sz4 else lastT
            if lastT is not None: img = over(img, lastT[..., :3].astype(np.float32), lastT[..., 3].astype(np.float32) / 255)
        if post is not None: img = post(k, img)
        wr.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())
    wr.stdin.close(); wr.wait()
    for r in (rb, rB, rF, rT):
        if r: r.kill()

# locked camera at zoom 1.08 (1920x1080): everything that is not a monk or his chair
KILL_WIDE = [(0, 0, 1920, 442), (250, 442, 545, 600), (250, 600, 470, 770), (662, 442, 790, 552), (1100, 442, 1258, 568), (1398, 442, 1700, 610), (300, 760, 476, 1060), (1468, 600, 1700, 880), (1446, 880, 1700, 1060)]
HEADS_WIDE = [(528, 452, 562, 560), (1392, 452, 1420, 575)]

# ---- BiRefNet portrait matte: very clean edges, no trees/haze. Runs on key frames and is carried between them with optical flow, then re-snapped to the frame edges.
_S = None
def _sess():
    global _S
    if _S is None:
        import onnxruntime as ort
        o = ort.SessionOptions(); o.intra_op_num_threads = 10; o.log_severity_level = 3
        _S = ort.InferenceSession("models/birefnet-portrait.onnx", o, providers=["CPUExecutionProvider"])
    return _S
def biref(bgr, region=None, size=1024):  # this export of BiRefNet only accepts 1024x1024
    x0, y0, x1, y1 = region or (0, 0, W, H); c = bgr[y0:y1, x0:x1]; im = cv2.resize(c[..., ::-1], (size, size), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    im = (im - np.array([.485, .456, .406], np.float32)) / np.array([.229, .224, .225], np.float32); s = _sess()
    o = s.run(None, {s.get_inputs()[0].name: im.transpose(2, 0, 1)[None].astype(np.float32)})[0]; p = 1 / (1 + np.exp(-o[0, 0]))
    A = np.zeros((H, W), np.float32); A[y0:y1, x0:x1] = cv2.resize(p, (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC); return np.clip(A, 0, 1)
def _clean(a, frame, kill):
    for x0, y0, x1, y1 in kill: a[max(y0, 0):max(y1, 0), max(x0, 0):max(x1, 0)] = 0
    bw = (a > .5).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(bw, 8); keep = np.zeros_like(bw)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= 16000: keep[lab == i] = 1
    a = a * cv2.dilate(keep, np.ones((7, 7), np.uint8)); g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    return np.clip((np.clip(guided(g, a, r=3, eps=8e-4), 0, 1) - .04) / .92, 0, 1)
def biref_alphas(base, n, k0, step=3, region=None, kill=lambda k: (), tag=None):
    """alpha per frame (None before k0)"""
    rb = reader(base, "bgr24", n); frames = [None] * n
    for k in range(n):
        b = rb.stdout.read(W * H * 3); frames[k] = np.frombuffer(b, np.uint8).reshape(H, W, 3) if k >= k0 and len(b) == W * H * 3 else None
    rb.kill(); keys = list(range(k0, n, step)); keys = keys + ([n - 1] if keys[-1] != n - 1 else [])
    KA = {}
    import hashlib, os
    os.makedirs("matte_cache", exist_ok=True); tag = tag or hashlib.md5(f"{os.path.abspath(base)}|{os.path.getsize(base)}|{region}".encode()).hexdigest()[:12]
    for q, k in enumerate(keys):                     # keys are slow (about 30 s each): cached on disk so a crash never loses them
        fn = f"matte_cache/{tag}_{k:05d}.npy"
        if os.path.exists(fn): KA[k] = np.load(fn).astype(np.float32) / 255; continue
        KA[k] = biref(frames[k], region); np.save(fn + ".tmp.npy", (KA[k] * 255 + .5).astype(np.uint8)); os.replace(fn + ".tmp.npy", fn); print(f"  key {q+1}/{len(keys)}", flush=True)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); small = lambda f: cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (960, 540), interpolation=cv2.INTER_AREA)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); out = [None] * n
    def warp(a, fl):
        u = cv2.resize(fl, (W, H), interpolation=cv2.INTER_LINEAR) * 2; return cv2.remap(a, xx + u[..., 0], yy + u[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    for q in range(len(keys) - 1):
        k1, k2 = keys[q], keys[q + 1]; g1, g2 = small(frames[k1]), small(frames[k2])
        for j in range(k1, k2 + 1):
            if j == k1 or j == k2: a = KA[j].copy()
            else:
                g = small(frames[j]); w = (j - k1) / (k2 - k1); a = (1 - w) * warp(KA[k1], dis.calc(g, g1, None)) + w * warp(KA[k2], dis.calc(g, g2, None))
            if out[j] is None: out[j] = _clean(a, frames[j], kill(j))
    return out
