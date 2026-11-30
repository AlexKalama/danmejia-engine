"""faces.py a b : YuNet face boxes on both cameras over CLV time [a, b] at 5 fps (sequential read). ire time = clv + OFF(t)."""
import sys, json, cv2, numpy as np, subprocess
OFF = lambda t: 3.0436 - 0.0000053 * t
a, b = float(sys.argv[1]), float(sys.argv[2]); out = sys.argv[3]
det = cv2.FaceDetectorYN.create("/Users/aktorking/.ai-video-editor/models/yunet.onnx", "", (960, 540), 0.6)
res = {}
for cam, f, sh in (("clv", "raw/CLV2-2110.MP4", 0.0), ("ire", "raw/ireA2223.MP4", None)):
    t0 = a + (OFF(a) if sh is None else 0)
    p = subprocess.Popen([ "ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", f, "-t", f"{b - a:.3f}", "-vf", "fps=5,scale=960:540", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    rows = []; k = 0
    while True:
        buf = p.stdout.read(960 * 540 * 3)
        if len(buf) < 960 * 540 * 3: break
        img = np.frombuffer(buf, np.uint8).reshape(540, 960, 3)
        _, d = det.detect(img)
        if d is not None and len(d):
            d = max(d, key=lambda r: r[2] * r[3]); x, y, w, h = [float(v) * 2 for v in d[:4]]
            rows.append([round(a + k / 5, 2), round(x + w / 2, 1), round(y + h / 2, 1), round(w, 1), round(h, 1)])
        else: rows.append([round(a + k / 5, 2), None, None, None, None])
        k += 1
    res[cam] = rows
    v = np.array([r[1:] for r in rows if r[1] is not None])
    print(cam, len(rows), "frames, found", len(v), "median cx cy w h", np.median(v, 0).round(1), "p5/p95 cx", np.percentile(v[:, 0], [5, 95]).round(0))
json.dump(res, open(out, "w"))
