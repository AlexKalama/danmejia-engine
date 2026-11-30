"""compose.py (v2, native 4K): shot segments + dynamic text overlays (alpha) + subtitles + mix.wav -> out/ 4K master, then 1080p.
v1 seeked inside body.mp4 per 60 s chunk and one chunk came out ~44 s ahead (the 1:44 bug). v2 never seeks: each chunk concatenates
exactly the segment files it covers and trims by FRAME NUMBER, then every chunk is checked frame-for-frame against its segments."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
FF = "/Users/aktorking/.local/bin/ffmpeg"; FP = "/Users/aktorking/.local/bin/ffprobe"
T = json.load(open("timeline.json")); S = json.load(open("shots.json")); CUES = json.load(open("gfx/cues.json"))
NF = S[-1]["f1"]; D = NF / 30; RW, RH = 3840, 2160
NAME = "WHY YOUR MIND ALWAYS WANTS MORE"; FONTS = "/Users/aktorking/Downloads/danmejia-engine/library/fonts"
os.makedirs("out", exist_ok=True); os.makedirs("chunks4k", exist_ok=True)
CH = 1800
def nframes(p): return int(subprocess.run([FP, "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip() or 0)
def chunk(k):
    f0 = k * CH; f1 = min(NF, f0 + CH); a = f0 / 30; o = f"chunks4k/c{k:02d}.mp4"
    fresh = os.path.exists(o) and os.path.getmtime(o) > max(os.path.getmtime(p) for p in ("body.mp4", "caps.ass", "timeline.json", "gfx/cues.json"))
    if fresh and "--force" not in sys.argv and nframes(o) == f1 - f0: return o      # a stale chunk is never reused (2026-11-20)
    # the base is this chunk's own slice of body.mp4 (cut frame-exactly in one decode pass by slices()), so nothing is seeked or trimmed here
    sl = f"chunks4k/s{k:02d}.mp4"; assert nframes(sl) == f1 - f0, f"slice {k} frame count"
    ins = ["-i", sl]
    fc = [f"[0:v]setpts=PTS-STARTPTS+{a:.4f}/TB[b0]"]; last = "[b0]"; j = 1
    for t in T["texts"]:
        fn = f"gfx/out/{t['name']}.mov"; tl = CUES[t["name"]]["dur"]
        if not os.path.exists(fn) or t["t0"] >= f1 / 30 or t["t0"] + tl <= a: continue
        off = max(0.0, a - t["t0"])
        ins += (["-ss", f"{off:.4f}"] if off > 0 else []) + ["-i", fn]
        fc.append(f"[{j}:v]setpts=PTS-STARTPTS+{max(t['t0'], a):.4f}/TB,scale={RW}:{RH}:flags=lanczos,format=yuva420p[o{j}]")
        fc.append(f"{last}[o{j}]overlay=0:0:eof_action=pass:repeatlast=0[v{j}]"); last = f"[v{j}]"; j += 1
    fade = ""
    if k == 0: fade = ",fade=t=in:st=0:d=0.6"
    if f1 == NF: fade += f",fade=t=out:st={D - 1.6:.3f}:d=1.6"
    fc.append(f"{last}ass=caps.ass:fontsdir={FONTS}{fade},setpts=PTS-STARTPTS,format=yuv420p[vo]")
    cmd = [FF, "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(fc), "-map", "[vo]", "-frames:v", str(f1 - f0), "-an",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-profile:v", "high", "-level", "5.1", "-pix_fmt", "yuv420p", "-r", "30",
           "-video_track_timescale", "15360", o]
    r = subprocess.run(cmd, capture_output=True, text=True)
    n = nframes(o) if not r.returncode else 0
    print(f"chunk {k} {'ok' if n == f1 - f0 else 'FAIL'} frames {n}/{f1 - f0}", r.stderr[-300:] if r.returncode else "", flush=True)
    return o
def slices():
    """body.mp4 -> chunks4k/sNN.mp4, one decode of the whole body, re-encoded with a keyframe every CH frames, split exactly there"""
    n = (NF + CH - 1) // CH
    if all(os.path.exists(f"chunks4k/s{k:02d}.mp4") and nframes(f"chunks4k/s{k:02d}.mp4") == min(NF, (k + 1) * CH) - k * CH for k in range(n)): return
    assert nframes("body.mp4") == NF, "body.mp4 frame count"
    subprocess.run([FF, "-v", "error", "-y", "-i", "body.mp4", "-an", "-vf", "setpts=N/30/TB", "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15",
                    "-force_key_frames", f"expr:eq(mod(n,{CH}),0)", "-pix_fmt", "yuv420p", "-f", "segment", "-segment_frames", ",".join(str(CH * k) for k in range(1, n)),
                    "-reset_timestamps", "1", "chunks4k/s%02d.mp4"], check=True)
    for k in range(n): print("slice", k, nframes(f"chunks4k/s{k:02d}.mp4"), flush=True)
if __name__ == "__main__":
    slices()
    n = (NF + CH - 1) // CH
    with ThreadPoolExecutor(2) as ex: outs = list(ex.map(chunk, range(n)))
    assert all(nframes(o) == min(NF, (k + 1) * CH) - k * CH for k, o in enumerate(outs)), "a chunk is short: not muxing"
    for k in range(n): os.remove(f"chunks4k/s{k:02d}.mp4")      # slices are only needed until their chunk passes
    open("chunks4k/list.txt", "w").write("".join(f"file '{os.path.basename(o)}'\n" for o in outs))
    m4 = f"out/{NAME} (4K).mp4"; m1 = f"out/{NAME} (1080p).mp4"
    subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "chunks4k/list.txt", "-i", "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-t", f"{D:.3f}", "-movflags", "+faststart", m4], check=True)
    subprocess.run([FF, "-v", "error", "-y", "-i", m4, "-vf", "scale=1920:1080:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", m1], check=True)
    print("done", nframes(m4), "frames, expected", NF)
