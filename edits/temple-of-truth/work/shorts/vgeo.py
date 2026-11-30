"""Temple vertical framing geometry: per-shot pair / single vertical specs from the Dan + Ash tracks (9:16, level stereographic)."""
import json, math, numpy as np, sys, os
WD = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, WD)
import reframe as R
ASPECT = 1080 / 1920
def cd(a, b): return ((a - b + 180) % 360) - 180
def track(clip, who, a, b):
    """raw-time window -> (yaw median, pitch, fw, yaw array) from reframe's smoothed path"""
    tg, Y, P, FW = R.camera_path(clip, who); i0 = int(np.clip(round((a + 1) / .01), 0, len(tg) - 1)); i1 = int(np.clip(round((b + 1) / .01), i0 + 1, len(tg)))
    return Y[i0:i1], P[i0:i1], FW[i0:i1]
def half_angle(hu): return math.degrees(2 * math.atan(hu * ASPECT / 2 / 2))
def hu_for(half): return 4 * math.tan(math.radians(half) / 2) / ASPECT
def top_of(P, FW, hroom): return 2 * math.tan(math.radians(float(np.percentile(P, 70) + 1.05 * np.median(FW) + hroom)) / 2)
def pair_geo(clip, a, b):
    yd, pd, fd = track(clip, "dan", a, b); ya, pa, fa = track(clip, "ash", a, b)
    n = min(len(yd), len(ya)); g = np.array([cd(yd[k], ya[k]) for k in range(n)])
    mid = np.array([ya[k] + g[k] / 2 for k in range(n)])
    rel = lambda arr: np.array([cd(x, float(np.median(mid))) for x in arr[:n]])
    rd_, ra_ = rel(yd), rel(ya); allr = np.concatenate([rd_, ra_])
    lo, hi = float(np.percentile(np.minimum(rd_, ra_), 3)), float(np.percentile(np.maximum(rd_, ra_), 97))
    ctr = (float(np.median(mid)) + (lo + hi) / 2) % 360
    return dict(ctr=ctr, ext=(hi - lo) / 2, gap10=float(np.percentile(np.abs(g), 10)), gap90=float(np.percentile(np.abs(g), 90)), gap75=float(np.percentile(np.abs(g), 75)), mid=float(np.median(mid)) % 360,
                dan=float(np.median(yd)) % 360, ash=float(np.median(ya)) % 360, P=np.concatenate([pd, pa]), FW=np.concatenate([fd, fa]),
                Pd=pd, Fd=fd, Pa=pa, Fa=fa)
