"""Shanghai v2 sample: hook + welcome + title + body ranges (from full_assemble range stages) with the matching slices of
full/mix.wav. Out: out/2026-11-16/pending/SHANGHAI-WISDOM-V2/SAMPLE v2 (1080p).mp4"""
import json, os, re, subprocess
FF = "/Users/aktorking/.local/bin/ffmpeg"; A = "full/asm/"; FPS = 30.0
TL = json.load(open("full/timeline.json")); PRE = TL["PRE"]
R = []
for lg in ("full/asm_r1.log", "full/asm_r2.log"):
    m = re.search(r"range (\d+) (\d+)", open(lg).read()); R.append((int(m.group(1)), int(m.group(2))))
parts = [A + "hook.mp4", A + "welcome.mp4", A + "title.mp4"] + [A + f"range_{a}_{b}.mp4" for a, b in R]
open(A + "sample.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", A + "sample.txt", "-c", "copy", A + "sample_video.mp4"], check=True)
# audio: [0, PRE] + each range, 30 ms fades at the joins
segs = [(0.0, PRE)] + [(PRE + a / FPS, PRE + b / FPS) for a, b in R]
fc = ""; lab = ""
for k, (a, b) in enumerate(segs):
    d = b - a; fc += f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={d - .03:.4f}:d=0.03[a{k}];"; lab += f"[a{k}]"
fc += f"{lab}concat=n={len(segs)}:v=0:a=1[a]"
subprocess.run([FF, "-v", "error", "-y", "-i", "full/mix.wav", "-filter_complex", fc, "-map", "[a]", "-c:a", "pcm_s24le", A + "sample_audio.wav"], check=True)
D = "/Users/aktorking/Downloads/danmejia-engine/out/2026-11-16/pending/SHANGHAI-WISDOM-V2"; os.makedirs(D, exist_ok=True)
out = D + "/SAMPLE v2 - montage, 1-24 to 2-40, shop (1080p).mp4"
subprocess.run([FF, "-v", "error", "-y", "-i", A + "sample_video.mp4", "-i", A + "sample_audio.wav", "-map", "0:v", "-map", "1:a", "-vf", "scale=1920:1080:flags=lanczos",
                "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-level:v", "4.2", "-maxrate", "14M", "-bufsize", "28M", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out], check=True)
print("sample", out, "ranges", [(round(a / FPS, 2), round(b / FPS, 2)) for a, b in R])
