"""Whole-film sound: hook voice + hook song (ends with the welcome clip) | welcome (music only) | title + body + end screen
on drum-free beds that change with the location (3 s crossfades, never silent), dark tamed SFX on the visual hits.
Out: full/mix.wav (48 kHz stereo 24-bit) + loudness report. Timeline frames at 29.97."""
import json, os, subprocess, sys, wave, numpy as np, proj
sys.path.insert(0, proj.cinematic_tools); import sfx_tame, vad
import full_plan as F
FF = proj.ffmpeg; SR = 48000; FPS = 30.0
MUS = proj.music_dir + "/"
PATHS = {k: os.path.join(proj.sfx_root, v) for k, v in json.load(open(proj.sfx_paths)).items()}
def P(prefix): return next(v for k, v in PATHS.items() if k.startswith(prefix))
# PROJECT: NW / NE = frame counts of the welcome clip and end screen used by full_assemble.py (DAN FREE MIND OUTSIDE WALK INTRO = 134, THANKS FOR WATCHING 2 = 384); NT = title card frames
HK = json.load(open("full/hook.json")); NH = sum(s["n"] for s in HK["segs"]); NW, NT, NE = 134, 135, 384   # Temple: title card 4.5 s (gfx/out/title.mov over the shrine)
NB = sum(s["n"] for s in F.SEGS)
TH, TW, TT = NH / FPS, NW / FPS, NT / FPS; PRE = TH + TW + TT; TOT = (NH + NW + NT + NB + NE) / FPS; NS = int(round(TOT * SR))
print("hook", round(TH, 3), "welcome", round(TW, 3), "title", round(TT, 3), "body", round(NB / FPS, 3), "end", round(NE / FPS, 3), "total", round(TOT, 3))
def rd(p, ch=2, ss=None, t=None):
    a = [FF, "-v", "error"] + (["-ss", f"{ss:.3f}"] if ss is not None else []) + (["-t", f"{t:.3f}"] if t is not None else []) + ["-i", p, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"]
    y = np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32); return y.reshape(-1, ch).copy() if ch > 1 else y.copy()
def wr(p, y, bits=16):
    y = np.clip(y, -1, 1); w = wave.open(p, "wb"); w.setnchannels(y.shape[1] if y.ndim > 1 else 1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((y * 32767).astype(np.int16).tobytes()); w.close()
def norm(y, lufs, tmp):
    wr(tmp + "_i.wav", y); subprocess.run([FF, "-v", "error", "-y", "-i", tmp + "_i.wav", "-af", f"loudnorm=I={lufs}:TP=-6:LRA=11:linear=true", "-ar", str(SR), tmp + "_o.wav"], check=True)
    o = rd(tmp + "_o.wav", y.shape[1] if y.ndim > 1 else 1); return o[:len(y)] if len(o) >= len(y) else np.pad(o, ((0, len(y) - len(o)),) + ((0, 0),) * (o.ndim - 1))
V = np.zeros((NS, 2), np.float32); M = np.zeros((NS, 2), np.float32)
def put(y, t, g=1.0, buf=None):
    buf = M if buf is None else buf
    i0 = int(round(t * SR)); y = y if y.ndim == 2 else np.repeat(y[:, None], 2, 1); n = min(len(y), NS - i0)
    if n > 0: buf[i0:i0 + n] += y[:n] * g

# ---------------------------------------------------------------- voice
F12 = int(.012 * SR); hv = []
for s in HK["segs"]:
    y = vad.load2(s["clip"])[int(round(s["a"] * SR)):int(round(s["a"] * SR)) + int(round(s["n"] / FPS * SR))].copy()
    if s.get("vend"):        # the picture holds after the line; the voice stops on the last word
        e = int(round((s["vend"] - s["a"]) * SR)); y[e:] = 0; y[e - F12:e] *= np.cos(np.linspace(0, np.pi / 2, F12)) ** 2
    y[:F12] *= np.sin(np.linspace(0, np.pi / 2, F12)) ** 2; y[-F12:] *= np.cos(np.linspace(0, np.pi / 2, F12)) ** 2; hv.append(norm(y, -19, "full/_hv"))
hvoice = np.concatenate(hv); wr("full/hook_voice.wav", hvoice)
subprocess.run([FF, "-v", "error", "-y", "-i", "full/hook_voice.wav", "-af", "acompressor=threshold=-24dB:ratio=2.2:attack=12:release=140:makeup=2,loudnorm=I=-19:TP=-3:LRA=7:linear=true", "full/hook_voice_f.wav"], check=True)
put(rd("full/hook_voice_f.wav", 1)[:len(hvoice)], 0.0, buf=V)
put(rd("full/voice_final.wav", 1), PRE, buf=V)

# ---------------------------------------------------------------- music
# hook song through the welcome clip, ends exactly on the cut into the title
# PROJECT: hook song + start offset (s)
mh = rd(MUS + "MOONLIGHT.mp3", 2, 10.0, TH + TW); mh = norm(mh, -25.5, "full/_mh")
env = np.ones(len(mh)); k = int(.5 * SR); env[:k] = np.linspace(0, 1, k) ** 2; k2 = int(.35 * SR); env[-k2:] = np.cos(np.linspace(0, np.pi / 2, k2)) ** 2
lift = np.ones(len(mh)); i0 = int(TH * SR); r = int(.4 * SR); lift[i0:] = 10 ** (3 / 20); lift[i0 - r:i0] = np.linspace(1, 10 ** (3 / 20), r)
put(mh * (env * lift)[:, None], 0.0)
# body beds by location; each section's bed starts 1.5 s early and overlaps the next by 3 s
SEC = [(s["t0"], s["sec"]) for s in F.SEGS if s.get("sec")]
# PROJECT: one drum-free bed per section name (sec= in full_edl.py): (track in music_dir, start s) or None = the previous bed carries on
BED = {"intro": ("Organlight Silences.mp3", 0.0), "what": None, "do": ("Velvet Circuit.mp3", 0.0), "compassion": ("Marble Vowels.mp3", 0.0),
       "breath": None, "panic": ("WINGS TO FRY.mp3", 0.0), "facing": ("SKY DADDY.mp3", 0.0), "close": None}   # Temple: lowest drum pulse of DAN SOUNDTRAX (scan 2026-11-24)
spans = []
for k, (t0, name) in enumerate(SEC):
    if BED[name] is None: spans[-1][2] = None; continue
    spans.append([t0, BED[name], None])
for k in range(len(spans)): spans[k][2] = spans[k + 1][0] if k + 1 < len(spans) else None
XF = 3.0; MB0 = TH + TW - .1    # body music starts on the first title frame (tiny overlap: never a gap)
for k, (t0, (trk, ss), t1) in enumerate(spans):
    a = MB0 if k == 0 else PRE + t0 - XF / 2; b = TOT if t1 is None else PRE + t1 + XF / 2; need = b - a
    src = rd(MUS + trk, 2); dur = len(src) / SR; start = ss
    parts = []; got = 0.0
    while got < need + .1:           # loop the track onto itself with a 4 s crossfade when a section outlasts it
        seg = src[int(start * SR):]; parts.append(seg); got += len(seg) / SR - (4 if len(parts) > 1 else 0); start = 6.0
    y = parts[0]
    for p in parts[1:]:
        c = int(4 * SR); w = np.linspace(0, 1, c)[:, None]; y = np.concatenate([y[:-c], y[-c:] * np.cos(w * np.pi / 2) + p[:c] * np.sin(w * np.pi / 2), p[c:]])
    y = y[:int(need * SR)]; y = norm(y, -29.5, f"full/_mb{k}")
    e = np.ones(len(y)); c = int(XF * SR)
    if k > 0: e[:c] = np.sin(np.linspace(0, np.pi / 2, c)) ** 2
    else: e[:int(.12 * SR)] = np.linspace(0, 1, int(.12 * SR))
    if t1 is not None: e[-c:] *= np.cos(np.linspace(0, np.pi / 2, c)) ** 2
    else: f2 = int(2.0 * SR); e[-f2:] *= np.cos(np.linspace(0, np.pi / 2, f2)) ** 2        # fades out over the last 2 s of the end screen
    put(y * e[:, None], a)
    print("bed", trk, "from", round(a, 2), "to", round(b, 2))
# music sits up in the wordless picture beats, the title and the end screen (0.8 s ramps)
gl = np.ones(NS); quiet = [(TH + TW, PRE), (PRE + NB / FPS, TOT)] + [(PRE + s["t0"], PRE + s["t0"] + s["n"] / FPS) for s in F.SEGS if s["kind"] == "mute"]
r = int(.8 * SR)
for a, b in quiet:
    i, j = int(a * SR), int(b * SR); up = 10 ** ((9 if any(s["kind"] == "mute" and isinstance(s.get("src"), list) and s["src"][0] == "tunnel" and abs(PRE + s["t0"] - a) < .05 for s in F.SEGS) else 4) / 20)   # v2h: the tunnel light-show beat carries the music (Dan: "a pause silence")
    gl[i:j] = np.maximum(gl[i:j], up)
    gl[max(i - r, 0):i] = np.maximum(gl[max(i - r, 0):i], np.linspace(1, up, i - max(i - r, 0))); gl[j:j + r] = np.maximum(gl[j:j + r], np.linspace(up, 1, len(gl[j:j + r])))

# ---------------------------------------------------------------- SFX (dark, low, tamed; each peak on its visual hit)
S = np.zeros((NS, 2), np.float32); PK = {}
def hit(name, at, before=.9, after=.8, fin=.04, fout=.14, gain_db=0):
    p = P(name)
    if p not in PK:
        y = rd(p, 1); PK[p] = float(np.argmax(np.convolve(np.abs(y), np.ones(600) / 600, "same")) / SR)
    pk = PK[p]; st = max(0, pk - before); y = rd(p, 2, st, pk - st + after)
    k = min(int(fin * SR), len(y) // 3); y[:k] *= np.linspace(0, 1, k)[:, None]; k2 = min(int(fout * SR), len(y) // 3); y[-k2:] *= np.linspace(1, 0, k2)[:, None]
    y = sfx_tame.tame(y, SR) * 10 ** (gain_db / 20); i0 = int(round((at - (pk - st)) * SR))
    if i0 < 0: y = y[-i0:]; i0 = 0
    n = min(len(y), NS - i0); S[i0:i0 + n] += y[:n]
# hook: camera click on each flash, one quiet HUD per line, flare + deep riser peaking on the cut into the welcome clip
# r3 (Dan 2026-11-25: "add good simple sci-fi but clean ... natural, not all over the place"): one clean sci-fi whoosh into each
# light-flare transition (peak on the cut), one quiet HUD tick as the montage opens; no camera clicks, no per-line HUD stack
for k, t in enumerate(HK["flashes"]): hit(["swoosh-riser-reverb", "5_Classical_Whoosh", "swoosh-riser-reverb"][k % 3], t, .42, .45, gain_db=-5)
hit("HUD Screen - 01", .08, .02, .6, gain_db=-9)
def riser(name, at, before, gain_db):
    p = P(name); y = rd(p, 1); pk = float(np.argmax(np.convolve(np.abs(y), np.ones(600) / 600, "same")) / SR)
    st = max(0, pk - before); y = rd(p, 2, st, pk - st); k = int(.25 * SR); y[:k] *= np.linspace(0, 1, k)[:, None]; k2 = int(.012 * SR); y[-k2:] *= np.linspace(1, 0, k2)[:, None]
    y = sfx_tame.tame(y, SR) * 10 ** (gain_db / 20); i0 = max(int(round((at - (pk - st)) * SR)), 0); S[i0:i0 + len(y)] += y[:NS - i0]
riser("Flare two", TH, 2.6, 0); riser("Deep riser two", TH, 2.6, -3)
# title in, then location changes
hit("Whoosh low slow", TH + TW + .4, .4, .9); hit("Cinematic Sub Drop - 01", TH + TW + .35, .02, 1.6, .005, .5, -2)
W = ["5_Classical_Whoosh", "whoosh 4 Low", "Whoosh low slow"]
for k, (t0, name) in enumerate(SEC[1:]): hit(W[k % 3], PRE + t0 + .05, .5, .7, gain_db=-1)
# r3 (Dan 2026-11-25 13:17: "make the sfx between the switch ups cooler and well timed"): each switch between the conversation
# and Dan's solo pieces gets the flare transition; its whoosh peaks exactly on the cut frame, a low sub lands under it
SOLO_ = {"01", "02", "03", "04"}; SY_ = [x for x in F.SEGS if x["kind"] == "say"]
TRN = [x["t0"] for p_, x in zip(SY_, SY_[1:]) if (p_["clip"] in SOLO_) != (x["clip"] in SOLO_) or (x["clip"] in SOLO_ and p_["clip"] != x["clip"])]
for k, t in enumerate(TRN):
    hit(["swoosh-riser-reverb", "5_Classical_Whoosh", "whoosh 4 Low"][k % 3], PRE + t, .45, .5, gain_db=-3)
    hit("Cinematic Sub Drop - 04", PRE + t + .01, .02, .9, .005, .4, -10)
print("transitions", len(TRN), [round(PRE + t, 2) for t in TRN])
# hook giant words: one soft sub drop on each punch word (FUTURE / WITCHCRAFT / CHECKOUT DATE)
HW = json.load(open("full/hook_words.json")); seen = set()
for k, w in enumerate(x for p in HW for x in p["words"] if x["emph"]):
    line = sum(1 for f in HK["flashes"] if f <= w["s"])
    if line in seen: continue
    seen.add(line); hit(["Cinematic Sub Drop - 03", "Cinematic Sub Drop - 02", "Cinematic Sub Drop - 05"][line % 3], w["s"] + .02, .02, 1.4, .005, .5, -7)   # r3: lower, under the voice
# v2 graphics (full/mg2/manifest.json): a quiet HUD as each one lands, varied, never on every word
import os
if os.path.exists("full/mg2/manifest.json"):
    HUD = ["HUD Screen - 01", "HUD Screen - 02", "HUD Screen - 03"]
    for k, g_ in enumerate(sorted(json.load(open("full/mg2/manifest.json")), key=lambda g: g["t0"])):
        hit(HUD[k % 3], PRE + g_["t0"] + .05, .02, .6, gain_db=-7)
# PROJECT: Shanghai beats - dark riser into the tunnel ride, whoosh on the timelapse (skipped when the tag is absent)
ride = next((s["t0"] for s in F.SEGS if s.get("tag") == "ride"), None)
if ride is not None: riser("Riser Dark", PRE + ride, 2.2, -4)
for s_ in F.SEGS:          # v2h: the night -> morning flash gets the hook's camera click
    if s_.get("tag") == "callback": hit("camera-shutter-click", PRE + s_["t0"] - .02, .03, .3, .003, .1, -4)
tl_ = next((s["t0"] for s in F.SEGS if s.get("tag") == "timelapse"), None)
if tl_ is not None: hit("whoosh 4 Low", PRE + tl_ + .1, .6, .8)

mix = V + M * gl[:, None] + S
wr("full/mix_pre.wav", mix)
subprocess.run([FF, "-v", "error", "-y", "-i", "full/mix_pre.wav", "-af", "alimiter=limit=0.89:attack=4:release=60:level=false", "-ar", str(SR), "-c:a", "pcm_s24le", "full/mix.wav"], check=True)
r = subprocess.run([FF, "-hide_banner", "-i", "full/mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print("\n".join(l for l in r.splitlines()[-12:] if any(k in l for k in ("I:", "LRA:", "Peak:"))))
json.dump(dict(TH=TH, TW=TW, TT=TT, PRE=PRE, TOT=TOT, NH=NH, NW=NW, NT=NT, NB=NB, NE=NE), open("full/timeline.json", "w"), indent=1)
