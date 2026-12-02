"""OUTDATED (Dan 2026-11-01: Shorts get no montage and no welcome clip; music must run from frame 0 through the outro, easing down over it). Rework before reuse.
Assemble a finished Short: hook montage + welcome clip + body + Shorts outro, with sound design.
Usage: python3 tools/assemble_short.py <edit_dir> <out.mp4>
Structure (Dan, 2026-10-29): fast 3-snippet montage with its own track -> welcome clip -> body (own track, cleaned
voice, captions already burned in final-v4.mp4) -> SHORTS OUTRO FOOTAGE as-is. Body music runs through the outro and
fades out over 2 s.
"""
import subprocess, sys, json
sys.exit("tools/assemble_short.py is retired: it adds a montage, a welcome clip and the retired SHORTS OUTRO FOOTAGE.mov. Use the dan-shorts-chop builders (sb.py, tools/cinematic/shorts_render.py, tb.py), which end on edits/book-doc/gfx/out/v_outro_a.mp4.")
from pathlib import Path
import sys as _sys, os as _os; _sys.path.append(_os.path.dirname(_os.path.abspath(__file__))); from venc import x264  # DAN_VENC encoder switch (tools/venc.py); unset = libx264, args unchanged
ROOT = Path(__file__).resolve().parents[1]
FF = str(Path.home() / ".local/bin/ffmpeg"); FP = str(Path.home() / ".local/bin/ffprobe")
E = Path(sys.argv[1]); OUT = sys.argv[2]
ESS = Path("/Users/aktorking/Documents/DAN FREE MIND HUB/DAN ESSENTIALS")
MUS = Path("/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SOUNDTRAX")
PK = ROOT / "library/sfx_dan/picks"
W = ROOT / "work_short"; W.mkdir(exist_ok=True)
def sh(*a): subprocess.run([FF, "-v", "error", "-y", *map(str, a)], check=True)
def dur(p): return float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip().strip(","))
def first(d, pat): return sorted((PK / d).glob(pat))[0]

# 1. clean voice of the whole cut (same chain Dan approved)
voice = W / "voice.wav"
M = ROOT / "library/models/rnnoise-bd.rnnn"
sh("-i", E / "cut.mp4", "-vn", "-af", f"highpass=f=70,arnndn=m={M}:mix=0.9,afftdn=nr=6:nf=-45,deesser=i=0.35:f=0.5,equalizer=f=180:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-21dB:ratio=2.6:attack=12:release=140:makeup=3,loudnorm=I=-16:TP=-1.5:LRA=7", "-ar", "48000", "-ac", "2", voice)

# 2. montage snippets (cut-timeline ranges), strongest first, no payoff
SN = [
 dict(a=38.09, b=42.45, lines=[(0.25, [("If you ", 0), ("die", 1), (" tomorrow,", 0)]), (2.1, [("life just keeps ", 0), ("going", 2)])]),
 dict(a=32.16, b=35.28, lines=[(0.15, [("They're like, ", 0), ("oh", 1)]), (1.4, [("why this happens ", 0)]), (1.8, [("to me?", 2)])]),
 dict(a=59.40, b=63.30, lines=[(0.2, [("there is ", 0), ("nothing", 1), (" to do,", 0)]), (2.45, [("nowhere to ", 0), ("go", 2)])]),
]
FL = 0.10  # white flash fade
segs = []; t0 = 0.0; ev = []
for i, s in enumerate(SN):
    d = s["b"] - s["a"]
    f = W / f"m{i}.mp4"
    sh("-ss", s["a"], "-t", d, "-i", E / "base-plain.mp4", "-vf",
       f"scale=1080:1920,fps=30,zoompan=z='1.0+0.06*on/{int(d*30)}':d=1:x='iw/2-iw/zoom/2':y='ih*0.40-ih/zoom*0.40':s=1080x1920:fps=30,"
       f"fade=t=in:st=0:d={FL}:color=white,fade=t=out:st={d-FL:.2f}:d={FL}:color=white", "-an", *x264("-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p"), f)
    segs.append((f, d, t0)); 
    for (lt, parts) in s["lines"]: ev.append((t0 + lt, t0 + d - 0.05, parts, [x for x in s["lines"]].index((lt, parts))))
    t0 += d
MD = t0
sh(*sum([["-i", f] for f, _, _ in segs], []), "-filter_complex", "".join(f"[{k}:v]" for k in range(3)) + "concat=n=3:v=1:a=0[v]", "-map", "[v]", *x264("-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p"), W / "montage_raw.mp4")

# ASS text: YU-Helvetica Bold, tight, white; 1 = yellow, 2 = BodoniH italic yellow. Pop-in with a short blur, slides up 24 px.
def ts(t): h, r = divmod(max(t, 0), 3600); m, s = divmod(r, 60); return f"{int(h)}:{int(m):02d}:{s:05.2f}"
Y = "&H0000F5F5&"; Wh = "&H00FFFFFF&"
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "", "[V4+ Styles]",
 "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
 f"Style: M,YU-Helvetica,104,{Wh},{Wh},&H00000000,&H78000000,1,0,0,0,100,100,-4,0,1,0,4,5,0,0,0,1", "",
 "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for (a, b, parts, idx) in ev:
    y = 1210 + idx * 120
    txt = ""
    for t, k in parts:
        if k == 1: txt += f"{{\\c{Y}}}{t}{{\\c{Wh}}}"
        elif k == 2: txt += f"{{\\fnBodoniH\\i1\\b1\\c{Y}\\fs128\\fsp-6}}{t}{{\\fnYU-Helvetica\\i0\\fs104\\fsp-4\\c{Wh}}}"
        else: txt += t
    ass.append(f"Dialogue: 1,{ts(a)},{ts(b)},M,,0,0,0,,{{\\an5\\fad(60,60)\\blur1\\fscx88\\fscy88\\move(540,{y+26},540,{y},0,140)\\t(0,140,\\fscx100\\fscy100)}}{txt}")
(W / "montage.ass").write_text("\n".join(ass) + "\n")
fonts = ROOT / "library/fonts/dan-exact"
sh("-i", W / "montage_raw.mp4", "-vf", f"ass={W/'montage.ass'}:fontsdir={fonts}", *x264("-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p"), W / "montage.mp4")

# 3. welcome clip, centre-cropped to 9:16 (silent; the sound design carries it)
WEL = ESS / "INTRO DAN MEDITATE.mp4"; WD = dur(WEL)
sh("-i", WEL, "-filter_complex", "[0:v]fps=30,split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40,eq=brightness=-0.25[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2,fade=t=in:st=0:d=0.12:color=white[v]", "-map", "[v]", "-an", *x264("-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p"), W / "welcome.mp4")

# 4. body video + outro as they are
BODY = E / "final-v4.mp4"; BD = dur(BODY)
OUTRO = ESS / "SHORTS OUTRO FOOTAGE.mov"; OD = dur(OUTRO)
sh("-i", OUTRO, "-vf", "fps=30,scale=1080:1920", *x264("-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p"), "-c:a", "aac", "-ar", "48000", "-ac", "2", W / "outro.mp4")
sh("-i", BODY, "-an", "-c:v", "copy", W / "body_v.mp4")
(W / "list.txt").write_text("".join(f"file '{p}'\n" for p in [W / "montage.mp4", W / "welcome.mp4", W / "body_v.mp4"]))
sh("-f", "concat", "-safe", "0", "-i", W / "list.txt", *x264("-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p"), "-an", W / "v_main.mp4")
sh("-i", W / "v_main.mp4", "-i", W / "outro.mp4", "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v]", "-map", "[v]", *x264("-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", short_final=True), W / "v_all.mp4")

# 5. audio: montage track (fast) under montage+welcome, body track under body+outro, voice cleaned, SFX
PRE = MD + WD; TOT = PRE + BD + OD
def music(name, start, length, db, fin=0.0, fout=0.0, ss=0):
    out = W / (name.replace(" ", "_") + f"_{int(start*10)}.wav")
    af = f"loudnorm=I={db}:TP=-2:LRA=7,afade=t=in:st=0:d={fin}" if fin else f"loudnorm=I={db}:TP=-2:LRA=7"
    if fout: af += f",afade=t=out:st={length-fout:.2f}:d={fout}"
    af += f",adelay={int(start*1000)}|{int(start*1000)}"
    sh("-ss", ss, "-t", length, "-i", MUS / f"{name}.mp3" if not name.startswith("/") else name, "-af", af, "-ar", "48000", "-ac", "2", out); return out
m1 = music("Lemon Voltage", 0, PRE, -21, 0.0, 0.35)
body_music = E / ".sfx/music.wav"
m2 = W / "bodymusic.wav"
bl = BD + OD
sh("-i", body_music, "-t", bl, "-af", f"loudnorm=I=-23.5:TP=-2:LRA=7,afade=t=in:st=0:d=0.6,afade=t=out:st={bl-2:.2f}:d=2,adelay={int(PRE*1000)}|{int(PRE*1000)}", "-ar", "48000", "-ac", "2", m2)
# voice: montage snippets then the body voice
vparts = []
t = 0.0
for i, s in enumerate(SN):
    d = s["b"] - s["a"]; p = W / f"v{i}.wav"
    sh("-ss", s["a"], "-t", d, "-i", voice, "-af", f"afade=t=in:st=0:d=0.03,afade=t=out:st={d-0.08:.2f}:d=0.08,adelay={int(t*1000)}|{int(t*1000)}", p); vparts.append(p); t += d
pb = W / "vbody.wav"; sh("-i", voice, "-af", f"adelay={int(PRE*1000)}|{int(PRE*1000)}", pb); vparts.append(pb)
# SFX (kept low and balanced)
sf = []
def sfx(path, at, vol, ln=None):
    p = W / f"sfx_{len(sf)}.wav"; af = f"volume={vol},adelay={int(at*1000)}|{int(at*1000)}"
    sh(*(["-t", ln] if ln else []), "-i", path, "-af", af, "-ar", "48000", "-ac", "2", p); sf.append(p)
wh = first("whoosh", "whoosh_3*"); gl = first("glitch", "glitch_4*"); hit = first("impact_hit", "impact_hit_3*"); rs = first("riser", "riser_3*")
cut1 = segs[1][2]; cut2 = segs[2][2]
sfx(wh, cut1 - 0.12, 0.22); sfx(wh, cut2 - 0.12, 0.22); sfx(gl, 0.0, 0.18, 1.0)
sfx(rs, PRE - 2.2, 0.18, 2.2); sfx(hit, MD, 0.30)
sfx(ROOT / "edits/img5277-s2b-thoughts-clouds/.sfx/whoosh-in.wav", PRE - 0.15, 0.2)
# outro keeps its own audio (as-is) at its position
sh("-i", W / "outro.mp4", "-vn", "-af", f"adelay={int((PRE+BD)*1000)}|{int((PRE+BD)*1000)}", W / "outro_a.wav")
mix_in = [m1, m2, *vparts, *sf, W / "outro_a.wav"]
inp = sum([["-i", p] for p in mix_in], [])
sh(*inp, "-filter_complex", f"amix=inputs={len(mix_in)}:normalize=0:dropout_transition=0,loudnorm=I=-14:TP=-1:LRA=11,atrim=0:{TOT:.3f}[a]", "-map", "[a]", "-ar", "48000", W / "mix.wav")
sh("-i", W / "v_all.mp4", "-i", W / "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", OUT)
print(OUT, f"montage {MD:.1f}s + welcome {WD:.1f}s + body {BD:.1f}s + outro {OD:.1f}s = {TOT:.1f}s")
