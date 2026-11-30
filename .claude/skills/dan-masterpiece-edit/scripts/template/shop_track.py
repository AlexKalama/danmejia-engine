"""v2j: lock the held stall shot (clip 08, raw 39.72 + 17 s). Track the stall's drift in the view (phase correlation on the
stall half of the frame, 6 fps), turn pixels into degrees, smooth (sigma 0.8 s) -> full/qa/shop_track.json [[k, dyaw, dpitch], ...]"""
import json, subprocess, numpy as np, cv2, reframe as R
# PROJECT: Shanghai-only (clip 08 at raw 39.72 s). Re-point CLIP/RAW_A at any long held "turn" view that must stay locked on a subject,
# and add the matching sh["trk"] line in full_shots.py
S = json.load(open("full/shots.json")); sh = next(s for s in S if s["mode"] == "fixed" and s["clip"] == "08" and abs(s["a"] - 39.72) < .05)
W, H, FOV, STEP = 640, 360, 98.0, 5
st = R.OFF["08"]["start"] + sh["a"]; EW2, EH2 = 2880, 1440
dec = subprocess.Popen([R.FF, "-v", "error", "-ss", f"{st:.4f}", "-i", R.X, "-vf", f"fps=30,select='not(mod(n\\,{STEP}))',scale={EW2}:{EH2}", "-vsync", "0",
                        "-frames:v", str(sh["n"] // STEP + 1), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
ppd = W / FOV; prev = None; acc = np.zeros(2); out = []; k = 0
win = np.outer(np.hanning(H), np.hanning(W // 2 + 60)).astype(np.float32)
while True:
    b = dec.stdout.read(EW2 * EH2 * 3)
    if len(b) < EW2 * EH2 * 3: break
    eq = np.frombuffer(b, np.uint8).reshape(EH2, EW2, 3)
    y, p, f = sh["yaw0"] + acc[0], sh["pitch"] + acc[1], FOV
    img = R.remap(eq, W, H, f, y, p, "rect")
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)[:, W // 2 - 60:]      # the stall half
    if prev is not None:
        (dx, dy), resp = cv2.phaseCorrelate(prev, g, win)
        if resp > .05: acc += np.array([dx / ppd, -dy / ppd])   # content moved right -> turn right
    # re-render at the corrected direction to use as the next reference (no drift build-up)
    img = R.remap(eq, W, H, f, sh["yaw0"] + acc[0], sh["pitch"] + acc[1], "rect")
    prev = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)[:, W // 2 - 60:]
    out.append([k, float(acc[0]), float(acc[1])]); k += STEP
dec.kill()
a = np.array(out); ks = np.arange(sh["n"])
dy_ = np.interp(ks, a[:, 0], a[:, 1]); dp_ = np.interp(ks, a[:, 0], a[:, 2])
def gs(x, s):
    r = int(3 * s); w = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); w /= w.sum(); return np.convolve(np.pad(x, r, mode="edge"), w, mode="valid")
dy_ = gs(dy_, 24); dp_ = gs(dp_, 24)
json.dump([[int(k_), round(float(u), 3), round(float(v), 3)] for k_, u, v in zip(ks, dy_, dp_)], open("full/qa/shop_track.json", "w"))
print("tracked", len(out), "yaw drift", round(float(dy_.min()), 1), round(float(dy_.max()), 1), "pitch drift", round(float(dp_.min()), 1), round(float(dp_.max()), 1))
