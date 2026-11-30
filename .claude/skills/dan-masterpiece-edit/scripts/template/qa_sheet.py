"""Contact sheets of the 360 shots (first / middle / last frame each) at preview size -> full/qa/sheet_NN.jpg"""
import json, os, subprocess, sys, numpy as np, cv2, reframe as R
shots = json.load(open("full/shots.json")); os.makedirs("full/qa", exist_ok=True)
tiles = []
def frame(sh, k):
    st = R.OFF[sh["clip"]]["start"] + sh["a"] + (sh.get("k0", 0) + k) / R.FPS
    raw = subprocess.run([R.FF, "-v", "error", "-ss", f"{st:.3f}", "-i", R.X, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    eq = np.frombuffer(raw, np.uint8).reshape(R.EH, R.EW, 3); y, p, f = R.params(sh, k)
    return R.remap(eq, 640, 360, f, y, p)
for i, sh in enumerate(shots):
    if sh["mode"] == "broll": continue
    row = []
    for k in (0, sh["n"] // 2, sh["n"] - 1):
        im = frame(sh, k).copy(); cv2.putText(im, f"{i} {sh['mode']} {sh.get('size','')} {sh['t0']+k/R.FPS:.1f}s", (8, 24), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 255, 255), 2); row.append(im)
    tiles.append(np.hstack(row))
    if len(tiles) == 12 or i == len(shots) - 1:
        g = np.vstack(tiles); n = len(__import__("glob").glob("full/qa/sheet_*.jpg")); cv2.imwrite(f"full/qa/sheet_{n:02d}.jpg", g, [cv2.IMWRITE_JPEG_QUALITY, 80]); tiles = []; print("sheet", n, flush=True)
if tiles: g = np.vstack(tiles); n = len(__import__("glob").glob("full/qa/sheet_*.jpg")); cv2.imwrite(f"full/qa/sheet_{n:02d}.jpg", g, [cv2.IMWRITE_JPEG_QUALITY, 80])
