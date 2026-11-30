"""mix.py: voice (edited, cleaned) + six drum-free beds from DAN SOUNDTRAX (one per act, crossfaded in pauses, ducked under the voice)
+ tamed dark SFX aligned to the visual hits -> mix.wav (48 kHz stereo, -16 LUFS, TP -1.5)"""
import json, os, subprocess, sys, re, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
sys.path.insert(0, "/Users/aktorking/Downloads/danmejia-engine/tools/cinematic"); from sfx_tame import tame
FF = "/Users/aktorking/.local/bin/ffmpeg"; SR = 48000
T = json.load(open("timeline.json")); DUR = T["dur"] + 1.0; N = int(DUR * SR)
MUS = "/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SOUNDTRAX/"
SFX = {os.path.basename(p): p for p in json.load(open("/Users/aktorking/Downloads/danmejia-engine/tools/cinematic/sfx_paths.json")).values()}
def load(p, ss=0, d=None, ch=2):
    a = [FF, "-v", "error", "-ss", str(ss)] + (["-t", str(d)] if d else []) + ["-i", p, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"]
    y = np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.float32); return y.reshape(-1, ch).copy()
def lufs(y):
    p = subprocess.run([FF, "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", str(y.shape[1]), "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=y.astype(np.float32).tobytes(), capture_output=True)
    return float(re.findall(rb"I:\s+(-?[\d.]+) LUFS", p.stderr)[-1])
def db(x): return 10 ** (x / 20)
bt = {b["at"]: b["t0"] for b in T["beats"]}
def at(prefix): return next(v for k, v in bt.items() if k.startswith(prefix))
# ---------------- voice
v = load("vo/voice_edit.wav", ch=1)[:, 0]; v = np.pad(v, (0, max(0, N - len(v))))[:N]
gv = -16.0 - lufs(np.stack([v, v], 1)); v *= db(gv)
# ---------------- music sections (start, end, file, offset in track, level LUFS)
B = [0.0, at("Hey, I'm Dan"), at("Think about relationships"), at("This is also why comparison"), at("Because here is where"), at("But there's another problem"), DUR]
TR = [("DARKEST HOUR.mp3", 0, -27.5), ("Lemon Voltage.mp3", 0, -30.0), ("COUSIN.mp3", 0, -28.5), ("Organlight Silences.mp3", 0, -30.5), ("WINGS TO FRY.mp3", 0, -29.0), ("SKY DADDY.mp3", 0, -28.0)]
m = np.zeros((N, 2), np.float32); XF = 3.0
for k, (f, off, lv) in enumerate(TR):
    a = max(0.0, B[k] - XF * .8); b = min(DUR, B[k + 1] + XF * .2) if k < len(TR) - 1 else DUR
    y = load(MUS + f, off, b - a + .1); y = y[:int((b - a) * SR)]
    y *= db(lv - lufs(y))
    fi = int((1.5 if k == 0 else XF) * SR); fo = int((XF if k < len(TR) - 1 else 4.0) * SR)
    y[:fi] *= np.sin(np.linspace(0, np.pi / 2, fi))[:, None] ** 2 if k else np.linspace(0, 1, fi)[:, None]
    y[-fo:] *= np.cos(np.linspace(0, np.pi / 2, fo))[:, None] ** 2
    i0 = int(a * SR); m[i0:i0 + len(y)] += y[:N - i0]
    print(f"music {f:24s} {a:7.1f}-{b:7.1f}", flush=True)
# ducking: -4 dB under speech, eased (attack 120 ms, release 600 ms); lifts on the big moments
H = SR // 100; ve = np.sqrt(np.convolve(np.pad(v ** 2, (0, (-len(v)) % H)).reshape(-1, H).mean(1), np.ones(25) / 25, "same")); act = (20 * np.log10(ve + 1e-9) > -38).astype(float)
g = np.zeros_like(act); s_ = 0.0
for i, x in enumerate(act):
    s_ += (x - s_) * (1 - np.exp(-1 / (12 if x > s_ else 60))); g[i] = s_
gain_db = -4.0 * g
for t0, t1, d in [(at("Because once you understand this mechanism") - .5, at("Hey, I'm Dan") + .5, 2.5), (at("This is your life") - .3, at("You're breathing") + 1.5, 2.5),
                  (at("And remember") - .2, DUR, 3.0), (at("So the cycle becomes"), at("That is important"), 1.5)]:
    i0, i1 = int(t0 * 100), int(t1 * 100); r = np.ones(i1 - i0); ramp = min(80, len(r) // 3); r[:ramp] = np.linspace(0, 1, ramp); r[-ramp:] = np.linspace(1, 0, ramp)
    gain_db[i0:i1] += d * r[:len(gain_db[i0:i1])]
gs = np.repeat(db(gain_db), H)[:N]; m[:len(gs)] *= gs[:, None]
mus = m.copy()                     # stems for the Shorts (shorts/build.py): music bed alone, sfx alone, voice
# ---------------- SFX (tamed; loudest moment on the hit)
ev = []; last = None
def add(name, t, lvl=0.0):
    global last
    if name == last: return
    p = SFX.get(name)
    if not p or not os.path.exists(p): print("no sfx", name); return
    y = load(p); y = tame(y) * db(lvl); pk = int(np.argmax(np.abs(y).sum(1)))
    i0 = int(t * SR) - pk
    if i0 < 0: y = y[-i0:]; i0 = 0
    m[i0:i0 + len(y)] += y[:N - i0]; ev.append((round(t, 2), name)); last = name
WH = ["whoosh 4 Low.mp3", "5_Classical_Whoosh_Low_Elements.wav", "Whoosh low slow suspense_BLASTWAVEFX_09971.mp3", "Reverse riser 01.wav"]
SD = ["Cinematic Sub Drop - 01.wav", "Cinematic Sub Drop - 03.wav", "Cinematic Sub Drop - 04.wav", "Cinematic Sub Drop - 02.wav", "Cinematic Sub Drop - 05.wav"]
wi = si = 0
hits = []
for b in T["beats"]:
    if b["kind"] in ("ch", "dv"): hits.append((b["t0"] + .12, "Whoosh low slow suspense_BLASTWAVEFX_09971.mp3", -2))
    elif b["kind"] == "g" and b["key"] == "title": hits.append((b["t0"] + .1, "Riser Dark.wav", 0)); hits.append((b["t0"] + .45, SD[0], 0))
    elif b["kind"] == "g": hits.append((b["t0"] + .08, WH[wi % 2 if b["key"] != "loop" else 3], -1)); wi += 1
for t in T["texts"]:
    if t["style"] == "giant": hits.append((t["t0"] + .1, SD[1 + si % 4], -1)); si += 1
    elif t["style"] == "stack": hits.append((t["t0"] + .05, "HUD Screen - 01.wav", -4))
    elif t["style"] == "big": hits.append((t["t0"] + .3, "Flare two.wav", -6))
for t, nm, l in sorted(hits): add(nm, t, l)
# ---------------- sum, master
out = m + v[:, None]; out = out[:N]
open("_mix.f32", "wb").write(out.astype(np.float32).tobytes())
af = "loudnorm=I=-16:TP=-1.5:LRA=11:linear=true:print_format=summary"
p = subprocess.run([FF, "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "_mix.f32", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
j = json.loads(p.stderr[p.stderr.rfind("{"):p.stderr.rfind("}") + 1])
af = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,"
      "alimiter=limit=0.84:attack=3:release=60:level=false")
subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "_mix.f32", "-af", af, "-ar", str(SR), "-c:a", "pcm_s24le", "mix.wav"], check=True)
os.remove("_mix.f32"); json.dump(ev, open("sfx_events.json", "w"))
os.makedirs("shorts/stems", exist_ok=True); np.save("shorts/stems/voice.npy", v.astype(np.float32)); np.save("shorts/stems/music.npy", mus.astype(np.float32)); np.save("shorts/stems/sfx.npy", (m - mus).astype(np.float32))
print("sfx", len(ev), "| voice gain", round(gv, 1), "dB | mix.wav", round(N / SR, 1), "s")
