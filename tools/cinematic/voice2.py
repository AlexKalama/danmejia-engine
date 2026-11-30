"""v2 voice: (1) late-reverb suppression (Lebart spectral model, moderate), (2) denoise + close-mic tone, (3) word-accurate cut from cut2.json, (4) phrase-level gain riding so both speakers sit at the same level.
Writes voice2_clean.wav (full timeline) and voice2_cut.wav (body)."""
import json, subprocess, wave, sys, re
import numpy as np
FF = "/Users/aktorking/.local/bin/ffmpeg"; SR = 48000
M = "/Users/aktorking/Downloads/danmejia-engine/library/models/rnnoise-bd.rnnn"
RT60 = float(sys.argv[1]) if len(sys.argv) > 1 else 0.55; BETA = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; GMIN = 10 ** (-14 / 20); TD = 0.05
def read(p):
    w = wave.open(p); y = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768; w.close(); return y
def write(p, y):
    w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
def dereverb(y):
    N, H = 1536, 384; win = np.sqrt(np.hanning(N + 1)[:-1]); out = np.zeros(len(y) + N, dtype=np.float32); norm = np.zeros(len(y) + N, dtype=np.float32)
    nd = int(round(TD * SR / H)); decay = np.exp(-2 * (3 * np.log(10) / RT60) * TD)
    B = 2000; hist = []; Gp = None; pos = 0
    while pos + N <= len(y):
        idx = np.arange(pos, min(pos + B * H, len(y) - N + 1), H)
        fr = np.stack([y[i:i + N] * win for i in idx]); X = np.fft.rfft(fr, axis=1).astype(np.complex64); P = np.abs(X) ** 2
        G = np.zeros_like(P)
        for n in range(len(idx)):
            hist.append(P[n])
            if len(hist) > nd:
                late = decay * hist[-nd - 1]
                # short-time smoothed estimate so single bins don't drive the gain
                g2 = 1 - BETA * late / (P[n] + 1e-10)
                g = np.sqrt(np.clip(g2, GMIN ** 2, 1.0))
                g = np.convolve(g, np.ones(5) / 5, mode="same")
                Gp = g if Gp is None else np.maximum(g, 0.45 * Gp + 0.55 * g)      # fast recovery, slower suppression: fewer artefacts
                G[n] = Gp
            else: G[n] = 1.0
            if len(hist) > nd + 2: hist.pop(0)
        Z = np.fft.irfft(X * G, n=N, axis=1).astype(np.float32) * win
        for j, i in enumerate(idx): out[i:i + N] += Z[j]; norm[i:i + N] += win ** 2
        pos = int(idx[-1]) + H
    return out[:len(y)] / np.maximum(norm[:len(y)], 1e-4)
def tail_metric(y, words):
    """mean level drop (dB) from the last 40 ms of a phrase to 80-200 ms after it, in real pauses: bigger = drier"""
    r = []
    for a, b in zip(words, words[1:]):
        if b["s"] - a["e"] < 0.35: continue
        e = int(a["e"] * SR); s1 = np.sqrt((y[e - int(.04 * SR):e] ** 2).mean()) + 1e-7; s2 = np.sqrt((y[e + int(.08 * SR):e + int(.2 * SR)] ** 2).mean()) + 1e-7
        r.append(20 * np.log10(s1 / s2))
    return round(float(np.median(r)), 1), len(r)
raw = read("voice_raw2.wav")
tr = json.load(open("raw_transcript.json")); W = []
for s in tr["segments"]:
    for w in s["words"]:
        if w["s"] < 40: W.append(dict(s=w["s"], e=w["e"]))
        elif w["s"] >= 1076: W.append(dict(s=w["s"] - 1036, e=w["e"] - 1036))
print("tail decay before:", tail_metric(raw, W))
dr = 0.72 * dereverb(raw) + 0.28 * raw      # keep some of the dry body so it never sounds processed
print("tail decay after dereverb:", tail_metric(dr, W))
write("voice2_dr.wav", dr)
CH = (f"highpass=f=75,arnndn=m={M}:mix=0.8,afftdn=nr=6:nf=-45,deesser=i=0.3:f=0.5,"
      "equalizer=f=150:t=q:w=1.0:g=1.5,equalizer=f=360:t=q:w=1.2:g=-2.5,equalizer=f=3200:t=q:w=1.2:g=2.2,equalizer=f=10000:t=q:w=1.5:g=1.0")
subprocess.run([FF, "-v", "error", "-y", "-i", "voice2_dr.wav", "-af", CH, "-ar", str(SR), "-ac", "1", "voice2_clean.wav"], check=True)
y = read("voice2_clean.wav"); print("tail decay after full chain:", tail_metric(y, W))
# ---- cut
c = json.load(open("cut2.json")); parts = []; F = int(0.008 * SR)
for k, sp in enumerate(c["spans"]):
    a, b = int(round(sp["a"] * SR)), int(round(sp["b"] * SR)); n = int(round((sp["f1"] - sp["f0"]) / 30 * SR))
    seg = y[a:a + n].copy() if a + n <= len(y) else np.pad(y[a:], (0, a + n - len(y)))
    m = int(sp["mute"] * SR)
    if m: seg[:m] = 0
    seg[m:m + F] *= np.linspace(0, 1, F)
    tail = int(round((b - a))); e = min(n, tail)
    seg[max(0, e - F):e] *= np.linspace(1, 0, min(F, e))
    if e < n: seg[e:] = 0
    parts.append(seg)
z = np.concatenate(parts); write("voice2_cut_flat.wav", z)
print("cut voice", round(len(z) / SR, 3), "s, body", c["dur"])
# ---- phrase-level riding: phrases = words separated by < 0.22 s
ws = c["words"]; phr = [[ws[0]]]
for a, b in zip(ws, ws[1:]):
    (phr[-1].append(b) if b["start"] - a["end"] < 0.22 else phr.append([b]))
TARGET = -21.0; lev = []
for p in phr:
    a, b = int(p[0]["start"] * SR), int(p[-1]["end"] * SR); s = z[a:max(b, a + 400)]
    # level of the voiced part (top 60 % of 20 ms frames)
    h = int(.02 * SR); fr = np.array([np.sqrt((s[i:i + h] ** 2).mean()) for i in range(0, max(len(s) - h, 1), h)]); fr = np.sort(fr)[int(len(fr) * .4):]
    lev.append(20 * np.log10(np.sqrt((fr ** 2).mean()) + 1e-7))
lev = np.array(lev); print("phrase level before: median %.1f  p10 %.1f  p90 %.1f  spread(p90-p10) %.1f dB" % (np.median(lev), np.percentile(lev, 10), np.percentile(lev, 90), np.percentile(lev, 90) - np.percentile(lev, 10)))
gain_db = np.clip(np.median(lev) - lev, -9, 10) * 0.85
# piecewise gain with 40 ms ramps placed in the gap before each phrase
g = np.ones(len(z), dtype=np.float32) * 10 ** (gain_db[0] / 20); R = int(0.04 * SR)
for k in range(1, len(phr)):
    gap_mid = int((phr[k - 1][-1]["end"] + phr[k][0]["start"]) / 2 * SR); g0 = 10 ** (gain_db[k - 1] / 20); g1 = 10 ** (gain_db[k] / 20)
    g[gap_mid - R // 2:gap_mid + R // 2] = np.linspace(g0, g1, R); g[gap_mid + R // 2:] = g1
zz = z * g
lev2 = []
for p in phr:
    a, b = int(p[0]["start"] * SR), int(p[-1]["end"] * SR); s = zz[a:max(b, a + 400)]; h = int(.02 * SR)
    fr = np.array([np.sqrt((s[i:i + h] ** 2).mean()) for i in range(0, max(len(s) - h, 1), h)]); fr = np.sort(fr)[int(len(fr) * .4):]; lev2.append(20 * np.log10(np.sqrt((fr ** 2).mean()) + 1e-7))
lev2 = np.array(lev2); print("phrase level after:  median %.1f  p10 %.1f  p90 %.1f  spread %.1f dB" % (np.median(lev2), np.percentile(lev2, 10), np.percentile(lev2, 90), np.percentile(lev2, 90) - np.percentile(lev2, 10)), "| phrases", len(phr))
write("voice2_cut.wav", zz)
