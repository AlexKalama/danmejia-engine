"""v2: hook + welcome (muted) + title + body + end screen. usage: assemble2.py <out.mp4> [--stage hook|body|final]"""
import json, subprocess, sys, wave, re, glob, os
import numpy as np, cv2
from pathlib import Path
import sys as _sys, os as _os; _sys.path.append(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))); from venc import x264  # DAN_VENC encoder switch (tools/venc.py); unset = libx264, args unchanged
ROOT = Path("/Users/aktorking/Downloads/danmejia-engine"); FF = str(Path.home() / ".local/bin/ffmpeg"); FP = str(Path.home() / ".local/bin/ffprobe")
ESS = Path("/Users/aktorking/Documents/DAN FREE MIND HUB/DAN ESSENTIALS"); MUS = Path("/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SOUNDTRAX"); PK = ROOT / "library/sfx_dan/picks"
UI = "/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SFX/1000+UR.FASTEDITOR SFX/450 cinematic sound effects/"
OUT = sys.argv[1]; STAGE = sys.argv[sys.argv.index("--stage") + 1] if "--stage" in sys.argv else "all"
W = Path("mix2"); W.mkdir(exist_ok=True); SR = 48000; FD = "fd"
def sh(*a): subprocess.run([FF, "-v", "error", "-y", *map(str, a)], check=True)
def dur(p): return float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip().strip(","))
ENC = [*x264("-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p"), "-r", "30"]
FILM = "noise=alls=6:allf=t,vignette=PI/6"          # one film texture over everything we shot or composited
HP = json.load(open("hook_plan.json")); S = HP["S"]; MD = round(HP["dur"] * 30) / 30; C = json.load(open("cut2.json")); CW = C["words"]; TD = 3.6
SH = json.load(open("shots2.json"))["shots"]; SPEC = {s["id"]: s for s in json.load(open("mg/spec.json"))}
def body_of(raw):
    for w in CW:
        if w["src"] >= raw - 1e-6: return w["start"]
    return C["dur"]
if STAGE in ("all", "hook"):
    sys.argv = ["x", "none"]; import render2 as R
    parts = []
    for k, s in enumerate(S):
        n = round((s["b"] - s["a"]) * 30); base = W / f"h{k}_b.mp4"
        if s["base"] == "talk":
            pa = round(s["a"] * 30); bs = max(0, pa - 30)
            rd = subprocess.Popen([FF, "-v", "error", "-ss", f"{bs/30:.5f}", "-i", "proxy2.mp4", "-vf", f"trim=start_frame={pa-bs}:end_frame={pa-bs+n},setpts=PTS-STARTPTS", "-frames:v", str(n), "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
            wr = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", "30", "-i", "-", "-an", *ENC, str(base)], stdin=subprocess.PIPE); i = 0
            while True:
                b = rd.stdout.read(R.PW * R.PH * 3)
                if len(b) < R.PW * R.PH * 3: break
                f = np.frombuffer(b, np.uint8).reshape(R.PH, R.PW, 3); u = i / max(n - 1, 1); x0, y0, w, h = R.window(1.08 + .07 * u * u * (3 - 2 * u)); sc = 1920 / w
                wr.stdin.write(cv2.warpAffine(f, np.array([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]], np.float32), (1920, 1080), flags=cv2.INTER_CUBIC).tobytes()); i += 1
            wr.stdin.close(); wr.wait(); rd.wait()
        else:
            if base.exists(): base.unlink()
            R.broll_piece(dict(f0=0, f1=n, key=s["base"]), str(base), k)
        out = W / f"h{k}.mp4"
        sh("-i", base, "-i", f"mg/{s['id']}.mov", "-filter_complex", f"[0:v][1:v]overlay=0:0:format=auto:eof_action=pass,{FILM}" + (",fade=t=in:st=0:d=0.12:color=white" if k else "") + (f",fade=t=out:st={n/30-.1:.3f}:d=0.1:color=white" if k == len(S) - 1 else "") + ",format=yuv420p[v]", "-map", "[v]", "-frames:v", n, "-an", *ENC, out); parts.append(out)
    sh(*sum([["-i", p] for p in parts], []), "-filter_complex", "".join(f"[{k}:v]" for k in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=0[v]", "-map", "[v]", *ENC, W / "hook.mp4")
    n = round(TD * 30); tb = W / "title_b.mp4"
    if tb.exists(): tb.unlink()
    R.broll_piece(dict(f0=0, f1=n, key="t00_title"), str(tb), 0)
    sh("-i", tb, "-i", "mg/title.mov", "-filter_complex", f"[0:v][1:v]overlay=0:0:format=auto:eof_action=pass,{FILM},fade=t=in:st=0:d=0.14:color=white,format=yuv420p[v]", "-map", "[v]", "-frames:v", n, "-an", *ENC, W / "title.mp4")
    print("hook", dur(W / "hook.mp4"), "title", dur(W / "title.mp4"))
CTA_T = round((body_of(2052.3) - 3.17) * 30) / 30
if STAGE in ("all", "body"):
    fc = f"[0:v][1:v]overlay=0:0:format=auto:eof_action=pass,{FILM},ass=subs2.ass:fontsdir={FD},format=yuv420p[v]"
    sh("-i", "body2_plain.mp4", "-itsoffset", f"{CTA_T:.3f}", "-i", "cta_comment.mov", "-filter_complex_threads", "1", "-filter_complex", fc, "-map", "[v]", "-frames:v", round(C["dur"] * 30), *ENC, W / "body.mp4")
    print("body", dur(W / "body.mp4"), "CTA at", CTA_T)
if STAGE not in ("all", "final"): sys.exit()
# ------------------------------------------------------------- welcome (muted) + end
sh("-i", ESS / "DAN FREE MIND OUTSIDE WALK INTRO.mp4", "-loop", 1, "-t", 0.32, "-i", "mg/tex/sunset.png", "-filter_complex", "[0:v]framerate=fps=30:interp_start=0:interp_end=255:scene=100,scale=1920:1080,format=yuv420p[a];[1:v]format=rgba,fade=t=out:st=0.0:d=0.3:alpha=1[s];[a][s]overlay=0:0:eof_action=pass,format=yuv420p[v]", "-map", "[v]", "-an", *ENC, W / "welcome.mp4")
sh("-i", ESS / "THANKS FOR WATCHING 2.mp4", "-vf", "fps=30,scale=1920:1080,fade=t=in:st=0:d=0.3:color=white,format=yuv420p", "-an", *ENC, W / "end.mp4")
WD = dur(W / "welcome.mp4"); BD = dur(W / "body.mp4"); ED = dur(W / "end.mp4"); TT = dur(W / "title.mp4"); PRE = MD + WD + TT; TOT = PRE + BD + ED
(W / "list.txt").write_text("".join(f"file '{n}'\n" for n in ["hook.mp4", "welcome.mp4", "title.mp4", "body.mp4", "end.mp4"]))
sh("-f", "concat", "-safe", "0", "-i", W / "list.txt", "-c", "copy", W / "v_all.mp4")
print("timeline hook", round(MD, 2), "welcome", round(WD, 2), "title", round(TT, 2), "body", round(BD, 2), "end", round(ED, 2), "TOT", round(TOT, 2))
# ------------------------------------------------------------- voice (clean, close, even; no pumping)
VCH = "acompressor=threshold=-33dB:ratio=1.9:attack=14:release=170:knee=6:makeup=1,volume=14dB,alimiter=limit=0.89:attack=5:release=90:level=disabled"
vp = []
for k, s in enumerate(S):
    d = s["b"] - s["a"]; p = W / f"mv{k}.wav"; ms = int(s["t0"] * 1000)
    sh("-ss", s["a"], "-t", d, "-i", "voice2_clean.wav", "-af", f"afade=t=in:st=0:d=0.02,afade=t=out:st={d-.05:.3f}:d=0.05,adelay={ms}|{ms}", "-ar", SR, "-ac", 2, p); vp.append(p)
mvo = W / "mvoice.wav"
sh(*sum([["-i", p] for p in vp], []), "-filter_complex", f"amix=inputs={len(vp)}:normalize=0,{VCH},loudnorm=I=-15:TP=-1.5:LRA=8", "-ar", SR, "-ac", 2, mvo)
vbody = W / "vbody.wav"; dl = int(PRE * 1000)
sh("-i", "voice2_cut.wav", "-af", f"{VCH},loudnorm=I=-15.5:TP=-1.5:LRA=7,adelay={dl}|{dl}", "-ar", SR, "-ac", 2, vbody)
# ------------------------------------------------------------- music
OV = 1.6
def loop_chain(track, s0, s1, need, out):
    n = int(need // (s1 - s0 - 2)) + 2; inp = sum([["-i", MUS / track] for _ in range(n)], [])
    f = ";".join(f"[{i}:a]aresample={SR},aformat=channel_layouts=stereo,atrim={s0}:{s1},asetpts=PTS-STARTPTS[x{i}]" for i in range(n)); prev = "x0"
    for i in range(1, n): f += f";[{prev}][x{i}]acrossfade=d=2:c1=tri:c2=tri[c{i}]"; prev = f"c{i}"
    sh(*inp, "-filter_complex", f, "-map", f"[{prev}]", out)
mus_m = W / "mus_m.wav"; mus_b = W / "mus_b.wav"; MEND = MD + WD
# hook song ends exactly with the welcome clip; the body song starts on the first frame after it
sh("-ss", 10, "-t", MEND, "-i", MUS / "MOONLIGHT.mp3", "-af", f"aresample={SR},aformat=channel_layouts=stereo,loudnorm=I=-23:TP=-3:LRA=7,afade=t=in:st=0:d=0.5,afade=t=out:st={MEND - .3:.2f}:d=0.3", "-ar", SR, mus_m)
def two(track, s0, s1, out):
    sh("-i", track, "-i", track, "-filter_complex", f"[0:a]aresample={SR},aformat=channel_layouts=stereo,atrim={s0}:{s1},asetpts=PTS-STARTPTS[a];[1:a]aresample={SR},aformat=channel_layouts=stereo,atrim={s0}:{s1},asetpts=PTS-STARTPTS[b];[a][b]acrossfade=d=8:c1=tri:c2=tri[o]", "-map", "[o]", out)
two("music_body.mp3", 6, 570, W / "chain_b.wav")
MB = TT + BD + ED; dm = int(MEND * 1000)
sh("-i", W / "chain_b.wav", "-af", f"atrim=0:{MB:.3f},loudnorm=I=-28.5:TP=-3:LRA=7,afade=t=in:st=0:d=0.12,afade=t=out:st={MB-2.6:.2f}:d=2.6,adelay={dm}|{dm}", "-ar", SR, mus_b)
# ------------------------------------------------------------- SFX bus: soft, varied, on the visual hits
lv = Path("sfx_levels.json"); LV = json.load(open(lv)) if lv.exists() else {}
def level(p):
    if p in LV: return LV[p]
    r = subprocess.run([FF, "-hide_banner", "-nostats", "-t", "6", "-i", p, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr; m = re.search(r"mean_volume: (-?[\d.]+) dB", r); LV[p] = float(m.group(1)) if m else -30.0; json.dump(LV, open(lv, "w")); return LV[p]
def pick(k, n): return sorted(glob.glob(str(PK / k / f"{k}_{n}_*.wav")))[0]
from sfx_tame import tame
bus = np.zeros((int(TOT * SR) + SR * 4, 2), np.float32); nn = [0]
def add(path, at, target, maxd=2.5, fade=.08):
    g = 10 ** ((target - level(path)) / 20); raw = subprocess.run([FF, "-v", "error", "-t", str(maxd), "-i", path, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True).stdout; y = np.frombuffer(raw, np.float32).reshape(-1, 2).copy() * g
    k = min(int(fade * SR), len(y) // 2); y[-k:] *= np.linspace(1, 0, k)[:, None]; y = tame(y, SR); i0 = max(0, int(round(at * SR))); bus[i0:i0 + len(y)] += y[:max(0, len(bus) - i0)]; nn[0] += 1
LVL = dict(whoosh=-36, swoosh=-36, transition=-37, reverse=-37, riser=-36, impact_hit=-31, boom_cinematic=-33, ting_ding=-33, swell_pad=-38, ui=-31, click_pop=-31, braam=-35, glitch=-37)
HUD = [UI + f"Digital HUD Interface Sounds/HUD Screen - 0{i}.wav" for i in (1, 2, 3)]; SEL = [UI + f"Digital HUD Interface Sounds/Select - 0{i}.wav" for i in (1, 2, 3)]
PATHS = json.load(open("sfx_paths.json"))
def P(prefix): return next(v for k, v in PATHS.items() if k.startswith(prefix))
PK_ = {}
def peak_of(p):
    if p not in PK_:
        y = np.frombuffer(subprocess.run([FF, "-v", "error", "-t", "8", "-i", p, "-ac", "1", "-ar", "22050", "-f", "f32le", "-"], capture_output=True).stdout, np.float32); PK_[p] = float(np.argmax(np.convolve(np.abs(y), np.ones(600) / 600, "same")) / 22050)
    return PK_[p]
def hit(path, at, target, before=.9, after=.8, fin=.04, fout=.14):
    """place an effect so its loudest moment lands exactly on `at`"""
    pk = peak_of(path); st = max(0, pk - before); g = 10 ** ((target - level(path)) / 20)
    raw = subprocess.run([FF, "-v", "error", "-ss", f"{st:.3f}", "-t", f"{pk - st + after:.3f}", "-i", path, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True).stdout; y = np.frombuffer(raw, np.float32).reshape(-1, 2).copy() * g
    k = min(int(fin * SR), len(y) // 3); y[:k] *= np.linspace(0, 1, k)[:, None]; k2 = min(int(fout * SR), len(y) // 3); y[-k2:] *= np.linspace(1, 0, k2)[:, None]
    y = tame(y, SR); i0 = int(round((at - (pk - st)) * SR))
    if i0 < 0: y = y[-i0:]; i0 = 0
    bus[i0:i0 + len(y)] += y[:max(0, len(bus) - i0)]; nn[0] += 1
LOW = ["Whoosh low slow", "5_Classical_Whoosh", "whoosh 4 Low", "sound_garage-glitch-fx-transitions-8", "soulfuljamtracks-glitch-fx-transitions-4", "CINEMATIC GLITCH (29)"]
GL = ["CINEMATIC GLITCH (37)", "sound_garage-glitch-fx-transitions-5", "sound_garage-glitch-fx-transitions-9", "glitch 05", "CINEMATIC GLITCH (29)"]
SUB = ["Cinematic Sub Drop - 01", "Cinematic Sub Drop - 03", "Cinematic Sub Drop - 02", "Cinematic Sub Drop - 05", "Cinematic Sub Drop - 04"]
RIS = ["Riser Dark", "Deep riser two", "Riser 4", "Deep riser.wav"]
HD = [P("HUD Screen - 01"), P("HUD Screen - 02"), P("HUD Screen - 03")]
sb_ = [0]; gl_ = [0]
def sub(at, lv=-30): hit(P(SUB[sb_[0] % len(SUB)]), at, lv, .02, 1.6, .005, .5); sb_[0] += 1
def glitch(at, lv=-34): hit(P(GL[gl_[0] % len(GL)]), at, lv, .25, .55); gl_[0] += 1
# ---- hook: camera click on each sunset flash, dark hits on the giant words, one flare riser that peaks on the cut into the welcome clip. Nothing over the welcome clip itself.
HFX = json.load(open("hook_fx.json"))
for s in S:
    fx = HFX[s["id"]]
    if s["t0"] > 0: hit(P("camera-shutter-click"), s["t0"] - .03, -27, .03, .3, .003, .1)
    hit(HD[0], s["t0"] + fx["units"][0] + .02, -37, .02, .6)      # one per segment, three in the whole hook
    if fx["giant"] is not None: sub(s["t0"] + fx["giant"] + .03, -28); glitch(s["t0"] + fx["giant"] + .02, -35)
def riser_into(at, name, lv, before):
    pk = peak_of(P(name)); st = max(0, pk - before); g = 10 ** ((lv - level(P(name))) / 20)
    raw = subprocess.run([FF, "-v", "error", "-ss", f"{st:.3f}", "-t", f"{pk - st:.3f}", "-i", P(name), "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True).stdout; y = np.frombuffer(raw, np.float32).reshape(-1, 2).copy() * g
    k = int(.25 * SR); y[:k] *= np.linspace(0, 1, k)[:, None]; k2 = int(.012 * SR); y[-k2:] *= np.linspace(1, 0, k2)[:, None]; y = tame(y, SR); i0 = int(round((at - (pk - st)) * SR)); i0 = max(i0, 0); bus[i0:i0 + len(y)] += y; nn[0] += 1
riser_into(MD, "Flare two", -30, 2.6); riser_into(MD, "Deep riser two", -33, 2.6)
# title + body start (the first sound after the welcome clip is at its last frame)
T0 = MD + WD; hit(P("Whoosh low slow"), T0 + .45, -34, .4, .9); sub(T0 + .38, -30); glitch(T0 + .4, -36); hit(P("Whoosh low slow"), PRE + .02, -36, .25, .6)
nb = 0
for s in SH:
    t0 = PRE + s["f0"] / 30; t1 = PRE + s["f1"] / 30
    if s["type"] == "broll":
        hit(P(LOW[nb % len(LOW)]), t0, -35, .55, .6); nb += 1
    elif s["type"] == "fx":
        sp = SPEC[s["id"]]; ty = sp["type"]
        if ty == "poster": hit(P(RIS[nb % len(RIS)]), t0 + sp["at"] + .02, -35, max(sp["at"], .25), .02, .12, .02); sub(t0 + sp["at"] + .04, -28); glitch(t0 + sp["at"] + .03)
        elif ty == "silhouette": hit(P("Whoosh low slow"), t0, -33, .4, .8); sub(t0 + .2, -29); glitch(t0 + .08, -35)
        elif ty == "map": hit(HD[0], t0 + .1, -33, .02, 1.2); glitch(t0 + .02, -34); hit(P("whoosh 4 Low"), t1 - .15, -34, .2, .2)
        elif ty == "wave": hit(P("Whoosh low slow"), t0, -34, .4, 1.0)
        elif ty == "stack":
            hit(P("whoosh 4 Low"), t0 + .15, -33, .2, .2)
            for c in sp.get("cards", []):
                if c.get("off") is not None: hit(P("whoosh 4 Low"), t0 + c["off"] + .15, -33, .2, .2); glitch(t0 + c["off"] + .2, -38)
        elif ty == "calendar": hit(P("whoosh 4 Low"), t0 + .15, -33, .2, .2); hit(P("whoosh 4 Low"), t0 + sp["flip"] + .2, -33, .2, .2); sub(t0 + sp["flip"] + .45, -30)
        elif ty == "chips":
            for c in sp["items"]: glitch(t0 + c["at"] + .01, -35)
        elif ty == "arc":
            hit(HD[1], t0 + sp["words"][0]["at"], -39, .02, .5); glitch(t0 + sp["words"][-1]["at"] + .02, -36)
        elif ty == "q": hit(HD[0], t0 + .03, -35, .02, 1.0); sub(t0 + sp["at"] + .05, -30); glitch(t0 + sp["at"] + .04, -36)
        elif ty == "bar": hit(HD[0], t0 + .05, -36, .02, 1.0)
        elif ty == "spiral": hit(P("Reverse riser 01"), t0 + sp["coil"] + .15, -35, 1.0, .05, .3, .05); sub(t0 + sp["coil"] + .18, -31)
        elif ty == "tags":
            for c in sp["items"]: glitch(t0 + c["at"] + .01, -37)
CT = PRE + CTA_T
glitch(CT + .35, -36); hit(HD[0], CT + 1.5, -35, .02, .7); hit(P("whoosh 4 Low"), CT + 2.15, -35, .2, .2); glitch(CT + 3.18, -34); hit(HD[0], CT + 3.3, -35, .02, .8); glitch(CT + 4.07, -36); glitch(CT + 4.42, -36)
hit(P("Whoosh low slow"), PRE + BD + .02, -34, .4, .9); sub(PRE + BD + .1, -31)
bus = np.clip(bus[:int(TOT * SR)], -1, 1); w_ = wave.open(str(W / "sfx.wav"), "wb"); w_.setnchannels(2); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((bus * 32767).astype(np.int16).tobytes()); w_.close(); print("sfx events", nn[0])
ins = [mvo, vbody, mus_m, mus_b, W / "sfx.wav"]
sh(*sum([["-i", p] for p in ins], []), "-filter_complex", f"amix=inputs={len(ins)}:normalize=0:dropout_transition=0,volume=-1.5dB,alimiter=limit=0.79:attack=3:release=60:level=disabled,atrim=0:{TOT:.3f}[a]", "-map", "[a]", "-ar", SR, W / "mix.wav")
if "--remux" in sys.argv: sh("-i", sys.argv[sys.argv.index("--remux") + 1], "-i", W / "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", OUT)   # sound-only change: the approved picture is untouched
else: sh("-i", W / "v_all.mp4", "-i", W / "mix.wav", "-map", "0:v", "-map", "1:a", *x264("-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p"), "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", OUT)
print(OUT, f"= {TOT:.1f} s ({TOT/60:.2f} min)")
