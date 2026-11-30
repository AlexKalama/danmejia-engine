"""Temple identity pass: 2 fps over the talk clips (05-08) at 2880x1440, YuNet faces (wrap-padded), and per face an
appearance score: BEARD (lower face darker than the cheeks; Ash has a beard, Dan is clean-shaven) and HAT (bright white
above the brow: Ash's hard hat in the hall). Out: idfeat.json [[t, [[yaw, pitch, fw, score, beard, hat], ..]], ..]"""
import sys, json, subprocess, numpy as np, cv2, proj
sys.path.insert(0, proj.face_py_dir)
import face as FACE
OFF = json.load(open("export_offsets.json"))
W, H, PAD, FPS = 2880, 1440, 600, 2
det = FACE.detector(W + 2 * PAD, H); det.setScoreThreshold(0.6)
clips = sys.argv[1:] or ["05", "06", "07", "08"]
out = []
for c in clips:
    st, du = OFF[c]["start"], OFF[c]["dur"]
    p = subprocess.Popen([proj.ffmpeg, "-v", "error", "-hwaccel", "videotoolbox", "-ss", f"{st:.3f}", "-t", f"{du:.3f}", "-i", proj.export_360,
                          "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    i = 0
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        img = np.frombuffer(b, np.uint8).reshape(H, W, 3); pad = np.concatenate([img[:, -PAD:], img, img[:, :PAD]], axis=1)
        g = cv2.cvtColor(pad, cv2.COLOR_BGR2GRAY).astype(np.float32)
        _, fs = det.detect(pad); fl = []
        for q in (fs if fs is not None else []):
            x, y, w, h, sc = [float(v) for v in (q[0], q[1], q[2], q[3], q[-1])]
            if w < 40: continue
            cx = (x + w / 2 - PAD) % W; cy = y + h / 2
            yaw = cx / W * 360 - 180; pitch = 90 - cy / H * 180; fw = w / W * 360
            X0, X1 = int(x + .25 * w), int(x + .75 * w)
            cheek = g[int(y + .45 * h):int(y + .62 * h), X0:X1]; chin = g[int(y + .80 * h):int(y + 1.02 * h), X0:X1]
            top = pad[max(int(y - .45 * h), 0):int(y + .05 * h), int(x + .15 * w):int(x + .85 * w)]
            beard = float(cheek.mean() - chin.mean()) / max(float(cheek.mean()), 1) if cheek.size and chin.size else 0.0
            if top.size:
                hsv = cv2.cvtColor(top, cv2.COLOR_BGR2HSV); hat = float(((hsv[..., 2] > 200) & (hsv[..., 1] < 45)).mean())
            else: hat = 0.0
            fl.append([round(yaw, 2), round(pitch, 2), round(fw, 2), round(sc, 3), round(beard, 3), round(hat, 3)])
        out.append([round(st + i / FPS, 3), fl]); i += 1
    print("done", c, i, flush=True)
json.dump(out, open("idfeat.json", "w"))
