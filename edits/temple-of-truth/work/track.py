"""(Temple: also writes faces_<tag>.json = every face per sample [t,[[yaw,pitch,fw,score],..]] for two-person framing)
Find Dan's head in the FlowState equirect export: 4 fps, YuNet on a wrap-padded 2880x960 frame. Out: track_raw.json [[t, yaw_deg, pitch_deg, face_w_deg, score] or [t,None..]]"""
import sys, json, subprocess, numpy as np, cv2, proj
sys.path.insert(0, proj.face_py_dir)
import face as FACE
X = proj.export_360
W, H, PAD, FPS = 1440, 720, 360, 4
T0, T1, TAG = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
det = FACE.detector(W + 2 * PAD, H); det.setScoreThreshold(0.55)
p = subprocess.Popen([proj.ffmpeg, "-v", "error", "-hwaccel", "videotoolbox", "-ss", str(T0), "-t", str(T1 - T0), "-i", X, "-vf", f"fps={FPS},scale={W}:{H}",
                      "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
out = []; allf = []; i = 0; prev = None
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    img = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    pad = np.concatenate([img[:, -PAD:], img, img[:, :PAD]], axis=1)
    _, fs = det.detect(pad)
    best = None; fl = []
    for q in (fs if fs is not None else []):
        x, y, w, h, sc = float(q[0]), float(q[1]), float(q[2]), float(q[3]), float(q[-1])
        cx = (x + w / 2 - PAD) % W; cy = y + h / 2
        if cy < H * 0.15 or cy > H * 0.7: continue
        yaw = cx / W * 360 - 180; pitch = 90 - cy / H * 180; fw = w / W * 360
        if fw > 2.0: fl.append([round(yaw, 2), round(pitch, 2), round(fw, 2), round(sc, 3)])
        # Dan = biggest face (closest to the camera); prefer continuity with the previous pick
        key = fw * 3 - (min(abs(yaw - prev), 360 - abs(yaw - prev)) / 30 if prev is not None else 0)
        if best is None or key > best[0]: best = (key, yaw, pitch, fw, sc)
    t = T0 + i / FPS
    allf.append([round(t, 3), fl])
    if best and best[3] > 3.0:
        out.append([round(t, 3), round(best[1], 2), round(best[2], 2), round(best[3], 2), round(best[4], 3)]); prev = best[1]
    else: out.append([round(t, 3), None, None, None, 0])
    i += 1
    if i % 400 == 0: print(round(t), flush=True); json.dump(out, open( f"track_{TAG}.json", "w"))
json.dump(allf, open(f"faces_{TAG}.json", "w")); json.dump(out, open( f"track_{TAG}.json", "w")); print("TRACK-DONE", i, flush=True)
