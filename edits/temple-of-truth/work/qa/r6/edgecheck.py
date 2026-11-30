"""r6 (Dan: never half a face out of frame): stills of every 360 shot (5 per shot) from the export with the shot's own camera,
YuNet faces; flag any face whose box crosses the left/right/top edge. Out: qa/r6/edge.json + qa/r6/edge_NN.jpg of the flagged frames"""
import json, os, subprocess, sys, numpy as np, cv2, reframe as R
PRE = 19.4333; W, H = 960, 540
S = json.load(open("full/shots.json"))
det = cv2.FaceDetectorYN.create(os.path.expanduser("~/.ai-video-editor/models/yunet.onnx"), "", (W, H), 0.6, 0.3, 50)
only = set(sys.argv[1:])
def frame(sh, k):      # from the rendered shot file (fast), frame k
    raw = subprocess.run([R.FF, "-v", "error", "-ss", f"{k / R.FPS:.3f}", "-i", sh["file_out"], "-frames:v", "1", "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3)
flags = []; tiles = []
for i, sh in enumerate(S):
    if sh["mode"] != "dan": continue
    if only and sh["file_out"] not in only: continue
    if not os.path.exists(sh["file_out"]): print("skip (not rendered)", i); continue
    for k in sorted(set([1, sh["n"] // 4, sh["n"] // 2, 3 * sh["n"] // 4, sh["n"] - 2])):
        im = frame(sh, k); _, F = det.detect(im)
        bad = []
        for f in (F if F is not None else []):
            x, y, w, h = f[:4]
            if x < 2 or x + w > W - 2 or y < 2: bad.append([round(float(v)) for v in (x, y, w, h)] + [round(float(f[-1]), 2)])
        if bad:
            t = sh["t0"] + k / R.FPS + PRE
            flags.append(dict(i=i, t=round(t, 2), k=k, faces=bad, file=sh["file_out"]))
            im = im.copy(); cv2.putText(im, f"{i} {int(t//60)}:{t%60:05.2f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, .9, (0, 255, 255), 2)
            for b in bad: cv2.rectangle(im, (b[0], b[1]), (b[0] + b[2], b[1] + b[3]), (0, 0, 255), 3)
            tiles.append(cv2.resize(im, (480, 270)))
    print(i, len(flags), flush=True)
json.dump(flags, open("qa/r6/edge.json", "w"), indent=0)
for n in range(0, len(tiles), 16):
    g = tiles[n:n + 16]; g += [np.zeros_like(g[0])] * (-len(g) % 4)
    cv2.imwrite(f"qa/r6/edge_{n // 16:02d}.jpg", np.vstack([np.hstack(g[r:r + 4]) for r in range(0, len(g), 4)]))
print("EDGE-DONE", len(flags))
