"""stills.py <N> [k]: first/middle frame of every shot of Short N at 360x640 -> shorts/sN/stills.jpg"""
import sys, json, subprocess, numpy as np, cv2, os
os.chdir(os.environ.get("DAN_WORK") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ".")
import reframe as R
N = sys.argv[1]; S = json.load(open(f"shorts/s{N}/shots.json")); tiles = []
for sh in S:
    k = sh["n"] // 2
    if sh["mode"] == "gfx":
        b = subprocess.run([R.FF, "-v", "error", "-ss", f"{k / 30:.3f}", "-i", f"../gfx/out/{sh['name']}_p.mp4", "-frames:v", "1", "-vf", "scale=360:640", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        img = np.frombuffer(b, np.uint8).reshape(640, 360, 3).copy()
    elif sh["mode"] == "broll":
        b = subprocess.run([R.FF, "-v", "error", "-ss", f"{sh['ss'] + k / 30:.3f}", "-i", sh["src"], "-frames:v", "1", "-vf", f"scale=-2:640,crop=360:640:(iw-360)*{sh.get('sx', .5)}:0", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        img = np.frombuffer(b, np.uint8).reshape(640, 360, 3).copy()
    else:
        st = R.OFF[sh["clip"]]["start"] + sh["a"] + (sh.get("k0", 0) + k) / 30
        b = subprocess.run([R.FF, "-v", "error", "-ss", f"{st:.3f}", "-i", R.X, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        eq = np.frombuffer(b, np.uint8).reshape(R.EH, R.EW, 3); y, p, f = R.params(sh, k); img = R.remap(eq, 1080, 1920, f, y, p, sh.get("proj", "rect"))
        img = cv2.resize(img, (360, 640), interpolation=cv2.INTER_AREA)
    cv2.rectangle(img, (0, int(1215 / 3)), (360, int(1400 / 3)), (0, 0, 255), 1); cv2.line(img, (0, 96), (360, 96), (0, 255, 0), 1)
    cv2.putText(img, f"{sh['t0']:.1f} {sh.get('size', sh['mode'])}", (6, 22), 0, .6, (0, 255, 255), 2); tiles.append(img)
while len(tiles) % 8: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(f"shorts/s{N}/stills.jpg", np.vstack([np.hstack(tiles[i:i + 8]) for i in range(0, len(tiles), 8)]))
print(len(S), "shots")
