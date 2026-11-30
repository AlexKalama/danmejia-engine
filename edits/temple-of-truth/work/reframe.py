"""Virtual camera inside the FlowState equirect export.
camera_path(clip): per-raw-time smoothed yaw/pitch of Dan's face (track_all.json, 4 fps).
render_shot(shot, out): decodes the export for one shot at 29.97 fps and writes a 3840x2160 (or W x H) clip.
A shot: dict(clip, a, n (frames), mode 'dan'|'fixed', fov0, fov1, ease (0..1 window of the move), head0, head1,
             yaw0, yaw1, pitch (fixed mode), dyaw (offset added in dan mode))"""
import json, os, subprocess, sys, numpy as np, cv2, proj
FF = proj.ffmpeg
X = proj.export_360
WD = proj.work + "/"
# PROJECT: EW x EH must be the FlowState export size (5.7K export = 5760x2880); render_card needs full/mg2/mesh_bg.png + card_mask.png (new_project.sh copies them)
EW, EH = 5760, 2880; FPS = 30.0
OFF = json.load(open(WD + "export_offsets.json"))
SIZES = {"WIDE": (104, .36), "MEDIUM": (88, .38), "CLOSE": (74, .40)}

_paths = {}
def gs(x, sig):
    k = np.arange(-int(4 * sig / .01), int(4 * sig / .01) + 1) * .01; k = np.exp(-.5 * (k / sig) ** 2); k /= k.sum()
    xp = np.pad(x, len(k) // 2, mode="edge"); return np.convolve(xp, k, mode="valid")
_raw = {}
def camera_path(clip, who="all"):
    """(t_raw at 100 Hz, yaw, face pitch, face width), zero-phase: heavy smoothing while Dan is steady,
    quick but smooth follow while he swings the stick (blend by local motion), so the camera neither lags nor leads"""
    if (clip, who) in _paths: return _paths[(clip, who)]
    T = json.load(open(WD + f"track_{who}.json")); st = OFF[clip]["start"]; du = OFF[clip]["dur"]     # Temple: who = all (Dan, template) | dan | ash | pair
    R = [r for r in T if st <= r[0] < st + du and r[1] is not None]
    t = np.array([r[0] - st for r in R]); y = np.array([r[1] for r in R]); p = np.array([r[2] for r in R]); fw = np.array([r[3] for r in R])
    ok = fw > 0.62 * np.median(fw); t, y, p, fw = t[ok], y[ok], p[ok], fw[ok]
    # robust unwrap on the circle: a point that jumps > 40 deg from the running reference is kept only when the next
    # point agrees with it (a real swing of the stick); isolated or disagreeing detections (a stranger's face, e.g.
    # clip 04 at 156.3-156.8 s) are dropped BEFORE unwrapping, so they can never add a full 360-degree spin
    def cd(a, b): return ((a - b + 180) % 360) - 180
    keep = [0]; yu = [float(y[0])]
    for i in range(1, len(y)):
        ref = y[keep[-1]]; d = cd(y[i], ref)
        if abs(d) > 40:
            nxt = next((j for j in range(i + 1, min(i + 3, len(y)))), None)
            if nxt is None: continue
            dn = cd(y[nxt], ref)
            agrees = abs(cd(y[nxt], y[i])) <= 25                        # the next detection is near this one
            swing = np.sign(dn) == np.sign(d) and abs(dn) >= abs(d) - 10 and abs(cd(y[nxt], y[i])) < 70   # or further along the same swing
            if not (agrees or swing) or abs(dn) < 20: continue
        if abs(fw[i] / np.median(fw[max(0, i - 24):i + 25]) - 1) > .35: continue       # a bigger / smaller face is someone else
        keep.append(i); yu.append(yu[-1] + d)
    keep = np.array(keep); t, p, fw = t[keep], p[keep], fw[keep]; yu = np.array(yu)
    tg = np.arange(-1, du + 1, 0.01)
    Y = np.interp(tg, t, yu); P = np.interp(tg, t, p); FW = np.interp(tg, t, fw)
    _raw[(clip, who)] = Y.copy()                                        # v2i: unsmoothed path for shots that must stay locked on him
    yf, ys = gs(Y, 0.30), gs(Y, 1.1)
    m = np.abs(np.gradient(gs(Y, 0.5), 0.01)); w = gs(np.clip((m - 4) / 14, 0, 1), 0.4)
    Yc = gs(w * yf + (1 - w) * ys, 0.12)
    pf, ps = gs(P, 0.5), gs(P, 1.4); Pc = gs(w * pf + (1 - w) * ps, 0.15)
    FWc = gs(FW, 1.5)
    # glide path for the wide sizes (FULL / WIDE): heavy smoothing, but never more than LAG deg behind Dan,
    # so the background no longer whips with every swing of the stick (Dan: "weird motion", "choppy")
    _paths[(clip, who)] = (tg, Yc, Pc, FWc); return _paths[(clip, who)]
_glide = {}
def glide(clip, LAG=28.0, who="all"):
    """FULL keeps up to 28 deg of lag (its frame is ~160 deg wide); the rectilinear wide sizes keep Dan nearer the centre (14)"""
    if (clip, LAG, who) not in _glide:
        tg, Yc, Pc, FWc = camera_path(clip, who); Ys = gs(Yc, 1.6 if LAG > 20 else 1.1)
        for _ in range(6): Ys = gs(Yc + np.clip(Ys - Yc, -LAG, LAG), 0.35)
        _glide[(clip, LAG, who)] = (Ys, gs(Pc, 1.6))
    return _glide[(clip, LAG, who)]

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
_trk = {}
def pov_yaw(clip):
    if clip not in _pov:
        tg, Y, P, FWc = camera_path(clip); _pov[clip] = gs(Y, 1.2) + 180.0
    return _pov[clip]
def params(sh, k):
    """yaw, pitch, hfov for frame k of a shot (k0/nf: this piece starts k0 frames into a parent shot of nf frames)"""
    kk = k + sh.get("k0", 0); n = sh.get("nf", sh["n"]); tr = sh["a"] + kk / FPS; tt = kk / FPS
    if sh["mode"] == "pov":                  # v2b: one direction for the whole shot (no pan as he turns), a slow push only
        tg, Y, P, FWc = camera_path(sh["clip"]); tm = sh["a"] + sh.get("nf", sh["n"]) / FPS / 2
        i = int(np.clip(round((tm + 1) / 0.01), 0, len(tg) - 1))
        u = ease(k / max(sh["n"] - 1, 1)); return float(pov_yaw(sh["clip"])[i]), sh["pitch"], sh["fov"] - 5 * u
    e0, e1 = sh.get("ease", (0, 1)); x = ease(((kk / max(n - 1, 1)) - e0) / max(e1 - e0, 1e-6))
    fov = sh["fov0"] + (sh["fov1"] - sh["fov0"]) * x
    if sh["mode"] == "fixed":
        if sh.get("trk"):        # v2j: a held view locked on its subject (smoothed drift track, full/qa/shop_track.json)
            if sh["trk"] not in _trk: _trk[sh["trk"]] = json.load(open(sh["trk"]))
            T_ = _trk[sh["trk"]][min(kk, len(_trk[sh["trk"]]) - 1)]
            return sh["yaw0"] + (sh["yaw1"] - sh["yaw0"]) * x + T_[1], sh["pitch"] + T_[2], fov
        return sh["yaw0"] + (sh["yaw1"] - sh["yaw0"]) * x, sh["pitch"], fov
    who = sh.get("who", "all")
    tg, Y, P, FWc = camera_path(sh["clip"], who); i = int(np.clip(round((tr + 1) / 0.01), 0, len(tg) - 1))
    if sh.get("proj") == "stereo":           # FULL: the whole of Dan; the camera stays level (straight horizon, upright verticals),
        hu = sh["hu0"] + (sh["hu1"] - sh["hu0"]) * x          # the frame slides down so head to legs fit; cap 20 deg of headroom
        Ys, Ps = glide(sh["clip"], sh.get("lag", 28.0), who)      # v2c: per-shot tighter follow where he turns fast
        top = 2 * np.tan(np.radians(max(Ps[i], P[i]) + 1.05 * FWc[i] + sh.get("hroom", 13)) / 2)     # headroom follows a quick lean too (never cut the head)
        if sh.get("lock"): return float(sh["lock"][0]), 0.0, ("level", round(hu, 3), round(float(sh["lock"][1] - hu / 2), 3))   # r3: held framing, no follow-pan
        return float(Ys[i] + sh.get("dyaw0", 0)), 0.0, ("level", round(hu, 3), round(float(top - hu / 2), 3))
    if sh.get("glide"): Y = glide(sh["clip"], sh.get("lag", 14.0), who)[0]
    if sh.get("tight"): Y = gs(_raw[(sh["clip"], who)], sh["tight"])      # v2i: light smoothing only - Dan centred every frame
    head = sh["head0"] + (sh["head1"] - sh["head0"]) * x
    if not sh.get("nofit"): fov = float(np.clip(fov * (FWc[i] / 15.5) ** 0.5, fov - 8, min(fov + 8, 116)))     # same apparent size when the stick comes closer (Temple singles: fixed fov keeps the other man out)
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
    if sh.get("lock"): return float(sh["lock"][0]), float(sh["lock"][1]), fov       # r3: held framing, no follow-pan
    if w > 0:
        d = (sh["look_yaw"] - dan_yaw + 180) % 360 - 180
        return dan_yaw + w * d, (1 - w) * dan_pitch + w * sh.get("look_pitch", 2.0), fov
    return dan_yaw, dan_pitch, fov

def render_shot(sh, out, W=3840, H=2160):
    st = OFF[sh["clip"]]["start"] + sh["a"] + sh.get("k0", 0) / FPS
    dec = subprocess.Popen([FF, "-v", "error", "-hwaccel", "videotoolbox", "-ss", f"{st:.4f}", "-i", X, "-vf", "fps=30",
                            "-frames:v", str(sh["n"]), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=EW * EH * 3)
    enc = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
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
        img = remap(last, W, H, fov, yaw, pitch, sh.get("proj", "rect"))
        # fast virtual pans only: a continuous horizontal blur of half the frame-to-frame travel (180-degree shutter).
        # (the old 5-copy blur stacked visible ghost copies: Dan saw it as choppy and hazy)
        ppd = W / (fov if not isinstance(fov, tuple) else 150.0)          # pixels per degree near the centre
        L = int(round(abs(v) * ppd * 0.5))
        if L >= 4 and not sh.get("nb"):      # r6 (Dan 8:20): solo follows get no synthetic blur - it smeared him while the camera followed his turn
            L = min(L, 120); k = np.zeros((1, L), np.float32); k[0, :] = 1.0 / L
            img = cv2.filter2D(img, -1, k, borderType=cv2.BORDER_REPLICATE)
        enc.stdin.write(img.tobytes())
    enc.stdin.close(); enc.wait(); dec.kill()
    return out

def render_broll(sh, out):
    subprocess.run([FF, "-v", "error", "-y", "-ss", f"{sh['ss']:.3f}", "-i", sh["src"], "-vf", "fps=30,scale=3840:2160:flags=lanczos,setsar=1" + sh.get("grade", ""),
                    "-frames:v", str(sh["n"]), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", out], check=True)

def render_card(sh, out):
    """foreshadow: the inner view in a centred rounded card with a soft shadow on a white mesh (reads as a flash-forward)"""
    inner = dict(sh["inner"]); inner["n"] = sh["n"]; tmp = out.replace(".mp4", "_inner.mp4")
    render_shot(inner, tmp, W=2688, H=1512)
    subprocess.run([FF, "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-i", WD + "full/mg2/mesh_bg.png", "-i", tmp, "-loop", "1", "-framerate", "30", "-i", WD + "full/mg2/card_mask.png",
                    "-filter_complex", "[2:v]alphaextract[m];[1:v][m]alphamerge[c];[0:v][c]overlay=576:304:shortest=1,format=yuv420p[v]", "-map", "[v]",
                    "-frames:v", str(sh["n"]), "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", out], check=True)
    os.remove(tmp)

if __name__ == "__main__":
    shots = json.load(open(sys.argv[1])); idx = [int(i) for i in sys.argv[2:]] or range(len(shots))
    for i in idx:
        sh = shots[i]; out = sh.get("file_out", sh.get("file"))
        if sh["mode"] == "broll": render_broll(sh, out)
        else: render_shot(sh, out)
        print("shot", i, out, flush=True)
