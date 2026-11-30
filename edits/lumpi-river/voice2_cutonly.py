import json, subprocess, wave, sys, re
import numpy as np
SR = 48000
def read(p):
    w = wave.open(p); y = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768; w.close(); return y
def write(p, y):
    w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
y = read("voice2_clean.wav")
# ---- cut
c = json.load(open("cut2.json")); parts = []; F = int(0.03 * SR)
for k, sp in enumerate(c["spans"]):
    a, b = int(round(sp["a"] * SR)), int(round(sp["b"] * SR)); n = int(round((sp["f1"] - sp["f0"]) / 30 * SR))
    seg = y[a:a + n].copy() if a + n <= len(y) else np.pad(y[a:], (0, a + n - len(y)))
    m = int(sp["mute"] * SR)
    if m: seg[:m] = 0
    H_ = min(int(.015 * SR), max(len(seg) - m, 0))
    if H_ > 0: seg[m:m + H_] *= np.linspace(0, 1, H_)
    tail = int(round((b - a))); e = min(n, tail)
    T_ = min(F, max(e - m, 0))
    if T_ > 0: seg[e - T_:e] *= np.linspace(1, 0, T_)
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
lev = np.array(lev); lev = np.where(np.isfinite(lev), lev, np.nanmedian(lev)); print("phrase level before: median %.1f  p10 %.1f  p90 %.1f  spread(p90-p10) %.1f dB" % (np.median(lev), np.percentile(lev, 10), np.percentile(lev, 90), np.percentile(lev, 90) - np.percentile(lev, 10)))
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
lev2 = np.array(lev2); lev2 = np.where(np.isfinite(lev2), lev2, np.nanmedian(lev2)); print("phrase level after:  median %.1f  p10 %.1f  p90 %.1f  spread %.1f dB" % (np.median(lev2), np.percentile(lev2, 10), np.percentile(lev2, 90), np.percentile(lev2, 90) - np.percentile(lev2, 10)), "| phrases", len(phr))
write("voice2_cut.wav", zz)
