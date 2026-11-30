"""Assemble a long-form (16:9): hook montage + welcome clip + body + THANKS FOR WATCHING 2.
Usage: python3 tools/assemble_long.py <edit_dir> <out.mp4>
Montage (Dan, 2026-10-29/11-01): 3 fast snippets of the strongest non-payoff lines, own fast track, white flashes between,
tight YU-Helvetica text (tracking -4 px at 96 px = about -0.04 em) revealed word by word with a pop, yellow keywords, a
BodoniH italic emphasis word. Then the welcome clip, then the body with its own track, then the end screen as-is; the body
music runs through the end screen and fades out over 2 s.
"""
import subprocess, sys, json
from pathlib import Path
import sys as _sys, os as _os; _sys.path.append(_os.path.dirname(_os.path.abspath(__file__))); from venc import x264  # DAN_VENC encoder switch (tools/venc.py); unset = libx264, args unchanged
ROOT = Path(__file__).resolve().parents[1]
FF = str(Path.home() / ".local/bin/ffmpeg"); FP = str(Path.home() / ".local/bin/ffprobe")
E = Path(sys.argv[1]); OUT = sys.argv[2]
ESS = Path("/Users/aktorking/Documents/DAN FREE MIND HUB/DAN ESSENTIALS")
MUS = Path("/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SOUNDTRAX")
PK = ROOT / "library/sfx_dan/picks"
W = ROOT / "work_long"; W.mkdir(exist_ok=True)
def sh(*a): subprocess.run([FF, "-v", "error", "-y", *map(str, a)], check=True)
def dur(p): return float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip().strip(","))
def first(d, pat): return sorted((PK / d).glob(pat))[0]

voice = W / "voice.wav"
M = ROOT / "library/models/rnnoise-bd.rnnn"
sh("-i", E / "cut.mp4", "-vn", "-af", f"highpass=f=70,arnndn=m={M}:mix=0.9,afftdn=nr=6:nf=-45,deesser=i=0.35:f=0.5,equalizer=f=180:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-21dB:ratio=2.6:attack=12:release=140:makeup=3,loudnorm=I=-16:TP=-1.5:LRA=7", "-ar", "48000", "-ac", "2", voice)

cw = json.load(open(E / "captions.json")); WORDS = [w for ch in cw for w in (ch.get("words") or [ch])]
def line(a, b, y, keys, emph=()):
    """words of the cut between a..b as a reveal line; keys = yellow words, emph = BodoniH words (lowercase, no punctuation)"""
    out = []
    for w in WORDS:
        if a <= w["start"] < b:
            t = w["text"].strip(); k = t.lower().strip(".,?!")
            out.append((t.lower() if t != "I" else t, w["start"], 2 if k in emph else 1 if k in keys else 0))
    return dict(words=out, y=y)
SN = [
 dict(a=25.40, b=28.60, lines=[(line(25.4, 26.3, 0.70, (), ("bad",)), 25.4, 26.4), (line(26.4, 27.2, 0.70, (), ("stinky",)), 26.4, 27.3), (line(27.3, 28.5, 0.70, ("mind",), ("stinky",)), 27.3, 28.6)]),
 dict(a=18.95, b=21.85, lines=[(line(19.0, 20.3, 0.66, ("meditated",)), 19.0, 21.85), (line(20.3, 21.8, 0.77, (), ("shower",)), 20.3, 21.85)]),
 dict(a=84.95, b=88.95, lines=[(line(85.0, 87.3, 0.66, ("thoughts",), ("important",)), 85.0, 88.95), (line(87.3, 88.9, 0.77, ("thoughts",), ("urgent",)), 87.3, 88.95)]),
]
FL = 0.10; segs = []; t0 = 0.0
for i, s in enumerate(SN):
    d = s["b"] - s["a"]; f = W / f"m{i}.mp4"
    sh("-ss", s["a"], "-t", d, "-i", E / "base-plain.mp4", "-vf",
       f"fps=30,zoompan=z='1.0+0.07*on/{int(d*30)}':d=1:x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':s=1920x1080:fps=30,"
       f"fade=t=in:st=0:d={FL}:color=white,fade=t=out:st={d-FL:.2f}:d={FL}:color=white", "-an", *x264("-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p"), f)
    segs.append((f, d, t0)); t0 += d
MD = t0
sh(*sum([["-i", f] for f, _, _ in segs], []), "-filter_complex", "".join(f"[{k}:v]" for k in range(3)) + "concat=n=3:v=1:a=0[v]", "-map", "[v]", *x264("-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p"), W / "montage_raw.mp4")

def ts(t): h, r = divmod(max(t, 0), 3600); m, s = divmod(r, 60); return f"{int(h)}:{int(m):02d}:{s:05.2f}"
YEL = "&H0000F5F5&"; WHT = "&H00FFFFFF&"
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 2", "", "[V4+ Styles]",
 "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
 f"Style: M,YU-Helvetica,100,{WHT},{WHT},&H00000000,&H90000000,1,0,0,0,100,100,-4,0,1,0,4,5,0,0,0,1", "",
 "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for s, (_, _, ofs) in zip(SN, segs):
    for (ln, la, lb) in s["lines"]:
        rel = lambda t: ofs + (t - s["a"])
        st, en = rel(la), min(rel(lb), ofs + (s["b"] - s["a"]) - 0.02)
        txt = ""
        for (w, ws_, k) in ln["words"]:
            d = max(int((rel(ws_) - st - 0.03) * 1000), 0)
            base = f"\\alpha&HFF&\\fscx55\\fscy55\\blur6\\t({d},{d+110},\\alpha&H00&\\fscx112\\fscy112\\blur0.6)\\t({d+110},{d+210},\\fscx100\\fscy100)"
            if k == 2: tag = f"{{\\fnBodoniH\\i1\\fs124\\fsp-7\\c{YEL}{base}}}"
            else: tag = f"{{\\fnYU-Helvetica\\i0\\fs100\\fsp-4\\c{YEL if k == 1 else WHT}{base}}}"
            txt += tag + w + " "
        y = int(1080 * ln["y"])
        ass.append(f"Dialogue: 1,{ts(st)},{ts(en)},M,,0,0,0,,{{\\an5\\fad(0,90)\\move(960,{y+14},960,{y},0,200)}}{txt.rstrip()}")
(W / "montage.ass").write_text("\n".join(ass) + "\n")
fonts = ROOT / "library/fonts/dan-exact"
sh("-i", W / "montage_raw.mp4", "-vf", f"ass={W/'montage.ass'}:fontsdir={fonts}", *x264("-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p"), W / "montage.mp4")

WEL = ESS / "DAN FREE MIND OUTSIDE WALK INTRO.mp4"; WD = dur(WEL)
sh("-i", WEL, "-vf", "fps=30,scale=1920:1080,fade=t=in:st=0:d=0.12:color=white", "-an", *x264("-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p"), W / "welcome.mp4")
BODY = E / "final-v4.mp4"; BD = dur(BODY)
END = ESS / "THANKS FOR WATCHING 2.mp4"; ED = dur(END)
sh("-i", END, "-vf", "fps=30,scale=1920:1080", *x264("-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p"), "-c:a", "aac", "-ar", "48000", "-ac", "2", W / "end.mp4")
sh("-i", BODY, "-an", "-vf", "fps=30", *x264("-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p"), W / "body_v.mp4")
sh(*sum([["-i", p] for p in [W / "montage.mp4", W / "welcome.mp4", W / "body_v.mp4", W / "end.mp4"]], []),
   "-filter_complex", "[0:v][1:v][2:v][3:v]concat=n=4:v=1:a=0[v]", "-map", "[v]", *x264("-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p"), W / "v_all.mp4")

PRE = MD + WD; TOT = PRE + BD + ED
m1 = W / "m1.wav"
sh("-ss", 30, "-t", PRE, "-i", MUS / "Lemon Voltage.mp3", "-af", f"loudnorm=I=-21:TP=-2:LRA=7,afade=t=out:st={PRE-0.35:.2f}:d=0.35", "-ar", "48000", "-ac", "2", m1)
bl = BD + ED; m2 = W / "m2.wav"
sh("-stream_loop", "-1", "-i", E / ".sfx/music.wav", "-t", bl, "-af", f"loudnorm=I=-24.5:TP=-2:LRA=7,afade=t=in:st=0:d=0.6,volume='if(lt(t,{BD:.2f}),1,max(0.35,1-0.65*(t-{BD:.2f})/1.5))':eval=frame,afade=t=out:st={bl-2:.2f}:d=2,adelay={int(PRE*1000)}|{int(PRE*1000)}", "-ar", "48000", "-ac", "2", m2)
vparts = []; t = 0.0
for i, s in enumerate(SN):
    d = s["b"] - s["a"]; p = W / f"v{i}.wav"
    sh("-ss", s["a"], "-t", d, "-i", voice, "-af", f"afade=t=in:st=0:d=0.03,afade=t=out:st={d-0.08:.2f}:d=0.08,adelay={int(t*1000)}|{int(t*1000)}", p); vparts.append(p); t += d
pb = W / "vbody.wav"; sh("-i", voice, "-t", BD, "-af", f"adelay={int(PRE*1000)}|{int(PRE*1000)}", pb); vparts.append(pb)
sf = []
def sfx(path, at, vol, ln=None):
    p = W / f"sfx_{len(sf)}.wav"; sh(*(["-t", ln] if ln else []), "-i", path, "-af", f"volume={vol},adelay={int(at*1000)}|{int(at*1000)}", "-ar", "48000", "-ac", "2", p); sf.append(p)
wh = first("whoosh", "whoosh_3*"); gl = first("glitch", "glitch_4*"); hit = first("impact_hit", "impact_hit_3*"); rs = first("riser", "riser_3*")
sfx(wh, segs[1][2] - 0.12, 0.22); sfx(wh, segs[2][2] - 0.12, 0.22); sfx(gl, 0.0, 0.18, 1.0)
sfx(rs, PRE - 2.2, 0.18, 2.2); sfx(hit, MD, 0.30); sfx(E / ".sfx/whoosh-in.wav", PRE - 0.15, 0.2)
sh("-i", W / "end.mp4", "-vn", "-af", f"volume=0.7,adelay={int((PRE+BD)*1000)}|{int((PRE+BD)*1000)}", W / "end_a.wav")
mix_in = [m1, m2, *vparts, *sf, W / "end_a.wav"]
sh(*sum([["-i", p] for p in mix_in], []), "-filter_complex", f"amix=inputs={len(mix_in)}:normalize=0:dropout_transition=0,loudnorm=I=-14:TP=-1:LRA=11,atrim=0:{TOT:.3f}[a]", "-map", "[a]", "-ar", "48000", W / "mix.wav")
sh("-i", W / "v_all.mp4", "-i", W / "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", OUT)
print(OUT, f"montage {MD:.1f}s + welcome {WD:.1f}s + body {BD:.1f}s + end {ED:.1f}s = {TOT:.1f}s")
