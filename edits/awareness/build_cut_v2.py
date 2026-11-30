"""Come to Awareness guided meditation: frame/sample-exact cut. Policy (Dan: pauses are what makes a guided meditation work):
keep every pause; only (1) the 17.8 s of silence before 'Morning', (2) the tail after 'See you on the next one', and (3) the
middle of the few completely silent stretches longer than 12 s (kept at 12 s + a quarter of the excess, never below 12.8 s)."""
import json, subprocess
SRC_V = "proxy.mp4"; FF = "/Users/aktorking/.local/bin/ffmpeg"
T = json.load(open("transcript.json")); W = [w for s in T for w in s["words"]]
START = 17.8; END = W[-1]["end"] + 1.6
fr = lambda t: round(t * 30) / 30
cuts = []   # (remove_start, remove_end) in source seconds
for a, b in zip(W, W[1:]):
    L = b["start"] - a["end"]
    if L > 12.0:
        keep = 12.0 + 0.25 * (L - 12.0); R = L - keep
        rs = fr(a["end"] + 0.8); re_ = fr(rs + R)
        cuts.append((rs, re_))
spans = []; cur = fr(START)
for rs, re_ in cuts: spans.append((cur, rs)); cur = re_
spans.append((cur, fr(END)))
out = []; t = 0.0; words = []
for k, (a, b) in enumerate(spans):
    af, bf = round(a * 30), round(b * 30); out.append(dict(a=af / 30, b=bf / 30, t0=t)); t += (bf - af) / 30
for w in W:
    for s in out:
        if s["a"] - 1e-6 <= w["start"] < s["b"]: words.append(dict(text=w["text"].strip(), start=round(s["t0"] + w["start"] - s["a"], 3), end=round(s["t0"] + min(w["end"], s["b"]) - s["a"], 3), src=w["start"])); break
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
subprocess.run([FF, "-v", "error", "-y", "-i", SRC_V, "-i", "audio48.wav", "-filter_complex_script", "cut.fc", "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "cut_body.mkv"], check=True)
print("spans", len(out), "body", round(t, 1), "s", [(round(a, 1), round(b, 1)) for a, b in cuts])
