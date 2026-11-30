"""Virtual camera inside the FlowState equirect export.
camera_path(clip): per-raw-time smoothed yaw/pitch of Dan's face (track_all.json, 4 fps).
render_shot(shot, out): decodes the export for one shot at 29.97 fps and writes a 3840x2160 (or W x H) clip.
A shot: dict(clip, a, n (frames), mode 'dan'|'fixed', fov0, fov1, ease (0..1 window of the move), head0, head1,
             yaw0, yaw1, pitch (fixed mode), dyaw (offset added in dan mode))"""
import json, subprocess, sys, numpy as np, cv2
FF = "/Users/aktorking/.local/bin/ffmpeg"
X = "/Users/aktorking/Documents/DAN FREE MIND HUB/CLAUDE EDIT RAW FILES/Shanghai Wisdom - Yuyuan Garden and The Bund/FLOWSTATE 360 MP4/SHANGHAI WISDOM 360.mp4"
WD = "/Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/"
EW, EH = 5760, 2880; FPS = 30000 / 1001
OFF = json.load(open(WD + "export_offsets.json"))
SIZES = {"WIDE": (104, .36), "MEDIUM": (88, .38), "CLOSE": (74, .40)}

_paths = {}
def gs(x, sig):
    k = np.arange(-int(4 * sig / .01), int(4 * sig / .01) + 1) * .01; k = np.exp(-.5 * (k / sig) ** 2); k /= k.sum()
    xp = np.pad(x, len(k) // 2, mode="edge"); return np.convolve(xp, k, mode="valid")
def camera_path(clip):
    """(t_raw at 100 Hz, yaw, face pitch, face width), zero-phase: heavy smoothing while Dan is steady,
    quick but smooth follow while he swings the stick (blend by local motion), so the camera neither lags nor leads"""
    if clip in _paths: return _paths[clip]
    T = json.load(open(WD + "track_all.json")); st = OFF[clip]["start"]; du = OFF[clip]["dur"]
    R = [r for r in T if st <= r[0] < st + du and r[1] is not None]
    t = np.array([r[0] - st for r in R]); y = np.array([r[1] for r in R]); p = np.array([r[2] for r in R]); fw = np.array([r[3] for r in R])
    ok = fw > 0.62 * np.median(fw); t, y, p, fw = t[ok], y[ok], p[ok], fw[ok]
    yu = np.degrees(np.unwrap(np.radians(y)))
    med = np.array([np.median(yu[max(0, i - 3):i + 4]) for i in range(len(yu))])
    ok = np.abs(yu - med) < 20; t, yu, p, fw = t[ok], yu[ok], p[ok], fw[ok]
    tg = np.arange(-1, du + 1, 0.01)
    Y = np.interp(tg, t, yu); P = np.interp(tg, t, p); FW = np.interp(tg, t, fw)
    yf, ys = gs(Y, 0.30), gs(Y, 1.1)
    m = np.abs(np.gradient(gs(Y, 0.5), 0.01)); w = gs(np.clip((m - 4) / 14, 0, 1), 0.4)
    Yc = gs(w * yf + (1 - w) * ys, 0.12)
    pf, ps = gs(P, 0.5), gs(P, 1.4); Pc = gs(w * pf + (1 - w) * ps, 0.15)
    FWc = gs(FW, 1.5)
    _paths[clip] = (tg, Yc, Pc, FWc); return _paths[clip]

def ease(x):
    x = np.clip(x, 0, 1); return x * x * x * (x * (x * 6 - 15) + 10)   # smootherstep

_rays = {}
def rays(W, H, hfov, proj="rect"):
    """camera rays; 'stereo' = stereographic (ultra-wide without the rectilinear stretch at the edges)"""
    key = (W, H, round(hfov, 2), proj if not isinstance(proj, tuple) else (proj[0], round(proj[1] * H) , round(proj[2] * H)))
    if key in _rays: return _rays[key]
    xs = (np.arange(W, dtype=np.float32) - (W - 1) / 2); ys = -(np.arange(H, dtype=np.float32) - (H - 1) / 2)
    if isinstance(proj, tuple):           # ("level", vertical units, centre offset): level stereographic, frame slid down (tilt-shift)
        hu, c = proj[1], proj[2]; f = H / hu; u, v = np.meshgrid(xs / f, ys / f + c)
        rr = np.sqrt(u * u + v * v) + 1e-9; th = 2 * np.arctan(rr / 2); s_ = np.sin(th) / rr; ray = (u * s_, v * s_, np.cos(th))
    elif proj == "stereo":
        f = (W / 2) / (2 * np.tan(np.radians(hfov) / 4)); u, v = np.meshgrid(xs / f, ys / f)
        r = np.sqrt(u * u + v * v) + 1e-9; th = 2 * np.arctan(r / 2); s_ = np.sin(th) / r; ray = (u * s_, v * s_, np.cos(th))
    else:
        f = (W / 2) / np.tan(np.radians(hfov / 2)); u, v = np.meshgrid(xs / f, ys / f)
        n = np.sqrt(u * u + v * v + 1); ray = (u / n, v / n, 1 / n)
    if len(_rays) > 40: _rays.clear()
    _rays[key] = ray; return ray

def remap(eq, W, H, hfov, yaw, pitch, proj="rect"):
    if isinstance(hfov, tuple): proj, hfov = hfov, 0.0
    """camera rays at half resolution (the map is smooth), upsampled, then Lanczos sampling of the 5.7K frame"""
    w2, h2 = W // 4, H // 4          # the map is smooth: rays at quarter resolution, bilinear-upsampled (sub-0.05 px error)
    x, y, z = rays(w2, h2, hfov, proj); th, ps = np.radians(pitch), np.radians(yaw)
    y1 = y * np.cos(th) + z * np.sin(th); z1 = -y * np.sin(th) + z * np.cos(th)
    x2 = x * np.cos(ps) + z1 * np.sin(ps); z2 = -x * np.sin(ps) + z1 * np.cos(ps)
    # longitude relative to the camera yaw is continuous across the whole frame (no pole in view),
    # so the map never jumps by a full turn between neighbouring rows; wrap only after upsampling
    lon = np.arctan2(x, z1) + ps; lat = np.arcsin(np.clip(y1, -1, 1))
    mx = ((lon / np.pi + 1) * 0.5 * EW - 0.5).astype(np.float32); my = ((0.5 - lat / np.pi) * EH - 0.5).astype(np.float32)
    mx = cv2.resize(mx, (W, H), interpolation=cv2.INTER_LINEAR); my = cv2.resize(my, (W, H), interpolation=cv2.INTER_LINEAR)
    mx = np.mod(mx, EW).astype(np.float32)
    return cv2.remap(eq, mx, my, interpolation=cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)

_pov = {}
def pov_yaw(clip):
    if clip not in _pov:
        tg, Y, P, FWc = camera_path(clip); _pov[clip] = gs(Y, 1.2) + 180.0
    return _pov[clip]
def params(sh, k):
    """yaw, pitch, hfov for frame k of a shot (k0/nf: this piece starts k0 frames into a parent shot of nf frames)"""
    kk = k + sh.get("k0", 0); n = sh.get("nf", sh["n"]); tr = sh["a"] + kk / FPS; tt = kk / FPS
    if sh["mode"] == "pov":
        tg, Y, P, FWc = camera_path(sh["clip"]); i = int(np.clip(round((tr + 1) / 0.01), 0, len(tg) - 1))
        u = ease(k / max(sh["n"] - 1, 1)); return float(pov_yaw(sh["clip"])[i]), sh["pitch"], sh["fov"] - 5 * u
    e0, e1 = sh.get("ease", (0, 1)); x = ease(((kk / max(n - 1, 1)) - e0) / max(e1 - e0, 1e-6))
    fov = sh["fov0"] + (sh["fov1"] - sh["fov0"]) * x
    if sh["mode"] == "fixed":
        return sh["yaw0"] + (sh["yaw1"] - sh["yaw0"]) * x, sh["pitch"], fov
    tg, Y, P, FWc = camera_path(sh["clip"]); i = int(np.clip(round((tr + 1) / 0.01), 0, len(tg) - 1))
    if sh.get("proj") == "stereo":           # FULL: the whole of Dan; the camera stays level (straight horizon, upright verticals),
        hu = sh["hu0"] + (sh["hu1"] - sh["hu0"]) * x          # the frame slides down so head to legs fit; cap 20 deg of headroom
        top = 2 * np.tan(np.radians(P[i] + 1.05 * FWc[i] + 13) / 2)
        return float(Y[i] + sh.get("dyaw0", 0)), 0.0, ("level", round(hu, 3), round(float(top - hu / 2), 3))
    head = sh["head0"] + (sh["head1"] - sh["head0"]) * x
    fov = float(np.clip(fov * (FWc[i] / 15.5) ** 0.5, fov - 8, min(fov + 8, 116)))     # same apparent size when the stick comes closer
    vf = 2 * np.degrees(np.arctan(np.tan(np.radians(fov / 2)) * 9 / 16))
    dy = sh.get("dyaw0", 0) + (sh.get("dyaw1", 0) - sh.get("dyaw0", 0)) * x; w = 0.0
    if "keys" in sh:                       # [t_rel_s, dyaw, look_weight]: motivated moves, smootherstep between keys
        ks = sh["keys"]
        if tt <= ks[0][0]: dy, w = ks[0][1], ks[0][2]
        elif tt >= ks[-1][0]: dy, w = ks[-1][1], ks[-1][2]
        else:
            for (t0, d0, w0), (t1, d1, w1) in zip(ks, ks[1:]):
                if t0 <= tt <= t1:
                    e = float(ease((tt - t0) / max(t1 - t0, 1e-6))); dy = d0 + (d1 - d0) * e; w = w0 + (w1 - w0) * e; break
    for a0, b0, f in sh.get("offs", []):    # graphic beats: Dan eases to the right third and back (0.55 s each way)
        dy += f * fov * float(ease((tt - a0 + .2) / .55)) * float(ease((b0 - tt + .1) / .55))
    dan_yaw = Y[i] + dy; dan_pitch = P[i] - (0.5 - head) * vf
    dan_pitch = max(dan_pitch, P[i] + 1.05 * FWc[i] - 0.40 * vf)        # headroom: cap top always >= 10 % below the frame edge
    if w > 0:
        d = (sh["look_yaw"] - dan_yaw + 180) % 360 - 180
        return dan_yaw + w * d, (1 - w) * dan_pitch + w * sh.get("look_pitch", 2.0), fov
    return dan_yaw, dan_pitch, fov

def render_shot(sh, out, W=3840, H=2160):
    st = OFF[sh["clip"]]["start"] + sh["a"] + sh.get("k0", 0) / FPS
    dec = subprocess.Popen([FF, "-v", "error", "-hwaccel", "videotoolbox", "-ss", f"{st:.4f}", "-i", X, "-vf", "fps=30000/1001",
                            "-frames:v", str(sh["n"]), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=EW * EH * 3)
    enc = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30000/1001", "-i", "-",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-rc-lookahead", "10", "-threads", "5", "-pix_fmt", "yuv420p", "-frames:v", str(sh["n"]), out], stdin=subprocess.PIPE)
    last = None; lut = None
    if sh.get("lift"): lut = np.clip(255 * (np.arange(256) / 255.0) ** (1 / sh["lift"]), 0, 255).astype(np.uint8)   # gamma lift for the dark tunnel
    for k in range(sh["n"]):
        b = dec.stdout.read(EW * EH * 3)
        if len(b) == EW * EH * 3:
            last = np.frombuffer(b, np.uint8).reshape(EH, EW, 3)
            if lut is not None: last = cv2.LUT(last, lut)
        yaw, pitch, fov = params(sh, k)
        y2 = params(sh, min(k + 1, sh["n"] - 1))[0]; y0 = params(sh, max(k - 1, 0))[0]; v = (y2 - y0) / 2      # deg per frame
        if isinstance(fov, tuple): v *= 0.0 if abs(v) < 1.6 else 1.0
        if abs(v) > 0.9:          # 180-degree shutter motion blur on fast camera moves only
            acc = np.zeros((H, W, 3), np.float32)
            for f in (-.25, -.125, 0, .125, .25): acc += remap(last, W, H, fov, yaw + v * f, pitch, sh.get("proj", "rect"))
            enc.stdin.write((acc / 5 + .5).astype(np.uint8).tobytes())
        else: enc.stdin.write(remap(last, W, H, fov, yaw, pitch, sh.get("proj", "rect")).tobytes())
    enc.stdin.close(); enc.wait(); dec.kill()
    return out

def render_broll(sh, out):
    subprocess.run([FF, "-v", "error", "-y", "-ss", f"{sh['ss']:.3f}", "-i", sh["src"], "-vf", "fps=30000/1001,scale=3840:2160:flags=lanczos,setsar=1" + sh.get("grade", ""),
                    "-frames:v", str(sh["n"]), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", out], check=True)

if __name__ == "__main__":
    shots = json.load(open(sys.argv[1])); idx = [int(i) for i in sys.argv[2:]] or range(len(shots))
    for i in idx:
        sh = shots[i]; out = sh.get("file_out", sh.get("file"))
        if sh["mode"] == "broll": render_broll(sh, out)
        else: render_shot(sh, out)
        print("shot", i, out, flush=True)
