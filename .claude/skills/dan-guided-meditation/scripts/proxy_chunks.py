import subprocess, math
from concurrent.futures import ThreadPoolExecutor
R = "/Users/aktorking/Documents/DAN FREE MIND HUB/CLAUDE EDIT RAW FILES/Come to Awareness Guided Meditation/Come to awareness guided meditation.MOV"; FF = "/Users/aktorking/.local/bin/ffmpeg"; D = 974.0; C = 100
VF = "crop=2560:1440:717:610,fps=30,scale=1920:1080:flags=lanczos,zscale=t=linear:npl=600,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,hue=h=8:s=0.88,eq=gamma=0.98"
chunks = [(i * C, min(C, D - i * C)) for i in range(int(math.ceil(D / C)))]
def run(c):
    i, (s, d) = c; out = f"pchunk/c{i:02d}.mp4"
    subprocess.run([FF, "-v", "error", "-y", "-ss", str(s), "-t", str(d), "-i", R, "-map", "0:v:0", "-vf", VF, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", "-an", "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-threads", "3", "-pix_fmt", "yuv420p", out], check=True); return out
with ThreadPoolExecutor(5) as ex: outs = list(ex.map(run, list(enumerate(chunks))))
open("pchunk/list.txt", "w").write("".join(f"file 'c{i:02d}.mp4'\n" for i in range(len(outs))))
subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "pchunk/list.txt", "-c", "copy", "proxy.mp4"], check=True)
print("PROXY-DONE")
