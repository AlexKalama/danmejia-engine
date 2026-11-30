"""lines_voice.py <out.wav> <gap_s> "line one" "line two" ...: sample voice for line-based templates.
Speaks each line with macOS `say` (placeholder voice for samples; real pieces use the DepthMe voice), joins them
with <gap_s> of silence and prints the comma-separated start time of every line (the template's lineStarts)."""
import subprocess, sys, tempfile, os, json
out, gap, lines = sys.argv[1], float(sys.argv[2]), sys.argv[3:]
tmp = tempfile.mkdtemp(); parts = []; t = 0.4; starts = []
for i, l in enumerate(lines):
    a = f"{tmp}/{i}.aiff"; w = f"{tmp}/{i}.wav"
    subprocess.run(["say", "-v", "Samantha", "-r", "150", "-o", a, l], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-ar", "48000", "-ac", "1", w], check=True)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", w], capture_output=True, text=True).stdout)
    starts.append(round(t, 2)); parts.append((w, d)); t += d + gap
lst = f"{tmp}/l.txt"; sil = f"{tmp}/s.wav"; lead = f"{tmp}/lead.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=mono", "-t", str(gap), sil], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=mono", "-t", "0.4", lead], check=True)
with open(lst, "w") as f:
    f.write(f"file '{lead}'\n")
    for w, d in parts: f.write(f"file '{w}'\nfile '{sil}'\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:a", "pcm_s16le", out], check=True)
print(json.dumps(dict(lineStarts=",".join(map(str, starts)), end=round(t, 2))))
