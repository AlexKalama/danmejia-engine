"""r3 QA stills: frames of the NEW shots.json at raw-clip moments -> qa/r3_<name>.jpg (6 frames across each window)"""
import json, subprocess, sys, numpy as np, cv2, reframe as R
S = json.load(open("full/shots.json")); FPS = 30.0
def raw_frame(clip, t):
    st = R.OFF[clip]["start"] + t
    b = subprocess.run([R.FF, "-v", "error", "-ss", f"{st:.3f}", "-i", R.X, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(R.EH, R.EW, 3)
def shot_at(clip, t):
    for i, sh in enumerate(S):
        if sh["mode"] in ("dan", "fixed") and sh.get("clip") == clip:
            a = sh["a"] + sh.get("k0", 0) / FPS
            if a <= t < a + sh["n"] / FPS: return i, sh, int(round((t - a) * FPS))
    return None, None, None
for arg in sys.argv[1:]:
    name, clip, t0, t1 = arg.split(":"); t0, t1 = float(t0), float(t1); tiles = []
    for t in np.linspace(t0, t1, 6):
        i, sh, k = shot_at(clip, t)
        if sh is None: tiles.append(np.zeros((270, 480, 3), np.uint8)); continue
        y, p, f = R.params(sh, k); im = R.remap(raw_frame(clip, t), 480, 270, f, y, p, sh.get("proj", "rect")).copy()
        cv2.putText(im, f"{i} {sh.get('who','')} {t:.1f}", (6, 20), cv2.FONT_HERSHEY_SIMPLEX, .55, (0, 255, 255), 2); tiles.append(im)
    cv2.imwrite(f"qa/r3_{name}.jpg", np.vstack([np.hstack(tiles[:3]), np.hstack(tiles[3:])])); print(name)
