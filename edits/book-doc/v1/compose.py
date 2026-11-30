"""compose.py [1080|4k]: body.mp4 + dynamic text overlays (alpha) + subtitles + mix.wav -> out/ masters.
1080 is built in 60 s chunks (each chunk only decodes the overlays it needs), then concatenated and muxed with the mix."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
FF = "/Users/aktorking/.local/bin/ffmpeg"; T = json.load(open("timeline.json")); os.makedirs("out", exist_ok=True); os.makedirs("chunks", exist_ok=True)
S = json.load(open("shots.json")); NF = S[-1]["f1"]; D = NF / 30
NAME = "WHY YOUR MIND ALWAYS WANTS MORE"; FONTS = "/Users/aktorking/Downloads/danmejia-engine/library/fonts"
mode = sys.argv[1] if len(sys.argv) > 1 else "1080"
CH = 1800   # frames per chunk
def chunk(k):
    f0 = k * CH; f1 = min(NF, f0 + CH); a = f0 / 30; o = f"chunks/c{k:02d}.mp4"
    if os.path.exists(o) and "--force" not in sys.argv: return o
    ins = ["-ss", f"{a:.4f}", "-i", "body.mp4"]; fc = [f"[0:v]setpts=PTS-STARTPTS+{a:.4f}/TB[b0]"]; last = "[b0]"; j = 1
    for t in T["texts"]:
        fn = f"gfx/out/{t['name']}.mov"; tl = json.load(open("gfx/cues.json"))[t["name"]]["dur"]
        if not os.path.exists(fn) or t["t0"] >= f1 / 30 or t["t0"] + tl <= a: continue
        off = max(0.0, a - t["t0"])
        ins += (["-ss", f"{off:.4f}"] if off > 0 else []) + ["-i", fn]
        fc.append(f"[{j}:v]setpts=PTS-STARTPTS+{max(t['t0'], a):.4f}/TB,format=yuva420p[o{j}]")
        fc.append(f"{last}[o{j}]overlay=0:0:eof_action=pass[v{j}]"); last = f"[v{j}]"; j += 1
    fade = ""
    if k == 0: fade = ",fade=t=in:st=0:d=0.6"
    if f1 == NF: fade += f",fade=t=out:st={D - 1.6:.3f}:d=1.6"
    fc.append(f"{last}ass=caps.ass:fontsdir={FONTS}{fade},setpts=PTS-STARTPTS,format=yuv420p[vo]")
    cmd = [FF, "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(fc), "-map", "[vo]", "-frames:v", str(f1 - f0), "-an",
           "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30", "-video_track_timescale", "15360", o]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print("FAIL chunk", k, r.stderr[-400:], flush=True)
    else: print("chunk", k, "ok", flush=True)
    return o
if mode == "1080":
    n = (NF + CH - 1) // CH
    with ThreadPoolExecutor(2) as ex: outs = list(ex.map(chunk, range(n)))
    open("chunks/list.txt", "w").write("".join(f"file '{os.path.basename(o)}'\n" for o in outs))
    subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "chunks/list.txt", "-i", "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-t", f"{D:.3f}", "-movflags", "+faststart", f"out/{NAME} (1080p).mp4"], check=True)
else:
    subprocess.run([FF, "-v", "error", "-stats", "-y", "-i", f"out/{NAME} (1080p).mp4", "-vf", "scale=3840:2160:flags=lanczos,unsharp=5:5:0.35:5:5:0.0",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-profile:v", "high", "-level", "5.1", "-maxrate", "45M", "-bufsize", "90M", "-pix_fmt", "yuv420p",
           "-c:a", "copy", "-movflags", "+faststart", f"out/{NAME} (4K).mp4"], check=True)
print("done", mode)
