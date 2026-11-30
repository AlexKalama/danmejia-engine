"""yawtest.py N t0 yaw1,yaw2,... : stills (start/mid/end) of the Short's shot at t0 with each candidate lock yaw -> /tmp/claude-501/yawtest.jpg"""
import sys, json, subprocess, numpy as np, cv2
sys.path.insert(0, "."); import reframe as R
N, T0, YS = sys.argv[1], float(sys.argv[2]), [float(x) for x in sys.argv[3].split(",")]
sh0 = next(s for s in json.load(open(f"shorts/s{N}/shots.json")) if abs(s["t0"] - T0) < .05)
rows = []
for yw in YS:
    sh = dict(sh0); sh["lock"] = [yw, sh0.get("lock", [0, .85])[1]]; tiles = []
    if len(sys.argv) > 4: sh["hu0"] = sh["hu1"] = float(sys.argv[4])
    for k in (0, sh["n"] // 2, sh["n"] - 1):
        st = R.OFF[sh["clip"]]["start"] + sh["a"] + k / 30
        b = subprocess.run([R.FF, "-v", "error", "-ss", f"{st:.3f}", "-i", R.X, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        eq = np.frombuffer(b, np.uint8).reshape(R.EH, R.EW, 3); y, p, f = R.params(sh, k); img = R.remap(eq, 1080, 1920, f, y, p, sh.get("proj", "rect"))
        img = cv2.resize(img, (270, 480), interpolation=cv2.INTER_AREA); cv2.putText(img, f"{yw:.0f} k{k}", (6, 22), 0, .6, (0, 255, 255), 2); tiles.append(img)
    rows.append(np.hstack(tiles))
cv2.imwrite("/tmp/claude-501/yawtest.jpg", np.vstack(rows)); print(sh0["size"], sh0.get("lock"), sh0["hu0"], sh0["n"])
