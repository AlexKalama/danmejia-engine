"""Come to Awareness (16:9): hook montage + welcome clip + body + THANKS FOR WATCHING 2. Usage: python assemble.py <out.mp4> [--stage montage|body|final]"""
import json, subprocess, sys, wave, numpy as np
from pathlib import Path
ROOT = Path("/Users/aktorking/Downloads/danmejia-engine"); FF = str(Path.home() / ".local/bin/ffmpeg"); FP = str(Path.home() / ".local/bin/ffprobe")
ESS = Path("/Users/aktorking/Documents/DAN FREE MIND HUB/DAN ESSENTIALS"); MUS = Path("/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SOUNDTRAX")
ALL = Path("/Users/aktorking/Documents/DAN FREE MIND HUB/ALL BROLLS"); PK = ROOT / "library/sfx_dan/picks"
OUT = sys.argv[1]; STAGE = sys.argv[sys.argv.index("--stage") + 1] if "--stage" in sys.argv else "all"
FD = "test/fd"      # fonts for libass (Metropolis family, BodoniH, YU-Helvetica)
W = Path("mix"); W.mkdir(exist_ok=True)
def sh(*a): subprocess.run([FF, "-v", "error", "-y", *map(str, a)], check=True)
def dur(p): return float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip().strip(","))
ENC = ["-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30"]
MP = json.load(open("montage_plan.json")); S = MP["S"]; MD = round(MP["dur"] * 30) / 30
# ---------------- montage picture
if STAGE in ("all", "montage"):
    srcs = [(ALL / "small-group-of-people-meditating-above-the-clouds-during-sunrise-SBV-349251930-4K.mp4", 1.0, 1.0),
            (ALL / "4k-timelapse-sequence-of-bangkok-thailand-wat-arun-from-day-to-night-SBV-323771778-HD.mp4", 6.0, 1.0), None]
    parts = []
    for k, s in enumerate(S):
        d = round((s["b"] - s["a"]) * 30) / 30; out = W / f"m{k}.mp4"; n = round(d * 30)
        flash = "" if k == 0 else f",fade=t=in:st=0:d=0.18:color=white"
        endf = f",fade=t=out:st={d-0.12:.3f}:d=0.12:color=white" if k == 2 else ""
        zoom = f"scale=3840:2160:flags=lanczos,zoompan=z='1.0+0.05*on/{n}':d=1:x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':s=1920x1080:fps=30"
        if srcs[k]:
            p, off, sp = srcs[k]
            sh("-ss", off, "-i", p, "-vf", f"framerate=fps=30:interp_start=0:interp_end=255:scene=100,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,{zoom}{flash}{endf},format=yuv420p", "-an", "-frames:v", n, *ENC, out)
        else:   # Dan, calm, slow push-in; frames from cut_body at the same body time as the voice
            f0 = round(s["a"] * 30)
            sh("-i", "cut_body.mkv", "-vf", f"trim=start_frame={f0}:end_frame={f0+n},setpts=PTS-STARTPTS,fps=30,{zoom}{flash}{endf},format=yuv420p", "-an", "-frames:v", n, *ENC, out)
        parts.append(out)
    sh(*sum([["-i", p] for p in parts], []), "-filter_complex", "".join(f"[{k}:v]" for k in range(3)) + "concat=n=3:v=1:a=0[v]", "-map", "[v]", *ENC, W / "montage_plain.mp4")
    sh("-i", W / "montage_plain.mp4", "-i", "montage_text.mov", "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto:eof_action=pass,format=yuv420p[v]", "-map", "[v]", "-t", f"{MD:.3f}", *ENC, W / "montage.mp4")
    print("montage", dur(W / "montage.mp4"))
# ---------------- body: negative one-word captions + yellow cards over body_plain
if STAGE in ("all", "body"):
    D = dur("body_plain.mp4")
    fc = (f"[0:v]format=rgb24[v0];[v0][2:v]overlay=0:0:format=auto:eof_action=pass,format=rgb24,split[a][b];[b]negate[n];"
          f"[1:v]ass=words_mask.ass:fontsdir={FD},format=gray[m];[n][m]alphamerge[t];[a][t]overlay=0:0:format=auto,format=yuv420p,ass=cards.ass:fontsdir={FD}[v]")
    sh("-i", "body_plain.mp4", "-f", "lavfi", "-i", f"color=c=black:s=1920x1080:r=30:d={D:.3f}", "-itsoffset", "859.77", "-i", "cta_comment.mov", "-filter_complex_threads", "1", "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30", W / "body.mp4")
    print("body", dur(W / "body.mp4"))
if STAGE not in ("all", "final"): sys.exit()
# ---------------- welcome + end
sh("-i", ESS / "DAN FREE MIND INTRO MEDITATION TABLE.mp4", "-vf", "fps=30,scale=1920:1080,fade=t=in:st=0:d=0.12:color=white,format=yuv420p", "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "2", W / "welcome.mp4")
sh("-i", ESS / "THANKS FOR WATCHING 2.mp4", "-vf", "fps=30,scale=1920:1080,fade=t=in:st=0:d=0.3:color=white,format=yuv420p", "-an", *ENC, W / "end.mp4")
WD = dur(W / "welcome.mp4"); BD = dur(W / "body.mp4"); ED = dur(W / "end.mp4"); PRE = MD + WD; TOT = PRE + BD + ED
Path(W / "list.txt").write_text("".join(f"file '{n}'\n" for n in ["montage.mp4", "welcome.mp4", "body.mp4", "end.mp4"]))
sh("-f", "concat", "-safe", "0", "-i", W / "list.txt", "-c", "copy", W / "v_all.mp4")
# ---------------- audio
import os
VMON = "voice_v3.wav" if os.path.exists("voice_v3.wav") else "voice.wav"   # montage voice: pre-trim body time (voice_v3.wav exists only after a trim_v4 round)
vw = wave.open(VMON); vsr = vw.getframerate(); vy = np.frombuffer(vw.readframes(vw.getnframes()), dtype=np.int16).astype(np.float32).reshape(-1, vw.getnchannels())[:, 0] / 32768
def quiet(t, lim=0.12):
    xs = np.arange(max(t - lim, 0), t + lim, 0.01); r = [np.abs(vy[int(x * vsr):int((x + 0.01) * vsr)]).mean() for x in xs]; return float(xs[int(np.argmin(r))])
vparts = []; t = 0.0
for k, s in enumerate(S):
    a = quiet(s["a"]); b = quiet(s["b"]); d = b - a; p = W / f"mv{k}.wav"
    sh("-ss", a, "-t", d, "-i", VMON, "-af", f"afade=t=in:st=0:d=0.03,afade=t=out:st={d-0.06:.3f}:d=0.06,adelay={int(t*1000)}|{int(t*1000)}", "-ar", "48000", "-ac", "2", p); vparts.append(p); t += (s["b"] - s["a"])
vbody = W / "vbody.wav"
sh("-i", "voice.wav", "-af", f"acompressor=threshold=-27dB:ratio=2.5:attack=10:release=250:makeup=3,volume=10dB,alimiter=limit=0.89:attack=5:release=80:level=disabled,loudnorm=I=-15.5:TP=-1.5:LRA=14,adelay={int(PRE*1000)}|{int(PRE*1000)}", "-ar", "48000", "-ac", "2", vbody)
mvo = W / "mvoice.wav"
sh(*sum([["-i", p] for p in vparts], []), "-filter_complex", f"amix=inputs={len(vparts)}:normalize=0,acompressor=threshold=-27dB:ratio=2.5:attack=10:release=250:makeup=3,volume=10dB,alimiter=limit=0.89:attack=5:release=80:level=disabled,loudnorm=I=-15:TP=-1.5:LRA=14", "-ar", "48000", "-ac", "2", mvo)
# ONE music piece through the whole video (Dan: a meditation must not change tracks): Organlight Silence looped with 2 s crossfades, faded over the last 3 s only
trk = MUS / "Organlight Silence.mp3"; SEG0, SEG1 = 10.0, 250.0  # the track fades in/out by itself over its first ~8 s and last ~8 s: loop only the steady middle
ncopy = int(TOT // (SEG1 - SEG0 - 2)) + 2
inp = sum([["-i", trk] for _ in range(ncopy)], [])
flt = ";".join(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim={SEG0}:{SEG1},asetpts=PTS-STARTPTS[x{i}]" for i in range(ncopy)); prev = "x0"
for i in range(1, ncopy): flt += f";[{prev}][x{i}]acrossfade=d=2:c1=tri:c2=tri[c{i}]"; prev = f"c{i}"
sh(*inp, "-filter_complex", flt, "-map", f"[{prev}]", W / "chain.wav")
m2 = W / "m2.wav"
sh("-i", W / "chain.wav", "-t", TOT, "-af", f"loudnorm=I=-27:TP=-3:LRA=7,afade=t=in:st=0:d=1.0,afade=t=out:st={TOT-3:.2f}:d=3", "-ar", "48000", "-ac", "2", m2)
# welcome clip's own sound, + soft whooshes on the montage flashes / end-screen flash
wa = W / "welcome_a.wav"; sh("-i", W / "welcome.mp4", "-vn", "-af", f"volume=0.8,adelay={int(MD*1000)}|{int(MD*1000)}", "-ar", "48000", "-ac", "2", wa)
sfx = []
def whoosh(at, vol, name="whoosh_3"):
    f = sorted((PK / "whoosh").glob(f"{name}*"))[0]; p = W / f"sfx{len(sfx)}.wav"
    sh("-t", 1.4, "-i", f, "-af", f"volume={vol},adelay={int(at*1000)}|{int(at*1000)}", "-ar", "48000", "-ac", "2", p); sfx.append(p)
for s in S[1:]: whoosh(s["t0"] - 0.1, 0.16)
whoosh(PRE + BD - 0.1, 0.16)
UI = "/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SFX/1000+UR.FASTEDITOR SFX/450 cinematic sound effects/"
def ui(rel, at, vol, d=1.4):
    p = W / f"sfx{len(sfx)}.wav"; sh("-t", d, "-i", UI + rel, "-af", f"volume={vol},adelay={int(at*1000)}|{int(at*1000)}", "-ar", "48000", "-ac", "2", p); sfx.append(p)
CT = PRE + 859.77        # call-to-action graphic: its local 0 on the final timeline
whoosh(CT + 0.40, 0.12); whoosh(CT + 2.12, 0.12); whoosh(CT + 3.60, 0.10)
ui("Buttons/Button_03.wav", CT + 1.50, 0.28, 0.8)                         # Comment pressed
ui("Clicks/Click_02.wav", CT + 3.17, 0.30, 0.6)                           # Subscribe clicked
ui("Digital HUD Interface Sounds/Notification.wav", CT + 3.30, 0.20, 1.4)  # bell
ui("Buttons/Button_03.wav", CT + 4.05, 0.28, 0.8); ui("Buttons/Button_03.wav", CT + 4.40, 0.28, 0.8)   # Like, Share
mix_in = [mvo, vbody, m2, *sfx]     # welcome clip's own sound is NOT mixed in (background noise): music only under it
sh(*sum([["-i", p] for p in mix_in], []), "-filter_complex", f"amix=inputs={len(mix_in)}:normalize=0:dropout_transition=0,alimiter=limit=0.89:attack=5:release=60:level=disabled,atrim=0:{TOT:.3f}[a]", "-map", "[a]", "-ar", "48000", W / "mix.wav")
sh("-i", W / "v_all.mp4", "-i", W / "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", OUT)
print(OUT, f"montage {MD:.1f} + welcome {WD:.1f} + body {BD:.1f} + end {ED:.1f} = {TOT:.1f} s ({TOT/60:.2f} min)")
