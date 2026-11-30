"""stills of the planned shots at given body times (exact planned parameters) -> qa/framecheck.jpg"""
import json, subprocess, sys, numpy as np, cv2, proj, reframe as R
S = json.load(open("full/shots.json")); FPS = 30.0
Ts = [float(x) for x in sys.argv[1:]]; tiles = []
for T in Ts:
    sh = next(s for s in S if s["t0"] <= T < s["t0"] + s["n"] / FPS); k = int(round((T - sh["t0"]) * FPS))
    if sh["mode"] not in ("dan", "fixed"): continue
    st = R.OFF[sh["clip"]]["start"] + sh["a"] + (sh.get("k0", 0) + k) / FPS
    b = subprocess.run([proj.ffmpeg, "-v", "error", "-ss", f"{st:.3f}", "-i", proj.export_360, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    eq = np.frombuffer(b, np.uint8).reshape(2880, 5760, 3); y, p, f = R.params(sh, k)
    img = R.remap(eq, 640, 360, f, y, p, sh.get("proj", "rect"))
    cv2.putText(img, f"{T:.0f}s {sh.get('who')} {sh.get('size')} {sh.get('fov0','')}", (10, 26), cv2.FONT_HERSHEY_SIMPLEX, .65, (0, 230, 255), 2); tiles.append(img)
while len(tiles) % 4: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite("qa/framecheck.jpg", np.vstack([np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)]), [cv2.IMWRITE_JPEG_QUALITY, 82]); print("ok", len(tiles))
