"""qa2.py N : full QA of one finished Short -> shorts/sN/qa2.json + printed report
picture: black / frozen stretches in the body (the outro's end card is excluded), single flash frames, micro-freezes (repeated frames)
captions: background brightness under every caption unit (from the picture before captions) -> units that need a backing shade
audio: loudness, true peak, clipped samples, dead air inside the voice"""
import sys, os, json, subprocess, re, numpy as np
os.chdir(os.environ.get("DAN_WORK") or os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FF = "/Users/aktorking/.local/bin/ffmpeg"; N = sys.argv[1]; O = f"shorts/s{N}/"
F = next(f for f in os.listdir("shorts") if f.startswith(f"S{N} - ") and f.endswith(".mp4")); F = "shorts/" + F
E = json.load(open(O + "edl.json")); BODY = sum(s["n"] for s in E["segs"]); rep = {}
# ---- picture, frame by frame at 108x192
raw = subprocess.run([FF, "-v", "error", "-i", F, "-vf", "scale=108:192,format=gray", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
V = np.frombuffer(raw, np.uint8).reshape(-1, 192, 108).astype(np.float32); nF = len(V)
d = np.abs(np.diff(V, axis=0)).mean((1, 2))                     # d[k] = change from frame k to k+1
lum = V.mean((1, 2))
black = [k for k in range(BODY) if lum[k] < 14]
flash = [k for k in range(1, min(BODY, nF - 1) - 1) if d[k - 1] > 18 and d[k] > 18 and np.abs(V[k - 1] - V[k + 1]).mean() < 6]   # one odd frame between two alike
runs = []; k = 0
while k < BODY - 1:
    if d[k] < .15:
        j = k
        while j < BODY - 1 and d[j] < .15: j += 1
        if j - k >= 8: runs.append((round(k / 30, 2), round((j - k) / 30, 2)))
        k = j
    else: k += 1
rep["frames"] = nF; rep["black_frames"] = [round(k / 30, 2) for k in black][:20]; rep["flash_frames"] = [round(k / 30, 2) for k in flash]; rep["held_runs"] = runs
# ---- captions: brightness behind every unit (picture before captions = base + giant + graphics are not burned yet: use base)
B = subprocess.run([FF, "-v", "error", "-i", O + "base.mp4", "-vf", "scale=540:960,format=gray", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
BV = np.frombuffer(B, np.uint8).reshape(-1, 960, 540)
U = json.load(open(O + "units.json")); weak = []
for i, u in enumerate(U):
    ws = u["line"] + u["em"]; t = (ws[0]["s"] + ws[-1]["e"]) / 2; k = min(int(t * 30), len(BV) - 1)
    band = BV[k][600:720, 60:480].astype(np.float32)          # caption band (y 1200-1440 full res)
    m, hi = float(band.mean()), float((band > 200).mean())
    if m > 150 or hi > .30: weak.append(dict(i=i, t=round(t, 2), mean=round(m), bright=round(hi, 2), text=" ".join(w["w"] for w in ws)))
rep["captions_weak"] = weak
# ---- audio
a = subprocess.run([FF, "-hide_banner", "-nostats", "-i", F, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
rep["lufs"] = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", a)[-1]); rep["true_peak"] = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", a)[-1])
mix = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", O + "mix.wav", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
rep["clipped_samples"] = int((np.abs(mix) > .999).sum())
s = subprocess.run([FF, "-hide_banner", "-nostats", "-i", O + "voice.wav", "-af", "silencedetect=noise=-42dB:d=1.1", "-f", "null", "-"], capture_output=True, text=True).stderr
rep["voice_gaps_over_1.1s"] = [(round(float(x), 2), round(float(y), 2)) for x, y in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", s)]
json.dump(rep, open(O + "qa2.json", "w"), indent=1)
print(f"S{N}", json.dumps({k: v for k, v in rep.items() if k != "captions_weak"}), "weak captions:", len(weak))
for w in weak: print("   weak", w)
