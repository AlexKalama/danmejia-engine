"""render.py [segs|body] : shots.json -> seg/NNNN.mp4 (1920x1080 30 fps, graded, moving) -> body.mp4 (concat, picture only)"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
FF = "/Users/aktorking/.local/bin/ffmpeg"; FPS = 30; RW, RH = 3840, 2160   # v2: native 4K
S = json.load(open("shots.json")); os.makedirs("seg", exist_ok=True)
GRADE = ("eq=contrast=1.07:brightness=-0.012:saturation=0.9:gamma=0.98,"
         "colorbalance=rs=0.02:gs=0.0:bs=-0.03:rm=0.015:bm=-0.01:rh=0.03:gh=0.01:bh=-0.04,"
         "curves=master='0/0.02 0.25/0.22 0.5/0.5 0.78/0.8 1/0.97',vignette=angle=PI/5:mode=forward,noise=alls=3:allf=t")
def move(m, d, sx):
    """smooth sub-frame push / drift via per-frame scale; returns filter string ending at 1920x1080"""
    p = f"min(t/{d:.3f}\\,1)"; e = f"(0.5-0.5*cos(PI*{p}))"
    z = {"in": f"1.0+0.07*{e}", "out": f"1.07-0.07*{e}", "left": "1.09", "right": "1.09", "up": "1.08"}[m]
    W = f"trunc({RW}*({z})/2)*2"
    cx = min(max(sx, .3), .7)
    if m == "left": x = f"(iw-{RW})*(0.85-0.7*{e})"
    elif m == "right": x = f"(iw-{RW})*(0.15+0.7*{e})"
    else: x = f"(iw-{RW})*{cx:.3f}"
    y = f"(ih-{RH})*(0.75-0.5*{e})" if m == "up" else f"(ih-{RH})/2"
    return f"scale=w='{W}':h=-2:eval=frame:flags=bicubic,crop={RW}:{RH}:x='{x}':y='{y}'"
def seg(i):
    s = S[i]; n = s["f1"] - s["f0"]; o = f"seg/{s['id']}.mp4"
    if os.path.exists(o) and "--force" not in sys.argv: return
    d = n / FPS
    if s["kind"] == "g":
        if not os.path.exists(s["src"]): print("missing gfx", s["src"]); vf = f"color=c=black:s={RW}x{RH}:r=30:d={d}"; cmd = [FF, "-v", "error", "-y", "-f", "lavfi", "-i", vf]
        else: cmd = [FF, "-v", "error", "-y", "-i", s["src"]]; vf = None
        f = f"fps=30,scale={RW}:{RH}:flags=lanczos,setsar=1,tpad=stop_mode=clone:stop_duration=30,trim=end_frame={n}"
        cmd += ["-vf", f]
    else:
        fr = "framerate=fps=30" if abs(float(s.get("fps", 30)) - 30) > .5 and float(s.get("fps", 30)) < 45 else "fps=30"
        f = (f"{fr},scale={RW}:{RH}:force_original_aspect_ratio=increase:flags=lanczos:in_range=auto:out_range=tv,format=yuv420p,crop={RW}:{RH},setsar=1,{move(s['move'], d, s.get('sx', .5))},"
             f"{GRADE},setsar=1,tpad=stop_mode=clone:stop_duration=5,trim=end_frame={n}")
        cmd = [FF, "-v", "error", "-y", "-ss", str(s["ss"]), "-i", s["src"], "-vf", f]
    cmd += ["-an", "-frames:v", str(n), "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-r", "30", o]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print("FAIL", i, s["key"], r.stderr[-300:], flush=True)
if __name__ == "__main__":
    st = sys.argv[1] if len(sys.argv) > 1 else "segs"
    if st == "segs":
        idx = [int(a) for a in sys.argv[2].split(",")] if len(sys.argv) > 2 and sys.argv[2][0].isdigit() else range(len(S))
        with ThreadPoolExecutor(3) as ex: list(ex.map(seg, idx))
        print("segs done", flush=True)
    if st in ("segs", "body"):
        open("seg/list.txt", "w").write("".join(f"file '{s['id']}.mp4'\n" for s in S))
        subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "seg/list.txt", "-c", "copy", "body.mp4"], check=True)
        n = subprocess.run(["/Users/aktorking/.local/bin/ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", "body.mp4"], capture_output=True, text=True).stdout.strip()
        print("body frames", n, "expected", S[-1]["f1"])
