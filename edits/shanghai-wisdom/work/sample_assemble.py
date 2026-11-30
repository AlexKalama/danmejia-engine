"""Join the frame-exact shots, grade, graphics, captions, grain/vignette, mux the mix -> sample/SAMPLE.mp4 (4K 29.97)."""
import json, subprocess, os
FF = "/Users/aktorking/.local/bin/ffmpeg"; FD = "/Users/aktorking/Downloads/danmejia-engine/library/fonts"
shots = json.load(open("sample/shots.json")); G = json.load(open("sample/gfx.json")); FPS = 30000 / 1001
N = sum(s["n"] for s in shots); dur = N / FPS
for s in shots:
    n = int(subprocess.run(["/Users/aktorking/.local/bin/ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", s["file"]], capture_output=True, text=True).stdout.strip())
    assert n == s["n"], (s["file"], n, s["n"])
# concat list relative to the shots folder
open("sample/shots/concat.txt", "w").write("".join(f"file '{os.path.basename(s['file'])}'\n" for s in shots))
subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "sample/shots/concat.txt", "-c", "copy", "sample/base.mp4"], check=True)
inputs = ["-i", "sample/base.mp4", "-i", "sample/mix.wav"]; fc = []; k = 2
GRADE = "eq=contrast=1.05:saturation=1.08:gamma=0.985,colorbalance=rh=0.015:bh=-0.015:rm=0.01:bm=-0.01,unsharp=5:5:0.35:5:5:0"
fc.append(f"[0:v]{GRADE}[g0]"); last = "g0"
def img(png, t0, t1, fin=.3, fout=.3, rise=0):
    global k, last
    inputs.extend(["-loop", "1", "-framerate", "30000/1001", "-t", f"{t1 + .5:.3f}", "-i", png])
    fc.append(f"[{k}:v]format=rgba,fade=t=in:st={t0:.3f}:d={fin}:alpha=1,fade=t=out:st={t1 - fout:.3f}:d={fout}:alpha=1[o{k}]")
    y = f"'{rise}*pow(max(0,1-(t-{t0:.3f})/0.45),3)'" if rise else "0"
    fc.append(f"[{last}][o{k}]overlay=x=0:y={y}:enable='between(t,{t0:.3f},{t1:.3f})':format=auto:eval=frame[v{k}]"); last = f"v{k}"; k += 1
# CHECKOUT DATE beat: dim + set-up line + giant word land together on "everything"
from PIL import Image
c0, c1 = G["checkout"]
img("sample/gfx/dim.png", c0 - .25, c1, .4, .3)
img("sample/gfx/checkout.png", c0, c1, .2, .22, rise=60)
for key in ("loc_bund", "name", "loc_walk"):
    t0, t1 = G[key]; img(f"sample/gfx/{key}.png", t0, t1, .35, .35, rise=30)
fc.append(f"[{last}]ass=sample/subs.ass:fontsdir={FD},vignette=angle=0.32,noise=alls=4:allf=t,fade=t=out:st={dur - 1.2:.3f}:d=1.2,format=yuv420p[vout]")
cmd = [FF, "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "1:a", "-frames:v", str(N),
       "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-level:v", "5.1", "-maxrate", "60M", "-bufsize", "120M",
       "-r", "30000/1001", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "sample/SAMPLE_candidate.mp4"]
subprocess.run(cmd, check=True)
out = subprocess.run(["/Users/aktorking/.local/bin/ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=codec_type,nb_read_frames,duration", "-of", "compact", "sample/SAMPLE_candidate.mp4"], capture_output=True, text=True).stdout
print(out); assert str(N) in out
os.replace("sample/SAMPLE_candidate.mp4", "sample/SAMPLE.mp4"); print("SAMPLE OK", N, "frames", round(dur, 3), "s")
