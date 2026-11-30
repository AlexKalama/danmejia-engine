"""Come to Awareness guided meditation: frame/sample-exact cut (v3, 2026-11-06).
Policy: keep every pause; remove (1) the dead lead-in, (2) the tail after the goodbye, (3) the middle of fully silent stretches longer than 12 s
(kept at 12 s + a quarter of the excess), (4) the face-wiping pause after 'open your eyes' (Dan's request): only a 1.2 s breath is kept before he speaks again.
Words come from words_final.json (block-wise Whisper, energy-corrected)."""
import json, subprocess, re, numpy as np, wave
SRC_V = "proxy.mp4"; FF = "/Users/aktorking/.local/bin/ffmpeg"
W = json.load(open("words_final.json")); norm = lambda s: re.sub(r"[^a-z']", "", s.lower())
START = W[0]["start"] - 0.8; END = W[-1]["end"] + 1.6
fr = lambda t: round(t * 30) / 30
wv = wave.open("voice_src16k.wav"); y = np.frombuffer(wv.readframes(wv.getnframes()), dtype=np.int16).astype(np.float32) / 32768
H = int(0.05 * 16000); db = np.array([20 * np.log10(np.sqrt((y[i * H:(i + 1) * H] ** 2).mean()) + 1e-9) for i in range(len(y) // H)])
def active(a, b): return bool((db[int(a / 0.05):int(b / 0.05) + 1] > -60).any())    # any signal above the cleaned noise floor
cuts = []
for k, (a, b) in enumerate(zip(W, W[1:])):
    L = b["start"] - a["end"]
    if norm(a["text"]) == "eyes" and norm(b["text"]) == "when": continue          # handled below (face-wiping pause)
    if L > 12.0:
        keep = 12.0 + 0.25 * (L - 12.0); R = L - keep; rs = fr(a["end"] + 0.8); re_ = fr(rs + R)
        if active(rs, re_): print("skip cut (signal inside)", round(rs, 1), round(re_, 1)); continue
        cuts.append((rs, re_))
# the face-wiping pause after the blessing: 'open your eyes.' ... 'When you bring your mind back'
for k in range(len(W) - 6):
    if [norm(W[k + j]["text"]) for j in range(3)] == ["open", "your", "eyes"] and norm(W[k + 3]["text"]) == "when":
        a, b = W[k + 2], W[k + 3]; rs = fr(a["end"] + 0.7); re_ = fr(b["start"] - 0.5)
        if re_ - rs > 1.0: cuts.append((rs, re_)); print("face pause cut", round(rs, 2), round(re_, 2), "(", round(re_ - rs, 1), "s )")
        break
cuts.sort()
spans = []; cur = fr(START)
for rs, re_ in cuts: spans.append((cur, rs)); cur = re_
spans.append((cur, fr(END)))
out = []; t = 0.0
for (a, b) in spans:
    af, bf = round(a * 30), round(b * 30); out.append(dict(a=af / 30, b=bf / 30, t0=t)); t += (bf - af) / 30
words = []
for wd in W:
    for s in out:
        if s["a"] - 1e-6 <= wd["start"] < s["b"]:
            words.append(dict(text=wd["text"].strip(), start=round(s["t0"] + wd["start"] - s["a"], 3), end=round(s["t0"] + min(wd["end"], s["b"]) - s["a"], 3), src=wd["start"])); break
json.dump(dict(spans=out, words=words, dur=t, cuts=cuts), open("cut.json", "w"), indent=1)
fc = []
for k, s in enumerate(out):
    af, bf = round(s["a"] * 30), round(s["b"] * 30)
    # proxy.mp4 was encoded in 100 s chunks and each chunk carries one extra (duplicate) last frame: source frame f is proxy frame f + f//3000
    segs = []; x = af
    while x < bf:
        e = min(bf, (x // 3000 + 1) * 3000); segs.append((x + x // 3000, (e - 1) + (e - 1) // 3000 + 1)); x = e
    for q, (sa, sb) in enumerate(segs): fc.append(f"[0:v]trim=start_frame={sa}:end_frame={sb},setpts=PTS-STARTPTS[v{k}_{q}]")
    fc.append("".join(f"[v{k}_{q}]" for q in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0[v{k}]" if len(segs) > 1 else f"[v{k}_0]null[v{k}]")
    fc.append(f"[1:a]atrim=start_sample={af * 1600}:end_sample={bf * 1600},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.12,afade=t=out:st={(bf - af) / 30 - 0.12:.4f}:d=0.12[a{k}]")
fc.append("".join(f"[v{k}][a{k}]" for k in range(len(out))) + f"concat=n={len(out)}:v=1:a=1[v][a]")
open("cut.fc", "w").write(";\n".join(fc))
subprocess.run([FF, "-v", "error", "-y", "-i", SRC_V, "-i", "audio48.wav", "-filter_complex_script", "cut.fc", "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ar", "48000", "cut_body.mkv"], check=True)
print("spans", len(out), "body", round(t, 1), "s", [(round(a, 1), round(b, 1)) for a, b in cuts])
