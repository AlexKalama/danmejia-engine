"""Framing test: old ladder vs pulled-out ladder, real camera path, a few moments across clips -> ftest/pullout.jpg"""
import json, subprocess, numpy as np, cv2, reframe as R
pts = [("05", 22.0), ("07", 50.0), ("08", 30.0), ("12", 120.0), ("02", 30.0), ("04", 150.0)]
ladders = [("NOW", [104, 88, 74]), ("OUT", [114, 100, 88])]
rows = []
for clip, t in pts:
    st = R.OFF[clip]["start"] + t
    raw = subprocess.run([R.FF, "-v", "error", "-ss", f"{st:.3f}", "-i", R.X, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    eq = np.frombuffer(raw, np.uint8).reshape(R.EH, R.EW, 3)
    row = []
    for name, lad in ladders:
        for f in lad:
            head = .36 + (lad[0] - f) / (lad[0] - lad[2]) * .04
            sh = dict(clip=clip, a=t, n=1, mode="dan", fov0=f, fov1=f, head0=head, head1=head)
            yaw, pitch, fov = R.params(sh, 0)
            im = R.remap(eq, 960, 540, fov, yaw, pitch)
            cv2.putText(im, f"{clip} {name} {f} ({fov:.0f})", (12, 30), cv2.FONT_HERSHEY_SIMPLEX, .8, (0, 255, 255), 2)
            row.append(im)
    rows.append(np.hstack(row))
g = np.vstack(rows); g = cv2.resize(g, (g.shape[1] // 2, g.shape[0] // 2), interpolation=cv2.INTER_AREA)
cv2.imwrite("ftest/pullout.jpg", g, [cv2.IMWRITE_JPEG_QUALITY, 88]); print(g.shape)
