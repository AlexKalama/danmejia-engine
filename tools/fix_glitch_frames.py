"""usage: python tools/fix_glitch_frames.py edits/great-wall-N 1240-1241 [more ranges]   (SOURCE frame numbers, after build_cut.py wrote cut.json + cut_wide.mkv)
The raw footage sometimes shows a different picture for 1-3 frames and then returns (found with a frame-difference matrix: frames inside the glitch resemble each other, not their neighbours).
Replaces those frames in cut_wide.mkv by motion-compensated in-betweens (optical flow) of the good frame before and after (a plain blend ghosts when the camera moves) (no timing change, audio copied bit-exact); original kept as cut_wide_raw.mkv. Re-run reframe/facetrack after."""
import cv2, json, subprocess, sys, shutil
from pathlib import Path
import sys as _sys, os as _os; _sys.path.append(_os.path.dirname(_os.path.abspath(__file__))); from venc import x264  # DAN_VENC encoder switch (tools/venc.py); unset = libx264, args unchanged
d = Path(sys.argv[1]); spans = json.load(open(d / "cut.json"))["spans"]; FF = str(Path.home() / ".local/bin/ffmpeg")
rep = {}
for rg in sys.argv[2:]:
    g0, g1 = map(int, rg.split("-"))
    for s in spans:
        af, bf = round(s["a"] * 30), round(s["b"] * 30)
        if af <= g0 - 1 and g1 + 1 < bf:
            o0 = round(s["t0"] * 30) + g0 - af; o1 = o0 + (g1 - g0); rep[(o0, o1)] = 1; break
    else: raise SystemExit(f"source frames {rg} are not inside one span")
src = d / "cut_wide.mkv"; raw = d / "cut_wide_raw.mkv"
if not raw.exists(): shutil.copy(src, raw)
import numpy as np
cap = cv2.VideoCapture(str(raw)); W, H = int(cap.get(3)), int(cap.get(4)); n = int(cap.get(7))
need = set()
for o0, o1 in rep: need |= {o0 - 1, o1 + 1}
keep = {}; i = 0
while True:
    ok, f = cap.read()
    if not ok: break
    if i in need: keep[i] = f
    i += 1
cap.release()
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def interp(A, B, t):
    ga, gb = cv2.cvtColor(A, cv2.COLOR_BGR2GRAY), cv2.cvtColor(B, cv2.COLOR_BGR2GRAY)
    fab = dis.calc(ga, gb, None); fba = dis.calc(gb, ga, None)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    wa = cv2.remap(A, xx - t * fab[..., 0], yy - t * fab[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    wb = cv2.remap(B, xx - (1 - t) * fba[..., 0], yy - (1 - t) * fba[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return ((1 - t) * wa.astype(np.float32) + t * wb.astype(np.float32)).round().astype(np.uint8)
new = {}
for (o0, o1) in rep:
    m = o1 - o0 + 1
    for j in range(m): new[o0 + j] = interp(keep[o0 - 1], keep[o1 + 1], (j + 1) / (m + 1))
out = d / "cut_wide_patched.mkv"
ff = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-i", str(raw), "-map", "0:v", "-map", "1:a", *x264("-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-pix_fmt", "yuv420p"), "-c:a", "copy", str(out)], stdin=subprocess.PIPE)
cap = cv2.VideoCapture(str(raw)); i = 0
while True:
    ok, f = cap.read()
    if not ok: break
    ff.stdin.write((new[i] if i in new else f).tobytes()); i += 1
ff.stdin.close(); ff.wait(); shutil.move(out, src); print("patched", sorted(new), "frames", i, "of", n)
