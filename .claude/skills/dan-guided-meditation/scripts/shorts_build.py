"""Come to Awareness -> 5 vertical Shorts (1080x1920, 30 fps), built from the FINISHED long-form timeline (words_v5.json = final body time).
Same look as the long-form: huge Metropolis Extra Bold one-word 'negative' captions, yellow Bodoni cards for the blessing, B-roll heavy, Dan on camera where the long-form has him.
Long pauses are tightened (the long-form keeps them) so each Short flows.  Picture: B-roll re-cropped to 9:16 (subject_x), Dan cropped 9:16 straight from the 4K raw.
Total (content + the 4.0 s Shorts outro v_outro_a) stays under 90 s.  Usage: python shorts_build.py s1 [s2 ...]"""
import json, re, subprocess, sys, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import ImageFont

FF = str(Path.home() / ".local/bin/ffmpeg"); FPS = 30
RAW = "/Users/aktorking/Documents/DAN FREE MIND HUB/CLAUDE EDIT RAW FILES/Come to Awareness Guided Meditation/Come to awareness guided meditation.MOV"
SND = Path("/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SOUNDTRAX"); ESS = Path("/Users/aktorking/Documents/DAN FREE MIND HUB/DAN ESSENTIALS")
FD = "test/fd"
WORDS = json.load(open("words_v5.json")); CUT = json.load(open("cut.json")); SPANS = CUT["spans"]; SHOTS = json.load(open("shots.json"))
CUTS = [(661 / 30, 679 / 30), (1593 / 30, 1605 / 30), (20874 / 30, 20896 / 30)]          # long-form v5 cuts (old body time)
def g(t): return t - sum(min(ce - cs, max(0.0, t - cs)) for cs, ce in CUTS)             # old -> new
def old_of(t):                                                                             # new -> old
    acc = 0.0
    for cs, ce in CUTS:
        if t >= cs - acc - 1e-9: acc += ce - cs
        else: break
    return t + acc
def old2src(t):
    for s in SPANS:
        if s["t0"] - 1e-6 <= t <= s["t0"] + (s["b"] - s["a"]) + 1e-6: return s["a"] + t - s["t0"]
    raise ValueError(t)
SPAN_B = sorted(s["t0"] for s in SPANS)[1:]                                               # old body times where src jumps

FACE = {46, 47, 48}   # face close-ups: captions go below the face
SX = {1: 0.40, 46: 0.37}   # vertical subject centres (fractions of the 16:9 width) where the long-form centre cuts the faces
SPEC = {
 "s1": dict(name="1 - One less morning (intro)", a=3.8, b=92.1, gm=2.6, keep=1.8, music=("CELESTIAL BEINGS", 12.0)),
 "s2": dict(name="2 - The faster we go the sooner death comes", a=217.1, b=303.4, gm=4.5, keep=3.0, music=("Organlight Silence", 10.0)),
 "s3": dict(name="3 - Your only job", a=304.2, b=380.7, gm=4.5, keep=3.0, music=("Organlight Silence", 10.0)),
 "s4": dict(name="4 - Smile even if you dont feel happy", a=692.0, b=782.5, gm=4.5, keep=3.0, music=("Organlight Silence", 10.0)),
 "s5": dict(name="5 - May you be well, happy, at peace", a=796.2, b=866.1, gm=4.5, keep=3.0, over=[(844.5, 854.6, 16)], cta=True, music=("Organlight Silence", 10.0)),
}
CAP = dict(s1="", s2="", s3="", s4="", s5="")

def sh(*a):
    a = [str(x) for x in a]; r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: raise SystemExit("FAILED: " + " ".join(a)[:300] + "\n" + r.stderr[-1500:])

def plan(sp):
    ws = [x for x in WORDS if x["start"] >= sp["a"] - 0.01 and x["end"] <= sp["b"] + 0.3]
    R = []; s = ws[0]["start"] - 0.35
    for p, n in zip(ws, ws[1:]):
        if n["start"] - p["end"] > sp["gm"]: R.append((s, p["end"] + sp["keep"] / 2)); s = n["start"] - sp["keep"] / 2
    R.append((s, ws[-1]["end"] + 0.7))
    runs = []; of = 0
    for s, e in R:
        nf = round((e - s) * FPS); runs.append(dict(s=s, nf=nf, of=of)); of += nf
    return runs, of, ws

def shot_at(t):
    for i, s in enumerate(SHOTS):
        if s["t0"] - 1e-6 <= t < s["t1"] - 1e-6: return i
    return len(SHOTS) - 1

def segments(runs, over=()):
    """-> list of dict(kind, f0, f1, shot, src, dur) covering every output frame; adjacent frames of the same B-roll shot are merged."""
    segs = []
    for r in runs:
        s = r["s"]; e = s + r["nf"] / FPS
        bps = [g(cs) for cs, ce in CUTS if s + 1e-6 < g(cs) < e - 1e-6]; pts = [s] + sorted(bps) + [e]
        for a, b in zip(pts, pts[1:]):
            f0, f1 = round((a - s) * FPS), (r["nf"] if b == e else round((b - s) * FPS))
            if f1 <= f0: continue
            os_ = old_of(a + 1e-6); oe = os_ + (b - a); t = os_
            while t < oe - 1e-6:
                tn = a + (t - os_); ov = next((o for o in over if o[0] - 1e-6 <= tn < o[1] - 1e-6), None)
                if ov: i = ov[2]; sh_ = SHOTS[i]; te = min(oe, t + (ov[1] - tn))
                else:
                    i = shot_at(t); sh_ = SHOTS[i]; te = min(oe, sh_["t1"]); nxt_ov = [o[0] for o in over if o[0] > tn + 1e-6]
                    if nxt_ov: te = min(te, t + (min(nxt_ov) - tn))
                if sh_["type"] == "dan":
                    nb = [x for x in SPAN_B if t + 1e-6 < x < te - 1e-6]
                    if nb: te = nb[0]
                if te - t < 1e-6: break
                pf0 = r["of"] + f0 + round((t - os_) * FPS); pf1 = r["of"] + f0 + (f1 - f0 if te >= oe - 1e-6 else round((te - os_) * FPS))
                if pf1 > pf0:
                    d = dict(kind=sh_["type"], f0=pf0, f1=pf1, shot=i)
                    if sh_["type"] == "dan": d["src"] = old2src(t)
                    if segs and sh_["type"] == "broll" and segs[-1]["kind"] == "broll" and segs[-1]["shot"] == i and segs[-1]["f1"] == pf0: segs[-1]["f1"] = pf1
                    else: segs.append(d)
                t = te
    return segs

DAN_VF = ("crop=1012:1800:1470:360,scale=1080:1920:flags=lanczos,fps=30,zscale=t=linear:npl=600,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:param=0.3:desat=0,"
          "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,hue=h=8:s=0.88,eq=gamma=0.98")
ENC = ["-an", "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS)]
def render_seg(args):
    k, d, out = args; n = d["f1"] - d["f0"]
    if Path(out).exists() and Path(out).stat().st_size > 1000: return out
    if d["kind"] == "dan":
        sh(FF, "-v", "error", "-y", "-ss", f"{d['src']:.4f}", "-i", RAW, "-vf", DAN_VF, "-frames:v", n, *ENC, out)
    else:
        s = SHOTS[d["shot"]]; sp = s["speed"]; need = n / FPS * sp; off = 0.25 if s["dur"] >= need + 0.6 else 0.0; sx = SX.get(d["shot"], s.get("subject_x", 0.5))
        fr_ = s.get("src_fps", 30.0); conv = f"fps={FPS}" if (abs(fr_ - 30) < 0.1 or fr_ > 45) and abs(sp - 1) < 0.01 else f"framerate=fps={FPS}:interp_start=0:interp_end=255:scene=100"
        vf = (f"setpts=(PTS-STARTPTS)/{sp:.4f},{conv},scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,"
              f"crop=1080:1920:'clip({sx:.3f}*iw-540,0,iw-1080)':'(ih-1920)/2',setsar=1,tpad=stop_mode=clone:stop_duration=3,format=yuv420p")
        sh(FF, "-v", "error", "-y", "-ss", f"{off}", "-i", s["path"], "-vf", vf, "-frames:v", n, *ENC, out)
    return out

# ---------------- captions (vertical)
_mf = ImageFont.truetype(f"{FD}/Metropolis-ExtraBold.otf", 200); _bh = ImageFont.truetype(f"{FD}/BodoniH Bold Italic.ttf", 200)
TR = -7 / 150
WORD_SIZE = 120
def wpx(txt, size): return _mf.getlength(txt) / 200 * size + len(txt) * TR * size
def fit(txt, maxw, cap): return min(cap, int(maxw / (wpx(txt, 100) / 100)))
def ts(t): h, r = divmod(max(t, 0), 3600); m, s = divmod(r, 60); return f"{int(h)}:{int(m):02d}:{s:05.2f}"
HDR = lambda styles: ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
 "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding", *styles, "", "[Events]",
 "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
ANIM = r"\blur9\alpha&HFF&\fscx94\fscy94\t(0,100,\blur0\alpha&H00&\fscx100\fscy100)\fad(0,60)"
def captions(key, runs, ws, segs):
    def out_t(t):
        for r in runs:
            if r["s"] - 1e-6 <= t < r["s"] + r["nf"] / FPS + 1e-6: return (r["of"] + (t - r["s"]) * FPS) / FPS
        return None
    words = []
    for w in ws:
        a = out_t(w["start"]); b = out_t(w["end"]) if out_t(w["end"]) is not None else (a + 0.3 if a is not None else None)
        if a is not None: words.append(dict(text=w["text"], start=a, end=max(b, a + 0.1), raw=w["start"]))
    is_dan = lambda t: any(d["kind"] == "dan" and d["f0"] / FPS - 0.05 <= t <= d["f1"] / FPS + 0.05 for d in segs)
    norm = lambda s: re.sub(r"[^a-z']", "", s.lower())
    cards = []
    def find(seq):
        for i in range(len(words) - len(seq) + 1):
            if all(norm(words[i + k]["text"]) == seq[k] for k in range(len(seq))): return words[i]["start"]
    for seq, big, dur in ((["may", "you", "be", "well"], "well", 3.0), (["may", "you", "be", "happy"], "happy", 3.0), (["may", "you", "be", "at", "peace"], "at peace", 3.4)):
        a = find(seq)
        if a is not None: cards.append((a - 0.05, a - 0.05 + dur, "may you be", big))
    cards.sort()
    for k in range(len(cards) - 1): cards[k] = (cards[k][0], min(cards[k][1], cards[k + 1][0] - 0.04), cards[k][2], cards[k][3])
    in_card = lambda t: any(a - 0.05 <= t <= b for a, b, _, _ in cards)
    units = []; i = 0
    while i < len(words):
        w = words[i]
        if in_card(w["start"]) or in_card(w["start"] + 0.2): i += 1; continue
        txt = re.sub(r"[.,?!;:\"]", "", w["text"]).strip(); txt = "I" if txt == "i" else txt
        if not txt: i += 1; continue
        nx = words[i + 1] if i + 1 < len(words) else None
        t2 = re.sub(r"[.,?!;:\"]", "", nx["text"]).strip() if nx else ""; t2 = "I" if t2 == "i" else t2
        if nx and nx["start"] - w["start"] < 0.34 and not in_card(nx["start"]) and wpx(f"{txt} {t2}", WORD_SIZE) <= 960:   # a pair too wide for one line plays as two single words
            units.append(dict(words=[txt, t2], start=w["start"], first_end=nx["end"])); i += 2
        else: units.append(dict(words=[txt], start=w["start"], first_end=w["end"])); i += 1
    ev = []
    for k, u in enumerate(units):
        a = u["start"]; nxt = units[k + 1]["start"] if k + 1 < len(units) else a + 1.0
        b = nxt if nxt - a < 0.9 else a + max(0.5, min(0.9, u["first_end"] - a + 0.25))
        b = max(b, a + (0.36 if len(u["words"]) > 1 else 0.24)); b = min(b, nxt) if nxt > a + 0.1 else b
        yc = 1230 if is_dan(a) else 1500 if any(d["kind"] == "broll" and d["shot"] in FACE and d["f0"] / FPS - 0.05 <= a <= d["f1"] / FPS + 0.05 for d in segs) else 1020
        one = " ".join(u["words"]); size = WORD_SIZE          # Dan: one text size across the video, two words always side by side
        assert wpx(one, size) <= 960, one
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},W,,0,0,0,,{{\\an5\\pos(540,{yc})\\fs{size}\\fsp{TR * size:.1f}{ANIM}}}{one}")
    open(f"shorts/{key}_mask.ass", "w").write("\n".join(HDR(["Style: W,Metropolis Extra Bold,150,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,-7,0,1,0,0,5,0,0,0,1"]) + ev) + "\n")
    cev = []
    for a, b, lead, big in cards:
        dan = is_dan(a); size = 170
        while (_bh.getlength(big[0].upper() + big[1:]) / 200 * size - 0.09 * size * len(big)) > 940 and size > 80: size -= 4
        y1 = 1130 if dan else 930; y2 = y1 + 140
        cev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Y,,0,0,0,,{{\\an5\\pos(540,{y1})\\fs100\\blur8\\alpha&HFF&\\fscx94\\fscy94\\t(0,130,\\blur0\\alpha&H00&\\fscx100\\fscy100)\\fad(0,120)}}May you be")
        cev.append(f"Dialogue: 1,{ts(a + 0.10)},{ts(b)},K,,0,0,0,,{{\\an5\\pos(540,{y2})\\fs{size}\\blur8\\alpha&HFF&\\fscx92\\fscy92\\t(0,130,\\blur0\\alpha&H00&\\fscx100\\fscy100)\\fad(0,120)}}{big[0].upper() + big[1:]}")
    open(f"shorts/{key}_cards.ass", "w").write("\n".join(HDR(["Style: K,BodoniH,150,&H0000FCFC&,&H0000FCFC&,&H00000000,&H00001C1C,0,1,0,0,100,100,-8,0,1,0,6,5,0,0,0,1", "Style: Y,YU-Helvetica,100,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,-8,0,1,0,3,5,0,0,0,1"]) + cev) + "\n")
    return len(units), len(cards)

# ---------------- audio
def voice(key, runs):
    w = wave.open("voice.wav"); sr, ch = w.getframerate(), w.getnchannels(); raw = w.readframes(w.getnframes()); w.close()
    y = np.frombuffer(raw, dtype=np.int16).reshape(-1, ch).astype(np.float32); parts = []
    for r in runs:
        a = round(r["s"] * sr); seg = y[a:a + r["nf"] * (sr // FPS)].copy()
        if len(seg) < r["nf"] * (sr // FPS): seg = np.vstack([seg, np.zeros((r["nf"] * (sr // FPS) - len(seg), ch), np.float32)])
        k = int(0.006 * sr); seg[:k] *= np.linspace(0, 1, k)[:, None]; seg[-k:] *= np.linspace(1, 0, k)[:, None]; parts.append(seg)
    z = np.concatenate(parts).clip(-32768, 32767).astype(np.int16); p = f"shorts/{key}_voice_raw.wav"
    o = wave.open(p, "wb"); o.setnchannels(ch); o.setsampwidth(2); o.setframerate(sr); o.writeframes(z.tobytes()); o.close(); return p

def build(key):
    sp = SPEC[key]; runs, NF, ws = plan(sp); T = NF / FPS; print(key, sp["name"], "content", round(T, 1), "s,", len(runs), "runs", flush=True)
    segs = segments(runs, sp.get("over", ())); assert segs[0]["f0"] == 0 and segs[-1]["f1"] == NF and all(a["f1"] == b["f0"] for a, b in zip(segs, segs[1:])), "visual coverage gap"
    print(key, "segments", len(segs), "dan", sum(d["f1"] - d["f0"] for d in segs if d["kind"] == "dan") / FPS, "s", flush=True)
    Path("shorts").mkdir(exist_ok=True); Path(f"shorts/{key}_pieces").mkdir(exist_ok=True)
    jobs = [(k, d, f"shorts/{key}_pieces/s{k:03d}.mp4") for k, d in enumerate(segs)]
    with ThreadPoolExecutor(3) as ex: outs = list(ex.map(render_seg, jobs))
    Path(f"shorts/{key}_pieces/list.txt").write_text("".join(f"file 's{k:03d}.mp4'\n" for k in range(len(outs))))
    sh(FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"shorts/{key}_pieces/list.txt", "-c", "copy", f"shorts/{key}_plain.mp4")
    nu, nc = captions(key, runs, ws, segs); print(key, "caption units", nu, "cards", nc, flush=True)
    cta_t0 = None
    if sp.get("cta"):
        P = ["put", "it", "in", "your", "comments"]; nm = lambda x: re.sub(r"[^a-z']", "", x.lower())
        tp = next(ws[i]["start"] for i in range(len(ws) - 4) if [nm(ws[i + k]["text"]) for k in range(5)] == P)
        r0 = next(r for r in runs if r["s"] - 1e-6 <= tp < r["s"] + r["nf"] / FPS)
        cta_t0 = (r0["of"] + (tp - r0["s"]) * FPS) / FPS - 0.56; print(key, "CTA starts at", round(cta_t0, 2), flush=True)
    pre = "[0:v]format=rgb24,split[a][b];" if cta_t0 is None else "[0:v]format=rgb24[v0];[v0][2:v]overlay=0:0:format=auto:eof_action=pass,format=rgb24,split[a][b];"
    fc = (pre + f"[b]negate[n];[1:v]ass=shorts/{key}_mask.ass:fontsdir={FD},format=gray[m];[n][m]alphamerge[t];"
          f"[a][t]overlay=0:0:format=auto,format=yuv420p,ass=shorts/{key}_cards.ass:fontsdir={FD}[v]")
    extra = [] if cta_t0 is None else ["-itsoffset", f"{cta_t0:.3f}", "-i", "cta_vertical.mov"]
    sh(FF, "-v", "error", "-y", "-i", f"shorts/{key}_plain.mp4", "-f", "lavfi", "-i", f"color=c=black:s=1080x1920:r=30:d={T:.3f}", *extra, "-filter_complex_threads", 1, "-filter_complex", fc, "-map", "[v]",
       "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30", f"shorts/{key}_cap.mp4")
    # outro: the house-style 4.0 s v_outro_a (Dan 2026-12-02; SHORTS OUTRO FOOTAGE.mov is retired). It is silent, so its three soft hits are mixed below.
    OUTRO = "/Users/aktorking/Downloads/danmejia-engine/edits/book-doc/gfx/out/v_outro_a.mp4"
    sh(FF, "-v", "error", "-y", "-i", OUTRO, "-vf", "fps=30,scale=1080:1920,format=yuv420p", "-an", "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "shorts/outro_v.mp4")
    OD = float(subprocess.run([str(Path.home() / ".local/bin/ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "shorts/outro_v.mp4"], capture_output=True, text=True).stdout)
    TOT = T + OD; assert TOT < 90, TOT
    vr = voice(key, runs)
    sh(FF, "-v", "error", "-y", "-i", vr, "-af", "acompressor=threshold=-27dB:ratio=2.5:attack=10:release=250:makeup=3,volume=10dB,alimiter=limit=0.89:attack=5:release=80:level=disabled,loudnorm=I=-15.5:TP=-1.5:LRA=14", "-ar", 48000, "-ac", 2, f"shorts/{key}_voice.wav")
    mn, ms = sp["music"]
    sh(FF, "-v", "error", "-y", "-ss", ms, "-i", SND / f"{mn}.mp3", "-t", TOT + 1, "-af", f"loudnorm=I=-27:TP=-3:LRA=7,afade=t=in:st=0:d=0.8,afade=t=out:st={TOT-3.2:.2f}:d=3.2", "-ar", 48000, "-ac", 2, f"shorts/{key}_music.wav")
    SFXP = json.load(open("/Users/aktorking/Downloads/danmejia-engine/tools/cinematic/sfx_paths.json")); sfx_ = lambda n: next(v for k, v in SFXP.items() if k.startswith(n))
    mix_in = [f"shorts/{key}_voice.wav", f"shorts/{key}_music.wav"]
    for j, (dt, nm, vol) in enumerate(((.05, "whoosh 4 Low", .30), (1.75, "HUD Screen - 01", .28), (2.55, "Flare two", .22))):   # v_outro.py OUTRO_SFX["a"], soft
        at = int((T + dt) * 1000); p_ = f"shorts/{key}_outro_h{j}.wav"
        sh(FF, "-v", "error", "-y", "-t", 2.5, "-i", sfx_(nm), "-af", f"volume={vol},afade=t=out:st=1.9:d=0.6,adelay={at}|{at}", "-ar", 48000, "-ac", 2, p_); mix_in.append(p_)
    if cta_t0 is not None:                                   # same UI sounds as the long-form CTA
        UI = "/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SFX/1000+UR.FASTEDITOR SFX/450 cinematic sound effects/"
        PKW = sorted((Path("/Users/aktorking/Downloads/danmejia-engine/library/sfx_dan/picks") / "whoosh").glob("whoosh_3*"))[0]
        for j, (src, off, vol, d) in enumerate([(PKW, 0.40, 0.12, 1.4), (PKW, 2.12, 0.12, 1.4), (PKW, 3.60, 0.10, 1.4), (UI + "Buttons/Button_03.wav", 1.50, 0.28, 0.8), (UI + "Clicks/Click_02.wav", 3.17, 0.30, 0.6),
                                                 (UI + "Digital HUD Interface Sounds/Notification.wav", 3.30, 0.20, 1.4), (UI + "Buttons/Button_03.wav", 4.05, 0.28, 0.8), (UI + "Buttons/Button_03.wav", 4.40, 0.28, 0.8)]):
            at = int((cta_t0 + off) * 1000); p = f"shorts/{key}_sfx{j}.wav"
            sh(FF, "-v", "error", "-y", "-t", d, "-i", src, "-af", f"volume={vol},adelay={at}|{at}", "-ar", 48000, "-ac", 2, p); mix_in.append(p)
    sh(FF, "-v", "error", "-y", *sum([["-i", p] for p in mix_in], []), "-filter_complex",
       f"amix=inputs={len(mix_in)}:normalize=0:dropout_transition=0,alimiter=limit=0.89:attack=5:release=60:level=disabled,atrim=0:{TOT:.3f}[a]", "-map", "[a]", "-ar", 48000, f"shorts/{key}_mix.wav")
    Path(f"shorts/{key}_final_list.txt").write_text(f"file '{key}_cap.mp4'\nfile 'outro_v.mp4'\n")
    sh(FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"shorts/{key}_final_list.txt", "-c", "copy", f"shorts/{key}_v.mp4")
    out = f"shorts/{key}_final.mp4"
    sh(FF, "-v", "error", "-y", "-i", f"shorts/{key}_v.mp4", "-i", f"shorts/{key}_mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", out)
    print(key, "DONE", out, round(TOT, 1), "s", flush=True)

if __name__ == "__main__":
    for k in sys.argv[1:]: build(k)
