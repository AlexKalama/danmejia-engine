"""Measure framing of the reference edits: match each frame to the locked wide shot (background features) -> zoom s and centre."""
import cv2, numpy as np, glob, json, sys
wide = cv2.imread("qa/raw_1500.jpg", cv2.IMREAD_GRAYSCALE)  # 960x540 raw wide shot
orb = cv2.ORB_create(4000); kw, dw = orb.detectAndCompute(wide, None); bf = cv2.BFMatcher(cv2.NORM_HAMMING)
def meas(path):
    im = cv2.imread(path, cv2.IMREAD_GRAYSCALE); k, d = orb.detectAndCompute(im, None)
    if d is None or len(k) < 30: return None
    m = bf.knnMatch(dw, d, k=2); good = [a for a, b in (x for x in m if len(x) == 2) if a.distance < 0.72 * b.distance]
    if len(good) < 25: return None
    src = np.float32([kw[g.queryIdx].pt for g in good]); dst = np.float32([k[g.trainIdx].pt for g in good])
    M, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=3.0)
    if M is None or inl.sum() < 20: return None
    s = float(np.hypot(M[0, 0], M[1, 0])); tx, ty = float(M[0, 2]), float(M[1, 2])
    cx = (480 - tx) / s / 960; cy = (270 - ty) / s / 540      # centre of the visible window, as a fraction of the wide frame
    return dict(z=round(s, 3), cx=round(cx, 3), cy=round(cy, 3), inl=int(inl.sum()))
out = {}
for v in ("v1", "v2"):
    res = []
    for i, p in enumerate(sorted(glob.glob(f"refframes/{v}/f*.jpg"))): res.append(dict(t=i, **(meas(p) or {})))
    out[v] = res
json.dump(out, open("framing.json", "w"))
for v in out:
    ok = [r for r in out[v] if "z" in r]; print(v, "frames", len(out[v]), "matched (talking shots)", len(ok), "B-roll/other", len(out[v]) - len(ok))
