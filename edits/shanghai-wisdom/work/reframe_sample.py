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
def rays(W, H, hfov):
    key = (W, H, round(hfov, 2))
    if key in _rays: return _rays[key]
    f = (W / 2) / np.tan(np.radians(hfov / 2))
    u, v = np.meshgrid((np.arange(W, dtype=np.float32) - (W - 1) / 2) / f, -(np.arange(H, dtype=np.float32) - (H - 1) / 2) / f)
    n = np.sqrt(u * u + v * v + 1); r = (u / n, v / n, 1 / n)
    if len(_rays) > 40: _rays.clear()
    _rays[key] = r; return r

def remap(eq, W, H, hfov, yaw, pitch):
    """camera rays at half resolution (the map is smooth), upsampled, then Lanczos sampling of the 5.7K frame"""
    w2, h2 = W // 2, H // 2
    x, y, z = rays(w2, h2, hfov); th, ps = np.radians(pitch), np.radians(yaw)
    y1 = y * np.cos(th) + z * np.sin(th); z1 = -y * np.sin(th) + z * np.cos(th)
    x2 = x * np.cos(ps) + z1 * np.sin(ps); z2 = -x * np.sin(ps) + z1 * np.cos(ps)
    # longitude relative to the camera yaw is continuous across the whole frame (no pole in view),
    # so the map never jumps by a full turn between neighbouring rows; wrap only after upsampling
    lon = np.arctan2(x, z1) + ps; lat = np.arcsin(np.clip(y1, -1, 1))
    mx = ((lon / np.pi + 1) * 0.5 * EW - 0.5).astype(np.float32); my = ((0.5 - lat / np.pi) * EH - 0.5).astype(np.float32)
    mx = cv2.resize(mx, (W, H), interpolation=cv2.INTER_LINEAR); my = cv2.resize(my, (W, H), interpolation=cv2.INTER_LINEAR)
    mx = np.mod(mx, EW).astype(np.float32)
    return cv2.remap(eq, mx, my, interpolation=cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)

def params(sh, k):
    """yaw, pitch, hfov for frame k of a shot"""
    n = sh["n"]; tr = sh["a"] + k / FPS
    e0, e1 = sh.get("ease", (0, 1)); x = ease(((k / max(n - 1, 1)) - e0) / max(e1 - e0, 1e-6))
    fov = sh["fov0"] + (sh["fov1"] - sh["fov0"]) * x
    if sh["mode"] == "fixed":
        return sh["yaw0"] + (sh["yaw1"] - sh["yaw0"]) * x, sh["pitch"], fov
    tg, Y, P, FWc = camera_path(sh["clip"]); i = int(np.clip(round((tr + 1) / 0.01), 0, len(tg) - 1))
    head = sh["head0"] + (sh["head1"] - sh["head0"]) * x
    fov = float(np.clip(fov * (FWc[i] / 15.5) ** 0.5, fov - 8, min(fov + 10, 118)))     # same apparent size when the stick comes closer
    vf = 2 * np.degrees(np.arctan(np.tan(np.radians(fov / 2)) * 9 / 16))
    dy = sh.get("dyaw0", 0) + (sh.get("dyaw1", 0) - sh.get("dyaw0", 0)) * x; w = 0.0
    if "keys" in sh:                       # [t_rel_s, dyaw, look_weight]: motivated moves, smootherstep between keys
        ks = sh["keys"]; tt = k / FPS
        if tt <= ks[0][0]: dy, w = ks[0][1], ks[0][2]
        elif tt >= ks[-1][0]: dy, w = ks[-1][1], ks[-1][2]
        else:
            for (t0, d0, w0), (t1, d1, w1) in zip(ks, ks[1:]):
                if t0 <= tt <= t1:
                    e = float(ease((tt - t0) / max(t1 - t0, 1e-6))); dy = d0 + (d1 - d0) * e; w = w0 + (w1 - w0) * e; break
    dan_yaw = Y[i] + dy; dan_pitch = P[i] - (0.5 - head) * vf
    dan_pitch = max(dan_pitch, P[i] + 1.05 * FWc[i] - 0.40 * vf)        # headroom: cap top always >= 10 % below the frame edge
    if w > 0:
        d = (sh["look_yaw"] - dan_yaw + 180) % 360 - 180
        return dan_yaw + w * d, (1 - w) * dan_pitch + w * sh.get("look_pitch", 2.0), fov
    return dan_yaw, dan_pitch, fov

def render_shot(sh, out, W=3840, H=2160):
    st = OFF[sh["clip"]]["start"] + sh["a"]
    dec = subprocess.Popen([FF, "-v", "error", "-hwaccel", "videotoolbox", "-ss", f"{st:.4f}", "-i", X, "-vf", "fps=30000/1001",
                            "-frames:v", str(sh["n"]), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=EW * EH * 3)
    enc = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30000/1001", "-i", "-",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", "-frames:v", str(sh["n"]), out], stdin=subprocess.PIPE)
    last = None
    for k in range(sh["n"]):
        b = dec.stdout.read(EW * EH * 3)
        if len(b) == EW * EH * 3: last = np.frombuffer(b, np.uint8).reshape(EH, EW, 3)
        yaw, pitch, fov = params(sh, k)
        y2 = params(sh, min(k + 1, sh["n"] - 1))[0]; y0 = params(sh, max(k - 1, 0))[0]; v = (y2 - y0) / 2      # deg per frame
        if abs(v) > 0.9:          # 180-degree shutter motion blur on fast camera moves only
            acc = np.zeros((H, W, 3), np.float32)
            for f in (-.25, -.125, 0, .125, .25): acc += remap(last, W, H, fov, yaw + v * f, pitch)
            enc.stdin.write((acc / 5 + .5).astype(np.uint8).tobytes())
        else: enc.stdin.write(remap(last, W, H, fov, yaw, pitch).tobytes())
    enc.stdin.close(); enc.wait(); dec.kill()
    return out

if __name__ == "__main__":
    shots = json.load(open(sys.argv[1])); idx = [int(i) for i in sys.argv[2:]] or range(len(shots))
    for i in idx:
        sh = shots[i]
        if sh["mode"] == "broll":
            subprocess.run([FF, "-v", "error", "-y", "-ss", f"{sh['ss']:.3f}", "-i", sh["src"], "-vf", "fps=30000/1001,scale=3840:2160:flags=lanczos,setsar=1" + sh.get("grade", ""),
                            "-frames:v", str(sh["n"]), "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", sh["file"]], check=True)
        else: render_shot(sh, sh["file"])
        print("shot", i, sh["file"], flush=True)
