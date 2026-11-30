"""Lumpi River - levels of Samadhi (16:9): hook montage + welcome clip (muted) + body + THANKS FOR WATCHING 2.
usage: python assemble.py <out.mp4> [--stage montage|body|final]
Picture: montage (B-roll / two-shot + HyperFrames text), welcome, body_plain.mp4 + captions/cards + CTA, end screen.
Audio: cleaned voice (compress + even out + loudnorm), montage track MOONLIGHT -> body track Glass Current looped (steady middle, 2 s crossfades), planned SFX bus (numpy), limiter."""
import json, subprocess, sys, wave, re, glob, os
import numpy as np
from pathlib import Path
ROOT = Path("/Users/aktorking/Downloads/danmejia-engine"); FF = str(Path.home() / ".local/bin/ffmpeg"); FP = str(Path.home() / ".local/bin/ffprobe")
ESS = Path("/Users/aktorking/Documents/DAN FREE MIND HUB/DAN ESSENTIALS"); MUS = Path("/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SOUNDTRAX"); PK = ROOT / "library/sfx_dan/picks"
UI = "/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SFX/1000+UR.FASTEDITOR SFX/450 cinematic sound effects/"
OUT = sys.argv[1]; STAGE = sys.argv[sys.argv.index("--stage") + 1] if "--stage" in sys.argv else "all"
FD = "fd"; W = Path("mix"); W.mkdir(exist_ok=True); SR = 48000
def sh(*a): subprocess.run([FF, "-v", "error", "-y", *map(str, a)], check=True)
def dur(p): return float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip().strip(","))
ENC = ["-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30"]
MP = json.load(open("montage_plan.json")); S = MP["S"]; MD = round(MP["dur"] * 30) / 30
C = json.load(open("cut.json")); CW = C["words"]; T0 = C["T0"]
MAN = {m["key"]: m for m in json.load(open("broll/manifest.json"))} if os.path.exists("broll/manifest.json") else {}
# ---------------------------------------------------------------- montage picture
if STAGE in ("all", "montage"):
    from render_body import window, PW, PH
    import cv2
    parts = []
    for k, s in enumerate(S):
        d = round((s["b"] - s["a"]) * 30) / 30; n = round(d * 30); out = W / f"m{k}.mp4"
        flash = "" if k == 0 else ",fade=t=in:st=0:d=0.18:color=white"
        endf = f",fade=t=out:st={d-0.12:.3f}:d=0.12:color=white" if k == len(S) - 1 else ""
        zoom = f"scale=3840:2160:flags=lanczos,zoompan=z='1.0+0.05*on/{n}':d=1:x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':s=1920x1080:fps=30"
        if s["id"] == "H3":     # the two monks at that moment of the interview: slow push on the centred two-shot
            pa = round(s["a"] * 30); tmp = W / f"m{k}_raw.mp4"
            rd = subprocess.Popen([FF, "-v", "error", "-ss", f"{max(0, pa - 30) / 30:.5f}", "-i", "proxy.mp4", "-vf", f"trim=start_frame={pa - max(0, pa - 30)}:end_frame={pa - max(0, pa - 30) + n},setpts=PTS-STARTPTS", "-frames:v", str(n), "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
            wr = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", "30", "-i", "-", "-vf", f"format=yuv420p{flash}{endf}", "-an", *ENC, str(out)], stdin=subprocess.PIPE)
            i = 0
            while True:
                buf = rd.stdout.read(PW * PH * 3)
                if len(buf) < PW * PH * 3: break
                f = np.frombuffer(buf, dtype=np.uint8).reshape(PH, PW, 3); u = i / max(n - 1, 1); e = u * u * (3 - 2 * u); z = 1.12 + 0.22 * e
                x0, y0, w, h = window(z); sc = 1920 / w
                wr.stdin.write(cv2.warpAffine(f, np.array([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]], dtype=np.float32), (1920, 1080), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).tobytes()); i += 1
            wr.stdin.close(); wr.wait(); rd.wait()
        else:
            m = MAN["m1_hook_monk" if s["id"] == "H1" else "m3_hook_forest"]; sx = m.get("subject_x", 0.5); off = 0.4 if m["duration"] >= d + 1.0 else 0.0
            sh("-ss", off, "-i", m["file"], "-vf", f"framerate=fps=30:interp_start=0:interp_end=255:scene=100,scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080:'clip({sx:.3f}*iw-960,0,iw-1920)':'(ih-1080)/2',{zoom}{flash}{endf},format=yuv420p", "-an", "-frames:v", n, *ENC, out)
        parts.append(out)
    sh(*sum([["-i", p] for p in parts], []), "-filter_complex", "".join(f"[{k}:v]" for k in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=0[v]", "-map", "[v]", *ENC, W / "montage_plain.mp4")
    sh("-i", W / "montage_plain.mp4", "-i", "montage_text.mov", "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto:eof_action=pass,format=yuv420p[v]", "-map", "[v]", "-t", f"{MD:.3f}", *ENC, W / "montage.mp4")
    print("montage", dur(W / "montage.mp4"))
# ---------------------------------------------------------------- body: phrase subtitles + cards + CTA over body_plain
def body_of_src(src):
    for w in CW:
        if w["src"] >= src - 1e-6: return w["start"]
    return C["dur"]
CTA_T = round(body_of_src(2048.3) * 30) / 30
if STAGE in ("all", "body"):
    fc = f"[0:v][1:v]overlay=0:0:format=auto:eof_action=pass,ass=cards.ass:fontsdir={FD},ass=subs.ass:fontsdir={FD},format=yuv420p[v]"
    sh("-i", "body_plain.mp4", "-itsoffset", f"{CTA_T:.3f}", "-i", "cta_comment.mov", "-filter_complex_threads", "1", "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30", "-frames:v", str(round(C["dur"] * 30)), W / "body.mp4")
    print("body", dur(W / "body.mp4"), "CTA at body", CTA_T)
if STAGE not in ("all", "final"): sys.exit()
# ---------------------------------------------------------------- welcome (muted) + end screen
sh("-i", ESS / "DAN FREE MIND OUTSIDE WALK INTRO.mp4", "-vf", "framerate=fps=30:interp_start=0:interp_end=255:scene=100,scale=1920:1080,fade=t=in:st=0:d=0.12:color=white,format=yuv420p", "-an", *ENC, W / "welcome.mp4")
sh("-i", ESS / "THANKS FOR WATCHING 2.mp4", "-vf", "fps=30,scale=1920:1080,fade=t=in:st=0:d=0.3:color=white,format=yuv420p", "-an", *ENC, W / "end.mp4")
WD = dur(W / "welcome.mp4"); BD = dur(W / "body.mp4"); ED = dur(W / "end.mp4"); PRE = MD + WD; TOT = PRE + BD + ED
Path(W / "list.txt").write_text("".join(f"file '{n}'\n" for n in ["montage.mp4", "welcome.mp4", "body.mp4", "end.mp4"]))
sh("-f", "concat", "-safe", "0", "-i", W / "list.txt", "-c", "copy", W / "v_all.mp4")
print("timeline: montage", round(MD, 2), "welcome", round(WD, 2), "body", round(BD, 2), "end", round(ED, 2), "TOT", round(TOT, 2))
# ---------------------------------------------------------------- voices
VCH = "acompressor=threshold=-27dB:ratio=2.5:attack=10:release=250:makeup=3,volume=10dB,alimiter=limit=0.89:attack=5:release=80:level=disabled"
vparts = []
for k, s in enumerate(S):
    d = s["b"] - s["a"]; p = W / f"mv{k}.wav"; ms = int(s["t0"] * 1000)
    sh("-ss", s["a"], "-t", d, "-i", "voice_clean.wav", "-af", f"afade=t=in:st=0:d=0.03,afade=t=out:st={d-0.06:.3f}:d=0.06,adelay={ms}|{ms}", "-ar", SR, "-ac", 2, p); vparts.append(p)
mvo = W / "mvoice.wav"
sh(*sum([["-i", p] for p in vparts], []), "-filter_complex", f"amix=inputs={len(vparts)}:normalize=0,{VCH},loudnorm=I=-15:TP=-1.5:LRA=14", "-ar", SR, "-ac", 2, mvo)
vbody = W / "vbody.wav"
sh("-i", "voice_cut.wav", "-af", f"{VCH.replace('alimiter', 'dynaudnorm=f=500:g=15:p=0.9:m=8:s=6,alimiter')},loudnorm=I=-15.5:TP=-1.5:LRA=12,adelay={int(PRE*1000)}|{int(PRE*1000)}", "-ar", SR, "-ac", 2, vbody)
# ---------------------------------------------------------------- music: montage track -> body track (looped steady middle, 2 s crossfades)
def loop_chain(track, s0, s1, need, out):
    ncopy = int(need // (s1 - s0 - 2)) + 2
    inp = sum([["-i", MUS / track] for _ in range(ncopy)], [])
    flt = ";".join(f"[{i}:a]aresample={SR},aformat=channel_layouts=stereo,atrim={s0}:{s1},asetpts=PTS-STARTPTS[x{i}]" for i in range(ncopy)); prev = "x0"
    for i in range(1, ncopy): flt += f";[{prev}][x{i}]acrossfade=d=2:c1=tri:c2=tri[c{i}]"; prev = f"c{i}"
    sh(*inp, "-filter_complex", flt, "-map", f"[{prev}]", out)
mus_m = W / "mus_m.wav"; mus_b = W / "mus_b.wav"
OV = 1.6    # crossfade between the two songs
sh("-ss", 10, "-t", PRE + OV, "-i", MUS / "MOONLIGHT.mp3", "-af", f"aresample={SR},aformat=channel_layouts=stereo,loudnorm=I=-23:TP=-3:LRA=7,afade=t=in:st=0:d=0.5,afade=t=out:st={PRE - 0.4:.2f}:d={OV + 0.4:.2f}", "-ar", SR, mus_m)
loop_chain("Glass Current.mp3", 30, 250, BD + ED + 3, W / "chain_b.wav")
MB = BD + ED + OV - 0.4      # length of the body song before the delay: it ends exactly at the end of the video, fading over the last 2.6 s
sh("-i", W / "chain_b.wav", "-af", f"atrim=0:{MB:.3f},loudnorm=I=-27:TP=-3:LRA=7,afade=t=in:st=0:d={OV},afade=t=out:st={MB - 2.6:.2f}:d=2.6,adelay={int((PRE - OV + 0.4) * 1000)}|{int((PRE - OV + 0.4) * 1000)}", "-ar", SR, mus_b)
# ---------------------------------------------------------------- SFX bus (numpy), soft and varied
lv_file = Path("sfx_levels.json"); LV = json.load(open(lv_file)) if lv_file.exists() else {}
def level(p):
    if p in LV: return LV[p]
    r = subprocess.run([FF, "-hide_banner", "-nostats", "-t", "6", "-i", p, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.search(r"mean_volume: (-?[\d.]+) dB", r); LV[p] = float(m.group(1)) if m else -30.0; json.dump(LV, open(lv_file, "w")); return LV[p]
def pick(kind, n): return sorted(glob.glob(str(PK / kind / f"{kind}_{n}_*.wav")))[0]
bus = np.zeros((int(TOT * SR) + SR * 4, 2), dtype=np.float32); nsfx = [0]
def add(path, at, target, maxd=3.0, fade=0.08):
    """place one effect at time `at` (final timeline), normalised so its mean level over the first maxd s is `target` dB"""
    g = 10 ** ((target - level(path)) / 20)
    raw = subprocess.run([FF, "-v", "error", "-t", str(maxd), "-i", path, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True).stdout
    y = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy() * g
    k = min(int(fade * SR), len(y) // 2); y[-k:] *= np.linspace(1, 0, k)[:, None]
    i0 = int(round(at * SR))
    if i0 < 0: y = y[-i0:]; i0 = 0
    bus[i0:i0 + len(y)] += y[:max(0, len(bus) - i0)]; nsfx[0] += 1
SH = json.load(open("shots.json"))["shots"]; CWIN = {c[0]: (c[1], c[2]) for c in json.load(open("card_windows.json"))["cards"]}
IN_POOL = [("whoosh", 2), ("swoosh", 3), ("transition", 1), ("whoosh", 3), ("swoosh", 1), ("transition", 2), ("whoosh", 4), ("swoosh", 2), ("transition", 3), ("whoosh", 1), ("swoosh", 4)]
OUT_POOL = [("swoosh", 4), ("reverse", 2), ("swoosh", 3), ("reverse", 1)]
LVL = dict(whoosh=-36, swoosh=-36, transition=-37, reverse=-37, riser=-36, impact_hit=-32, boom_cinematic=-34, ting_ding=-33, swell_pad=-38, ui=-31, click_pop=-32, braam=-36)
# montage + welcome
add(pick("boom_cinematic", 3), 0.05, LVL["boom_cinematic"], 2.5)
for s in S[1:]: add(pick("whoosh", 3), s["t0"] - 0.08, LVL["whoosh"], 1.4)
add(pick("riser", 3), MD - 2.6, LVL["riser"], 2.8, 0.25)
add(pick("ting_ding", 3), MD + 1.45, LVL["ting_ding"], 2.2)       # "DAN FREE MIND" reveal
add(pick("transition", 4), PRE - 0.35, LVL["transition"], 1.8)     # into the body
add(pick("impact_hit", 3), PRE + 0.0, LVL["impact_hit"] - 2, 1.6)
# B-roll cuts
nb = 0
for s in SH:
    if s["type"] != "broll": continue
    kind, n = IN_POOL[nb % len(IN_POOL)]; t_in = PRE + s["f0"] / 30
    add(pick(kind, n), t_in - (0.10 if kind != "transition" else 0.2), LVL[kind], 1.8)
    if nb % 2 == 1:
        ko, no = OUT_POOL[(nb // 2) % len(OUT_POOL)]; add(pick(ko, no), PRE + s["f1"] / 30 - 0.12, LVL[ko], 1.5)
    nb += 1
# text cards
hud = [UI + "Digital HUD Interface Sounds/HUD Screen - 0%d.wav" % i for i in (1, 2, 3)]; sel = [UI + "Digital HUD Interface Sounds/Select - 0%d.wav" % i for i in (1, 2, 3)]
for j, cid in enumerate([k for k in CWIN if k.startswith("Q")]): add(hud[j % 3], PRE + CWIN[cid][0] - 0.03, LVL["ui"], 1.6)
for j, cid in enumerate([k for k in CWIN if k.startswith("L")]): add(sel[j % 3], PRE + CWIN[cid][0] - 0.02, LVL["ui"], 1.0); add(pick("impact_hit", 2), PRE + CWIN[cid][0] + 0.02, LVL["impact_hit"] - 1, 1.5)
KS = dict(K1=("impact_hit", 1), K2=("impact_hit", 3), K3=("swell_pad", 4), K4=("ting_ding", 1))
for cid, (kd, kn) in KS.items():
    if cid in CWIN: add(pick(kd, kn), PRE + CWIN[cid][0] - 0.03, LVL[kd], 3.0 if kd == "swell_pad" else 1.8, 0.4 if kd == "swell_pad" else 0.08)
# call to action (same sounds as the guided meditation)
CT = PRE + CTA_T
add(pick("whoosh", 1), CT + 0.40, -38, 1.4); add(pick("whoosh", 2), CT + 2.12, -38, 1.4); add(pick("whoosh", 4), CT + 3.60, -39, 1.4)
add(UI + "Buttons/Button_03.wav", CT + 1.50, -30, 0.8); add(UI + "Clicks/Click_02.wav", CT + 3.17, -29, 0.6); add(UI + "Digital HUD Interface Sounds/Notification.wav", CT + 3.30, -31, 1.4)
add(UI + "Buttons/Button_03.wav", CT + 4.05, -30, 0.8); add(UI + "Buttons/Button_03.wav", CT + 4.40, -30, 0.8)
# end screen
add(pick("whoosh", 4), PRE + BD - 0.1, -36, 1.4); add(pick("ting_ding", 2), PRE + BD + 0.2, LVL["ting_ding"] - 1, 2.6)
bus = np.clip(bus[: int(TOT * SR)], -1, 1)
sfx = W / "sfx_bus.wav"; w_ = wave.open(str(sfx), "wb"); w_.setnchannels(2); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((bus * 32767).astype(np.int16).tobytes()); w_.close()
print("sfx events", nsfx[0])
# ---------------------------------------------------------------- mix + mux
mix_in = [mvo, vbody, mus_m, mus_b, sfx]
sh(*sum([["-i", p] for p in mix_in], []), "-filter_complex", f"amix=inputs={len(mix_in)}:normalize=0:dropout_transition=0,volume=-1.5dB,alimiter=limit=0.89:attack=5:release=60:level=disabled,atrim=0:{TOT:.3f}[a]", "-map", "[a]", "-ar", SR, W / "mix.wav")
sh("-i", W / "v_all.mp4", "-i", W / "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", OUT)
print(OUT, f"montage {MD:.1f} + welcome {WD:.1f} + body {BD:.1f} + end {ED:.1f} = {TOT:.1f} s ({TOT/60:.2f} min)")
