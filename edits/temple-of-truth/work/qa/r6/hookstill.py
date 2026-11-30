import sys, json, subprocess, numpy as np, cv2
sys.argv = ["hook4.py", "none"]
import hook4 as H, reframe as R
S = H.shot_specs(); rows = []
for sh in S[:2]:
    row = []
    for k in (0, sh["n"] // 3, 2 * sh["n"] // 3, sh["n"] - 2):
        st = R.OFF[sh["clip"]]["start"] + sh["a"] + k / R.FPS
        raw = subprocess.run([R.FF, "-v", "error", "-ss", f"{st:.3f}", "-i", R.X, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        eq = np.frombuffer(raw, np.uint8).reshape(R.EH, R.EW, 3)
        y, p, f = R.params(sh, k); im = R.remap(eq, 480, 270, f, y, p, sh.get("proj", "rect")).copy()
        cv2.putText(im, f"{sh['clip']} {sh['a']:.2f} k{k} hu{sh['hu0']}", (6, 20), 0, .5, (0, 255, 255), 2); row.append(im)
    rows.append(np.hstack(row))
cv2.imwrite("qa/r6/hook_r7.jpg", np.vstack(rows)); print([(s["clip"], s["a"], s["n"], s["hu0"], s["lock"]) for s in S])
