"""Sample mix: cut clean voice per EDL (frame-exact), phrase-level levelling, gentle compression, music bed 13 LU under, 2 low whooshes.
Out: sample/mix.wav (48 kHz stereo) + loudness report."""
import json, subprocess, sys, wave, numpy as np
sys.path.insert(0, "/Users/aktorking/Downloads/danmejia-engine/tools/cinematic"); import sfx_tame
import vad
FF = "/Users/aktorking/.local/bin/ffmpeg"; SR = 48000; FPS = 30000 / 1001
ED = json.load(open("sample/edl.json")); segs = ED["segs"]
def wr(p, y, ch=1):
    w = wave.open(p, "wb"); w.setnchannels(ch); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
def rd(p, ch=1):
    raw = subprocess.run([FF, "-v", "error", "-i", p, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    y = np.frombuffer(raw, np.float32); return y.reshape(-1, ch) if ch > 1 else y
src = {}; parts = []; F = int(.012 * SR)
for sg in segs:
    n = int(round(sg["n"] / FPS * SR))
    if sg.get("mute"): parts.append(np.zeros(n, np.float32)); continue
    if sg["clip"] not in src: src[sg["clip"]] = vad.load(sg["clip"])
    a = int(round(sg["a"] * SR)); y = src[sg["clip"]][a:a + n].copy()
    if len(y) < n: y = np.pad(y, (0, n - len(y)))
    y[:F] *= np.sin(np.linspace(0, np.pi / 2, F)) ** 2; y[-F:] *= np.cos(np.linspace(0, np.pi / 2, F)) ** 2
    parts.append(y)
v = np.concatenate(parts); total = len(v)
# ---- phrase levelling: voiced 20 ms frames, phrases split at >= 200 ms quiet, each phrase's voiced RMS -> target, +-6 dB, 60 ms ramps
h = int(.02 * SR); nf = len(v) // h; e = 20 * np.log10(np.sqrt((v[:nf * h].reshape(nf, h) ** 2).mean(1)) + 1e-7)
fl = np.percentile(e, 15); sp = e > fl + 14
phr = []; i = 0
while i < nf:
    if sp[i]:
        j = i
        while j < nf and (sp[j] or (j + 10 < nf and sp[j:j + 10].any())): j += 1
        phr.append((i, j)); i = j
    else: i += 1
TARGET = -22.0; g = np.zeros(nf)
for a, b in phr:
    ee = e[a:b][sp[a:b]]; lev = 10 * np.log10(np.mean(10 ** (np.sort(ee)[len(ee) // 3:] / 10)) + 1e-12) if len(ee) else TARGET
    g[a:b] = np.clip(TARGET - lev, -6, 6)
# fill gaps with neighbouring gain, smooth
last = 0.0
for k in range(nf):
    if any(a <= k < b for a, b in phr): last = g[k]
    else: g[k] = last
k = int(.06 / .02); g = np.convolve(np.pad(g, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), mode="valid")
gs = np.interp(np.arange(total), np.arange(nf) * h + h / 2, g); v = v * 10 ** (gs / 20)
print("phrases", len(phr), "gain range dB", round(float(g.min()), 1), round(float(g.max()), 1))
wr("sample/voice_lev.wav", v)
# gentle compression + voice loudness to -16 LUFS
subprocess.run([FF, "-v", "error", "-y", "-i", "sample/voice_lev.wav", "-af",
                "acompressor=threshold=-24dB:ratio=2.2:attack=12:release=140:makeup=2,loudnorm=I=-19:TP=-3:LRA=7:linear=true", "-ar", str(SR), "sample/voice_final.wav"], check=True)
vf = rd("sample/voice_final.wav")[:total]; vf = np.pad(vf, (0, total - len(vf)))
# ---- music: CHERUBIM, 1.5 s fade in, 2 s fade out, -29 LUFS (13 LU under), small lift in the wordless outro
mus = rd("/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SOUNDTRAX/CHERUBIM.mp3", 2)
mus = mus[int(4.0 * SR):int(4.0 * SR) + total]
wr("sample/mus_raw.wav", mus, 2)
subprocess.run([FF, "-v", "error", "-y", "-i", "sample/mus_raw.wav", "-af", "loudnorm=I=-29.5:TP=-9:linear=true", "-ar", str(SR), "sample/mus_n.wav"], check=True)
m = rd("sample/mus_n.wav", 2)[:total]; m = np.pad(m, ((0, total - len(m)), (0, 0)))
env = np.ones(total); fi = int(1.5 * SR); fo = int(2.0 * SR)
env[:fi] = np.linspace(0, 1, fi) ** 2; env[-fo:] = np.cos(np.linspace(0, np.pi / 2, fo)) ** 2
out0 = int(segs[-1]["t0"] * SR); lift = np.ones(total); r = int(.8 * SR)
lift[out0:] = 10 ** (4 / 20); lift[out0 - r:out0] = np.linspace(1, 10 ** (4 / 20), r)
m = m * (env * lift)[:, None]
# ---- SFX: low whooshes peaking on two picture cuts (into the skyline view, into the closing aerial)
shots = json.load(open("sample/shots.json"))
cuts = [shots[13]["t0"] + 3.95, segs[-1]["t0"]]   # under the pan to the skyline, into the closing aerial
S = np.zeros((total, 2), np.float32)
for t, f in zip(cuts, ["Whoosh low slow suspense_BLASTWAVEFX_09971.mp3", "whoosh 4 Low.mp3"]):
    p = json.load(open("/Users/aktorking/Downloads/danmejia-engine/tools/cinematic/sfx_paths.json"))[f]
    y = sfx_tame.tame(rd(p, 2)); pk = int(np.argmax(np.abs(y).mean(1))); s0 = int(t * SR) - pk
    a, b = max(s0, 0), min(s0 + len(y), total); S[a:b] += y[a - s0:b - s0]
mix = vf[:, None] + m + S
wr("sample/mix_pre.wav", mix, 2)
subprocess.run([FF, "-v", "error", "-y", "-i", "sample/mix_pre.wav", "-af", "alimiter=limit=0.89:attack=4:release=60:level=false", "-ar", str(SR), "-c:a", "pcm_s24le", "sample/mix.wav"], check=True)
r = subprocess.run([FF, "-hide_banner", "-i", "sample/mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print("\n".join(l for l in r.splitlines()[-12:] if any(k in l for k in ("I:", "LRA:", "Peak:"))))
print("samples", total, "sec", round(total / SR, 3), "edl", round(ED["dur"], 3))
