"""Tone-mapped 2560x1440 30 fps proxy of raw 1076 s -> 2070 s (HLG BT.2020 -> BT.709). Chunks of exactly 3000 frames."""
import subprocess, math
from concurrent.futures import ThreadPoolExecutor
import sys as _sys, os as _os; _sys.path.append(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))); from venc import x264  # DAN_VENC encoder switch (tools/venc.py); unset = libx264, args unchanged
R = "/Users/aktorking/Documents/DAN FREE MIND HUB/CLAUDE EDIT RAW FILES/IMG_5375 ✅.MOV"; FF = "/Users/aktorking/.local/bin/ffmpeg"
T0 = 1076.0; N = 10; C = 100
VF = "fps=30,scale=2560:1440:flags=lanczos,zscale=t=linear:npl=600,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,hue=h=8:s=0.88,eq=gamma=0.98"
def run(i):
    out = f"pchunk/c{i:02d}.mp4"
    subprocess.run([FF, "-v", "error", "-y", "-ss", str(T0 + i * C), "-t", str(C + 1), "-i", R, "-map", "0:v:0", "-vf", VF, "-frames:v", "3000", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", "-an", *x264("-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-threads", "2", "-pix_fmt", "yuv420p"), out], check=True); return out
with ThreadPoolExecutor(5) as ex: outs = list(ex.map(run, range(N)))
open("pchunk/list.txt", "w").write("".join(f"file 'c{i:02d}.mp4'\n" for i in range(N)))
subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "pchunk/list.txt", "-c", "copy", "proxy.mp4"], check=True)
print("PROXY-DONE")
