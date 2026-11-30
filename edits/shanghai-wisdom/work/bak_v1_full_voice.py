"""Cut the cleaned voice per full/edl.json (frame-exact), short fades only at real splices, phrase levelling,
gentle compression, loudness. Out: full/voice_cut.wav (raw cut, for transcription) and full/voice_final.wav"""
import json, subprocess, sys, wave, numpy as np, vad
FF = "/Users/aktorking/.local/bin/ffmpeg"; SR = 48000; FPS = 30000 / 1001
segs = json.load(open("full/edl.json"))["segs"]
def wr(p, y):
    w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
src = {}; parts = []; F = int(.012 * SR); prev = None
for sg in segs:
    n = int(round(sg["n"] / FPS * SR))
    if sg["kind"] == "mute": parts.append(np.zeros(n, np.float32)); prev = None; continue
    c = sg["clip"]
    if c not in src: src[c] = vad.load(c)
    a = int(round(sg["a"] * SR)); y = src[c][a:a + n].copy()
    if len(y) < n: y = np.pad(y, (0, n - len(y)))
    cont = prev is not None and prev["clip"] == c and abs(prev["b"] - sg["a"]) < .004
    if not cont: y[:F] *= np.sin(np.linspace(0, np.pi / 2, F)) ** 2
    if parts and not cont and prev is not None: parts[-1][-F:] *= np.cos(np.linspace(0, np.pi / 2, F)) ** 2
    parts.append(y); prev = sg
parts[-1][-F:] *= np.cos(np.linspace(0, np.pi / 2, F)) ** 2
v = np.concatenate(parts); total = len(v); wr("full/voice_cut.wav", v)
h = int(.02 * SR); nf = len(v) // h; e = 20 * np.log10(np.sqrt((v[:nf * h].reshape(nf, h) ** 2).mean(1)) + 1e-7)
fl = np.percentile(e[e > -90], 15); sp = e > fl + 14
phr = []; i = 0
while i < nf:
    if sp[i]:
        j = i
        while j < nf and (sp[j] or (j + 10 < nf and sp[j:j + 10].any())): j += 1
        phr.append((i, j)); i = j
    else: i += 1
TARGET = -22.0; g = np.full(nf, np.nan)
for a, b in phr:
    ee = e[a:b][sp[a:b]]; lev = 10 * np.log10(np.mean(10 ** (np.sort(ee)[len(ee) // 3:] / 10)) + 1e-12) if len(ee) else TARGET
    g[a:b] = np.clip(TARGET - lev, -6, 6)
last = 0.0
for k in range(nf):
    if np.isnan(g[k]): g[k] = last
    else: last = g[k]
k = 3; g = np.convolve(np.pad(g, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), mode="valid")
v = v * 10 ** (np.interp(np.arange(total), np.arange(nf) * h + h / 2, g) / 20)
print("phrases", len(phr), "gain dB", round(float(g.min()), 1), round(float(g.max()), 1))
wr("full/voice_lev.wav", v)
subprocess.run([FF, "-v", "error", "-y", "-i", "full/voice_lev.wav", "-af", "acompressor=threshold=-24dB:ratio=2.2:attack=12:release=140:makeup=2,loudnorm=I=-19:TP=-3:LRA=7:linear=true",
                "-ar", str(SR), "full/voice_final.wav"], check=True)
print("voice", round(total / SR, 3), "s")
