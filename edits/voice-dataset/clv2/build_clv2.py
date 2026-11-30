"""Dan's voice from the pro-camera night monk interview CLV2-2112 (Dan, 2026-11-11), for Fish Audio.
Chain: L+R mix (the two channels are the same mic) -> adeclip (the take was recorded hot, ~5 % of seconds clip)
-> highpass 70 Hz -> very light afftdn (noise floor is already ~-65 dB). No compressor/EQ: natural voice for training.
Only Dan: energy runs are kept only when Whisper words cover >= half of them; the off-camera questions and crew chatter
(quiet, untranscribed or listed in DROP) are removed. Pauses longer than 0.4 s become 0.3 s.
Level: one gain for the whole file to -16 LUFS, gentle limiter at -1.5 dB on the rare peaks, 48 kHz 24-bit mono.
Then 45-60 s clips cut in pauses, preferring sentence ends, with a .txt transcript each."""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
SR = 48000; HERE = Path(__file__).parent
RAWV = Path("/Users/aktorking/Documents/DAN FREE MIND HUB/CLAUDE EDIT RAW FILES/NIGHT MONK FOOTAGE (pro camera)/CLV2-2112.MP4")
OUT = Path("/Users/aktorking/Downloads/danmejia-engine/out/2026-11-11/pending/DAN-VOICE-TRAINING/CLV2 NIGHT MONK INTERVIEW")
CHAIN = "pan=mono|c0=0.5*c0+0.5*c1,adeclip,highpass=f=70,afftdn=nr=4:nf=-62"
DROP = [(16.0, 18.2), (937.4, 939.6), (1349.5, 1351.9), (1768.1, 1770.6), (2194.0, 2196.0), (2707.3, 2708.8), (2856.0, 2881.5), (3060.0, 1e9)]  # questions, crew talk, end chatter

def load():
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(RAWV), "-map", "0:a:0", "-af", CHAIN, "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()

def runs_of(mask):
    d = np.diff(np.r_[0, mask.astype(np.int8), 0]); return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))

def main():
    S = json.load(open(HERE / "segments.json"))
    for s in S:
        if s["w"]: s["w"][-1]["seg_end"] = True
    words = [w for s in S for w in s["w"] if not any(a <= w["s"] < b for a, b in DROP)]
    y = load(); h = SR // 100; n = len(y) // h
    e = 20 * np.log10(np.sqrt((y[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)
    thr = max(np.percentile(e, 95) - 34, np.percentile(e, 20) + 8); act = e > thr
    for a, b in runs_of(~act):                                   # fill holes under 0.25 s
        if a > 0 and b < n and b - a < 25: act[a:b] = True
    for a, b in runs_of(act):                                    # drop blips under 60 ms
        if b - a < 6: act[a:b] = False
    cov = np.zeros(n, bool)
    for w in words: cov[max(0, int(w["s"] * 100) - 3):int(w["e"] * 100) + 3] = True
    allruns = runs_of(act)
    keep = [(a, b) for a, b in allruns if cov[a:b].mean() >= 0.5 and not any(x * 100 <= a < z * 100 for x, z in DROP)]
    # assemble: gaps <= 0.4 s between neighbouring kept runs stay whole, longer ones become 0.15 s + 0.15 s
    X = int(0.015 * SR); P = int(0.15 * SR); pieces = []; i = 0
    while i < len(keep):
        a, b = keep[i]; j = i
        while j + 1 < len(keep) and keep[j + 1][0] - keep[j][1] <= 40: j += 1
        prev_end = max([r[1] for r in allruns if r[1] <= keep[i][0]] or [0]); next_start = min([r[0] for r in allruns if r[0] >= keep[j][1]] or [n])
        a0 = max(0, keep[i][0] * h - P, prev_end * h + h); b0 = min(len(y), keep[j][1] * h + P, next_start * h - h)   # padding never reaches a removed sound
        pieces.append((a0, b0)); i = j + 1
    out, mapping, pos = [], [], 0; ramp = np.linspace(0, 1, X, dtype=np.float32)
    for k, (a, b) in enumerate(pieces):
        p = y[a:b].copy()
        if k == 0: out.append(p); mapping.append((a, b, 0)); pos = len(p)
        else:
            prev = out[-1]; prev[-X:] = prev[-X:] * (1 - ramp) + p[:X] * ramp
            out.append(p[X:]); mapping.append((a, b, pos - X)); pos += len(p) - X
    z = np.concatenate(out); print(f"raw {len(y)/SR/60:.1f} min -> Dan only, pauses shortened {len(z)/SR/60:.2f} min ({len(pieces)} pieces)")
    # word times in the output
    W = []
    for w in words:
        for a, b, o in mapping:
            if a / SR <= w["s"] and w["e"] <= b / SR + 0.02:
                W.append(dict(w=w["w"], se=bool(w.get("seg_end")) or bool(re.search(r"[.?!]$", w["w"])), s=(w["s"] * SR - a + o) / SR, e=(min(w["e"] * SR, b) - a + o) / SR)); break
    # one gain for the whole file
    OUT.mkdir(parents=True, exist_ok=True); tmp = OUT / "_tmp.wav"
    write_wav(z, tmp, "pcm_f32le")
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmp), "-af", "loudnorm=I=-16:TP=-1.5:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1]); I, TP = float(j["input_i"]), float(j["input_tp"])
    g = -16 - I; tmp.unlink()                                    # Dan wants it loud: -16 LUFS, a gentle limiter catches the rare peaks
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"volume={g:.2f}dB,alimiter=limit=0.84:attack=2:release=40:level=false:asc=1", "-f", "f32le", "-"],
                       input=np.clip(z, -1, 1).astype(np.float32).tobytes(), capture_output=True, check=True)
    z = np.frombuffer(r.stdout, np.float32).copy()
    print(f"input {I:.1f} LUFS, true peak {TP:.1f} dB -> gain {g:+.1f} dB + limiter at -1.5 dB")
    write_wav(z, OUT / "DAN VOICE - CLV2 NIGHT MONK INTERVIEW (whole, no pauses).wav", "pcm_s24le")
    json.dump(W, open(HERE / "words_out.json", "w"))
    cut_clips(z, W)

def write_wav(z, path, codec):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", codec, str(path)], input=np.clip(z, -1, 1).astype(np.float32).tobytes(), check=True)

def cut_clips(z, W):
    L = len(z) / SR
    cands = []                                                   # pauses between words, with 'sentence end' flag
    for k in range(len(W) - 1):
        g0, g1 = W[k]["e"], W[k + 1]["s"]
        if g1 - g0 >= 0.2:
            a, b = int(g0 * SR), int(g1 * SR); en = np.convolve(z[a:b] ** 2, np.ones(480) / 480, "valid") if b - a > 480 else np.array([1.0])
            if 10 * np.log10(en.min() + 1e-12) < -50: cands.append((g0, g1, W[k]["se"]))   # only truly silent pauses
    cuts, start = [0.0], 0.0
    while L - start > 60:
        ok = [c for c in cands if 45 <= (c[0] + c[1]) / 2 - start <= 60]
        if not ok: ok = [min(cands, key=lambda c: abs((c[0] + c[1]) / 2 - start - 55))]
        sent = [c for c in ok if c[2]]
        c = max(sent or ok, key=lambda c: (c[1] - c[0]) * 0.5 - abs((c[0] + c[1]) / 2 - start - 54) * 0.02)
        a, b = int(c[0] * SR), int(c[1] * SR); q = 480
        en = np.convolve(z[a:b] ** 2, np.ones(q), "valid") if b - a > q else np.array([0.0])
        cut = (a + int(np.argmin(en)) + q // 2) / SR; cuts.append(cut); start = cut
    if L - cuts[-1] < 45 and len(cuts) > 1:                      # balance the last two clips
        lo, hi = cuts[-2], L; mid = (lo + hi) / 2
        c = min(cands, key=lambda c: abs((c[0] + c[1]) / 2 - mid) - (0.5 if c[2] else 0))
        a, b = int(c[0] * SR), int(c[1] * SR); en = np.convolve(z[a:b] ** 2, np.ones(480), "valid")
        cuts[-1] = (a + int(np.argmin(en)) + 240) / SR
    cuts.append(L); f = int(0.01 * SR); tot = 0
    for i in range(len(cuts) - 1):
        a, b = int(cuts[i] * SR), int(cuts[i + 1] * SR); p = z[a:b].copy()
        p[:f] *= np.linspace(0, 1, f); p[-f:] *= np.linspace(1, 0, f)
        txt = " ".join(w["w"] for w in W if cuts[i] <= w["s"] < cuts[i + 1])
        base = f"DAN VOICE CLV2 {i+1:02d}"
        write_wav(p, OUT / f"{base}.wav", "pcm_s24le"); (OUT / f"{base}.txt").write_text(txt.strip() + "\n")
        tot += len(p) / SR; print(f"{base}: {len(p)/SR:.1f} s | {txt[:60]} ... {txt[-40:]}")
    print(f"{len(cuts)-1} clips, {tot/60:.2f} min")

if __name__ == "__main__":
    if sys.argv[1:] == ["cut"]:                                  # re-cut clips from the saved whole file
        for f in OUT.glob("DAN VOICE CLV2 *"): f.unlink()
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(OUT / "DAN VOICE - CLV2 NIGHT MONK INTERVIEW (whole, no pauses).wav"), "-f", "f32le", "-"], capture_output=True, check=True)
        cut_clips(np.frombuffer(r.stdout, np.float32).copy(), json.load(open(HERE / "words_out.json")))
    else: main()
