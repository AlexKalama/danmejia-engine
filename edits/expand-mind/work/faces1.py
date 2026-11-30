"""faces1.py : YuNet faces once a second over the whole raw (1920x1080 decode). Locked camera: left = Dan, right = Luang Pi Peem.
-> faces.json {"dan": [[t, cx, cy, w], ...], "lp": [...]} in 4K pixels"""
import json, subprocess, numpy as np, cv2
FF = "/Users/aktorking/.local/bin/ffmpeg"; W, H = 1920, 1080
det = cv2.FaceDetectorYN.create("/Users/aktorking/.ai-video-editor/models/yunet.onnx", "", (W, H), 0.5)
p = subprocess.Popen([FF, "-v", "error", "-i", "../raw/IMG_4949.MOV", "-vf", f"fps=1,scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
out = {"dan": [], "lp": []}; t = 0
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    img = np.frombuffer(b, np.uint8).reshape(H, W, 3); _, fs = det.detect(img)
    for f in (fs if fs is not None else []):
        x, y, w, h = f[:4]; cx = (x + w / 2) * 2; cy = (y + h / 2) * 2
        if w < 12: continue
        out["dan" if cx < 1950 else "lp"].append([t + .5, round(float(cx)), round(float(cy)), round(float(w) * 2)])
    t += 1
json.dump(out, open("faces.json", "w"))
for k, v in out.items():
    a = np.array(v); print(k, len(v), "cx med %d [%d..%d]" % (np.median(a[:, 1]), np.percentile(a[:, 1], 5), np.percentile(a[:, 1], 95)),
                         "cy med %d [%d..%d]" % (np.median(a[:, 2]), np.percentile(a[:, 2], 5), np.percentile(a[:, 2], 95)), "w %d" % np.median(a[:, 3]))
