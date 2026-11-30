"""shotpeek.py N t0,t0,... : start/mid/end stills of those shots as planned (shots.json) -> /tmp/claude-501/peek.jpg"""
import sys, json, subprocess, numpy as np, cv2
sys.path.insert(0, "."); import reframe as R
N = sys.argv[1]; TS = [float(x) for x in sys.argv[2].split(",")]; S = json.load(open(f"shorts/s{N}/shots.json")); rows = []
for T0 in TS:
    sh = next(s for s in S if abs(s["t0"] - T0) < .05); tiles = []
    if len(sys.argv) > 3 and sys.argv[3] == "follow": sh = dict(sh); sh.pop("lock", None); sh.update(who="all", lag=5.0, nb=True, hroom=30, dyaw0=float(sys.argv[4]) if len(sys.argv) > 4 else 0)
    for k in (0, sh["n"] // 2, sh["n"] - 1):
        st = R.OFF[sh["clip"]]["start"] + sh["a"] + k / 30
        b = subprocess.run([R.FF, "-v", "error", "-ss", f"{st:.3f}", "-i", R.X, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        eq = np.frombuffer(b, np.uint8).reshape(R.EH, R.EW, 3); y, p, f = R.params(sh, k); img = R.remap(eq, 1080, 1920, f, y, p, sh.get("proj", "rect"))
        img = cv2.resize(img, (180, 320), interpolation=cv2.INTER_AREA); cv2.putText(img, f"{T0} {sh.get('size')} {sh['lock'][0] % 360 if sh.get('lock') else -1:.0f}", (4, 16), 0, .45, (0, 255, 255), 1); tiles.append(img)
    rows.append(np.hstack(tiles))
while len(rows) % 2: rows.append(np.zeros_like(rows[0]))
cv2.imwrite("/tmp/claude-501/peek.jpg", np.vstack([np.hstack(rows[i:i + 2]) for i in range(0, len(rows), 2)]))
