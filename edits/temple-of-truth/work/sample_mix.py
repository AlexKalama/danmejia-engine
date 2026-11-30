"""Checkpoint-A sample sound: body 0..END of the cut voice + the intro drum-free bed (Organlight Silences, same level as
full_audio.py: -29.5 LUFS bed under a -18 LUFS voice) + a quiet HUD as each graphic lands + a low whoosh into the
full-frame explainer and a soft sub drop on its last word. Out: full/sample_mix.wav"""
import json, os, subprocess, sys, wave, numpy as np, proj
sys.path.insert(0, proj.cinematic_tools); import sfx_tame
FF = proj.ffmpeg; SR = 48000
END = float(open("sample_end.txt").read()); NS = int(round(END * SR))
PATHS = {k: os.path.join(proj.sfx_root, v) for k, v in json.load(open(proj.sfx_paths)).items()}
def P(prefix): return next(v for k, v in PATHS.items() if k.startswith(prefix))
def rd(p, ch=2, ss=None, t=None):
    a = [FF, "-v", "error"] + (["-ss", f"{ss:.3f}"] if ss is not None else []) + (["-t", f"{t:.3f}"] if t is not None else []) + ["-i", p, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"]
    y = np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32); return y.reshape(-1, ch).copy() if ch > 1 else y.copy()
def wr(p, y):
    y = np.clip(y, -1, 1); w = wave.open(p, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes()); w.close()
def norm(y, lufs, tmp):
    wr(tmp + "_i.wav", y); subprocess.run([FF, "-v", "error", "-y", "-i", tmp + "_i.wav", "-af", f"loudnorm=I={lufs}:TP=-6:LRA=11:linear=true", "-ar", str(SR), tmp + "_o.wav"], check=True)
    o = rd(tmp + "_o.wav"); return o[:len(y)] if len(o) >= len(y) else np.pad(o, ((0, len(y) - len(o)), (0, 0)))
v = rd("full/voice_final.wav", 1)[:NS]; V = np.repeat(v[:, None], 2, 1)
m = rd(proj.music_dir + "/Organlight Silences.mp3", 2, 0.0, END); m = norm(m, -29.5, "full/_smb")[:NS]
e = np.ones(len(m)); k = int(1.2 * SR); e[:k] = np.linspace(0, 1, k) ** 2; k2 = int(2.0 * SR); e[-k2:] *= np.cos(np.linspace(0, np.pi / 2, k2)) ** 2
M = np.zeros((NS, 2), np.float32); M[:len(m)] = m * e[:, None]
S = np.zeros((NS, 2), np.float32)
def hit(name, at, before=.9, after=.8, fin=.04, fout=.14, gain_db=0):
    p = P(name); y = rd(p, 1); pk = float(np.argmax(np.convolve(np.abs(y), np.ones(600) / 600, "same")) / SR)
    st = max(0, pk - before); y = rd(p, 2, st, pk - st + after)
    k = min(int(fin * SR), len(y) // 3); y[:k] *= np.linspace(0, 1, k)[:, None]; k2 = min(int(fout * SR), len(y) // 3); y[-k2:] *= np.linspace(1, 0, k2)[:, None]
    y = sfx_tame.tame(y, SR) * 10 ** (gain_db / 20); i0 = int(round((at - (pk - st)) * SR))
    if i0 < 0: y = y[-i0:]; i0 = 0
    n = min(len(y), NS - i0); S[i0:i0 + n] += y[:n]
C = json.load(open("../gfx/cues.json"))
hit("HUD Screen - 02", C["place"]["t0"] + .05, .02, .6, gain_db=-7)
fu = C["future"]; hit("whoosh 4 Low", fu["t0"] + .02, .5, .7, gain_db=-2)
tw = next(w[1] for w in fu["words"] if w[0].lower().startswith("worst")); hit("Cinematic Sub Drop - 02", fu["t0"] + tw + .35, .02, 1.4, .005, .5, -5)
# the music sits up 4 dB while the full-frame explainer is on (it carries the moment), 0.8 s ramps
gl = np.ones(NS); r = int(.8 * SR); i, j = int(fu["t0"] * SR), int((fu["t0"] + fu["dur"]) * SR); up = 10 ** (2 / 20)
gl[i:j] = up; gl[i - r:i] = np.linspace(1, up, r); gl[j:j + r] = np.linspace(up, 1, len(gl[j:j + r]))
mix = V + M * gl[:, None] + S
wr("full/sample_pre.wav", mix)
subprocess.run([FF, "-v", "error", "-y", "-i", "full/sample_pre.wav", "-af", "alimiter=limit=0.89:attack=4:release=60:level=false", "-ar", str(SR), "-c:a", "pcm_s24le", "full/sample_mix.wav"], check=True)
r_ = subprocess.run([FF, "-hide_banner", "-i", "full/sample_mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print("\n".join(l for l in r_.splitlines()[-12:] if any(k in l for k in ("I:", "Peak:"))))
