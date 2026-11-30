"""Render every shot of shots.json to a 1920x1080 30 fps piece, then concat (copy) -> body_plain.mp4 (picture only). Frame-exact: shot boundaries are whole frames."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
FF = str(Path.home() / ".local/bin/ffmpeg")
shots = json.load(open("shots.json")); FPS = 30
# whole-frame boundaries
fr = [round(s["t0"] * FPS) for s in shots] + [round(shots[-1]["t1"] * FPS)]
for i, s in enumerate(shots): s["f0"], s["f1"] = fr[i], fr[i + 1]

def zoom_piece(s, n, out):
    """Very slow, smooth zoom on Dan (sub-pixel affine warp per frame, smoothstep ease): 1.0 -> ~1.12 over the whole window"""
    import numpy as np, cv2
    z0, z1 = s["zoom"]; cx, cy = 960.0, 600.0
    rd = subprocess.Popen([FF, "-v", "error", "-i", "cut_body.mkv", "-vf", f"trim=start_frame={s['f0']}:end_frame={s['f1']},setpts=PTS-STARTPTS", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    k = 0; sz = 1920 * 1080 * 3
    while True:
        buf = rd.stdout.read(sz)
        if len(buf) < sz: break
        f = np.frombuffer(buf, dtype=np.uint8).reshape(1080, 1920, 3)
        u = k / max(n - 1, 1); e = u * u * (3 - 2 * u); z = z0 + (z1 - z0) * e
        M = np.array([[z, 0, cx - z * cx], [0, z, cy - z * cy]], dtype=np.float32)
        wr.stdin.write(cv2.warpAffine(f, M, (1920, 1080), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).tobytes()); k += 1
    wr.stdin.close(); wr.wait(); rd.wait(); return out

def piece(i):
    s = shots[i]; n = s["f1"] - s["f0"]; out = f"pieces/p{i:03d}.mp4"
    if Path(out).exists() and Path(out).stat().st_size > 1000: return out
    enc = ["-an", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), "-frames:v", str(n), out]
    if s["type"] == "dan" and s.get("zoom"):
        return zoom_piece(s, n, out)
    if s["type"] == "dan":
        cmd = [FF, "-v", "error", "-y", "-i", "cut_body.mkv", "-vf", f"trim=start_frame={s['f0']}:end_frame={s['f1']},setpts=PTS-STARTPTS", *enc]
    else:
        sp = s["speed"]; need = n / FPS * sp; off = 0.25 if s["dur"] >= need + 0.6 else 0.0
        sx = s.get("subject_x", 0.5)
        # frame-rate conversion by temporal blending (plain fps=30 repeats every 5th/4th frame of 25/24 fps stock = choppy); slow-mo via setpts first
        fr_ = s.get("src_fps", 30.0); conv = f"fps={FPS}" if (abs(fr_ - 30) < 0.1 or fr_ > 45) and abs(sp - 1) < 0.01 else f"framerate=fps={FPS}:interp_start=0:interp_end=255:scene=100"
        vf = (f"setpts=(PTS-STARTPTS)/{sp:.4f},{conv},scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,"
              f"crop=1920:1080:'clip({sx:.3f}*iw-960,0,iw-1920)':'(ih-1080)/2',setsar=1,tpad=stop_mode=clone:stop_duration=2,format=yuv420p")
        cmd = [FF, "-v", "error", "-y", "-ss", f"{off}", "-i", s["path"], "-vf", vf, *enc]
    subprocess.run(cmd, check=True); return out
with ThreadPoolExecutor(4) as ex: outs = list(ex.map(piece, range(len(shots))))
open("pieces/list.txt", "w").write("".join(f"file '{Path(o).name}'\n" for o in outs))
subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "pieces/list.txt", "-c", "copy", "body_plain.mp4"], check=True)
print("body_plain.mp4", sum(s["f1"] - s["f0"] for s in shots) / FPS, "s")
