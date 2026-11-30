"""contact sheet: for sample times, the view centred on track_dan / track_ash / track_pair (labels must not be swapped)"""
import json, subprocess, numpy as np, cv2, sys, proj, reframe
OFF = json.load(open("export_offsets.json")); T = {n: json.load(open(f"track_{n}.json")) for n in ("dan", "ash", "pair")}
def near(L, t):
    r = min((x for x in L if x[1] is not None), key=lambda x: abs(x[0] - t)); return r
rows = []
for c, ts in (("05", [15, 120, 250, 380, 520]), ("06", [30, 150, 260, 340]), ("07", [40, 150, 300]), ("08", [12])):
    for t in ts:
        te = OFF[c]["start"] + t
        b = subprocess.run([proj.ffmpeg, "-v", "error", "-ss", f"{te:.2f}", "-i", proj.export_360, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        eq = np.frombuffer(b, np.uint8).reshape(2880, 5760, 3)
        tiles = []
        for n, fov in (("dan", 60), ("ash", 60), ("pair", 110)):
            r = near(T[n], te); img = reframe.remap(eq, 640, 360, fov, r[1], r[2] - 8)
            cv2.putText(img, f"{c}@{t} {n}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, .9, (0, 230, 255), 2); tiles.append(img)
        rows.append(np.hstack(tiles))
cv2.imwrite("qa/idcheck.jpg", np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 80]); print("ok")
