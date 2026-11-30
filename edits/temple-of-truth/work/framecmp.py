"""A/B stills: the same moments as FULL at the current width (hu 2.5) and two tighter full-body widths."""
import json, subprocess, numpy as np, cv2, proj, reframe as R
S = json.load(open("full/shots.json")); FPS = 30.0
rows = []
for T in (10.0, 45.0, 104.0, 80.0):
    sh = next(s for s in S if s["t0"] <= T < s["t0"] + s["n"] / FPS); k = int(round((T - sh["t0"]) * FPS))
    st = R.OFF[sh["clip"]]["start"] + sh["a"] + (sh.get("k0", 0) + k) / FPS
    b = subprocess.run([proj.ffmpeg, "-v", "error", "-ss", f"{st:.3f}", "-i", proj.export_360, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    eq = np.frombuffer(b, np.uint8).reshape(2880, 5760, 3); tiles = []
    for hu in (2.5, 2.15, 1.9):
        s2 = dict(sh, hu0=hu, hu1=hu, proj="stereo", size="FULL")
        y, p, f = R.params(s2, k); img = R.remap(eq, 960, 540, f, y, p, "stereo")
        cv2.putText(img, f"t{T:.0f} {sh.get('who')} width {hu}", (14, 34), cv2.FONT_HERSHEY_SIMPLEX, .9, (0, 230, 255), 2); tiles.append(img)
    rows.append(np.hstack(tiles))
cv2.imwrite("qa/framecmp.jpg", np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 82]); print("ok")
