"""build.py n1 [stage ...] : monk Q&A Short from the two-camera interview (CLV2-2110 clean audio + ireA2223 picture).
Stages: pic (camera / B-roll / graphic pieces -> base.mp4), caps (monk subtitles + hook + top words .ass), mix (voice + music + SFX + outro hits),
asm (final 1080x1920 30 fps, level 4.2 / 14M, outro appended). Default: all.
Framing (spec 3, night monk Shorts): one fixed scale per camera per Short, face centred on x 540 and re-centred per shot;
CLV = wide (face ~0.27 of the width, eyes ~0.44 down), ire = close (face ~0.33, ~0.37 down). No zooms, no punch-ins."""
import importlib.util, json, os, subprocess, sys, numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT); sys.path.insert(0, ROOT)
import mq
sys.path.insert(0, "/Users/aktorking/Downloads/danmejia-engine/tools/cinematic"); from sfx_tame import tame
FF = "ffmpeg"; FPS = 30; SR = 48000
BOOK = "/Users/aktorking/Downloads/danmejia-engine/edits/book-doc"
OUTRO = BOOK + "/gfx/out/v_outro_{}.mp4"; OF = 120
MUSIC_DIR = "/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SOUNDTRAX/"
SFXP = {os.path.basename(p): p for p in json.load(open("/Users/aktorking/Downloads/danmejia-engine/tools/cinematic/sfx_paths.json")).values()}
TAGS = ["-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
CAM = dict(clv=dict(src=mq.CLV, sc=1920 / 1080, fy=None), ire=dict(src=mq.IRE, sc=2.1, fy=.37))
GRADE = "eq=contrast=1.04:saturation=1.06,unsharp=5:5:0.45:5:5:0"


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise SystemExit(" ".join(map(str, cmd[:6])) + " ...\n" + r.stderr[-1500:])
    return r


def load(N):
    spec = importlib.util.spec_from_file_location("plan", f"{N}/plan.py"); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
    return P


def shots(P, end):
    out = []
    for i, (t0, kind, a) in enumerate(P.SHOTS):
        t1 = P.SHOTS[i + 1][0] if i + 1 < len(P.SHOTS) else end
        f0, f1 = round(t0 * FPS), round(t1 * FPS)
        if f1 - f0 < 12: raise SystemExit(f"shot under 12 frames at {t0}")
        # Dan 2026-11-23: every picture gets the screen time it deserves - no flash B-roll, no blink graphics
        if kind == "broll" and f1 - f0 < 75: raise SystemExit(f"B-roll at {t0} is only {(f1 - f0) / FPS:.2f}s (min 2.5 s)")
        if kind in ("gfx", "gfxo") and not a.get("plain") and f1 - f0 < 120: raise SystemExit(f"graphic at {t0} is only {(f1 - f0) / FPS:.2f}s (min 4 s)")
        out.append((f0, f1, kind, a))
    return out


def face_x(N, cam, s0, s1):
    F = json.load(open(f"{N}/faces.json"))[cam]
    xs = [r[1] for r in F if r[1] is not None and s0 - .2 <= r[0] <= s1 + .2]
    ys = [r[2] for r in F if r[2] is not None and s0 - .2 <= r[0] <= s1 + .2]
    if not xs: xs = [r[1] for r in F if r[1] is not None]; ys = [r[2] for r in F if r[2] is not None]
    return float(np.median(xs)), float(np.median(ys))


def cam_piece(N, S, cam, f0, f1, o):
    """frames [f0, f1) of the cut, from camera cam, split on the spans; one fixed crop for the whole shot (face centred)"""
    t0, t1 = f0 / FPS, f1 / FPS
    subs = []; base = 0.0
    for a, b in S:
        d = b - a; x0, x1 = max(t0, base), min(t1, base + d)
        if x1 - x0 > 1e-6: subs.append((a + x0 - base, round(x0 * FPS), round(x1 * FPS)))
        base += d
    src0 = subs[0][0]; src1 = subs[-1][0] + (subs[-1][2] - subs[-1][1]) / FPS
    fx, fy = face_x(N, cam, src0, src1); c = CAM[cam]; sc = c["sc"]
    W, H = int(round(1920 * sc / 2) * 2), int(round(1080 * sc / 2) * 2)
    x = int(min(max(fx * sc - 540, 0), W - 1080)); y = 0 if c["fy"] is None else int(min(max(fy * sc - c["fy"] * 1920, 0), H - 1920))
    parts = []
    for k, (ss, g0, g1) in enumerate(subs):
        nf = g1 - g0; p = f"{o}.{k}.mp4"; sst = ss + (mq.OFF(ss) if cam == "ire" else 0.0)
        run([FF, "-v", "error", "-y", "-ss", f"{sst:.4f}", "-i", c["src"], "-an", "-vf",
             f"fps=30,scale={W}:{H}:flags=lanczos,crop=1080:1920:{x}:{y},{GRADE},setsar=1,tpad=stop_mode=clone:stop_duration=1,trim=end_frame={nf},format=yuv420p",
             "-frames:v", str(nf), "-r", "30", "-c:v", "libx264", "-preset", "fast", "-crf", "14"] + TAGS + [p])
        parts.append(p)
    return parts, (fx, fy, x, y)


def card_piece(a, nf, o, fr):
    """whole 16:9 clip in a rounded card (1037 wide, radius 48) over its own blurred, darkened frame; slow 4 % push inside the card"""
    from PIL import Image, ImageDraw
    mk = "work_card_mask.png"
    if not os.path.exists(mk):
        im = Image.new("L", (1036, 582), 0); ImageDraw.Draw(im).rounded_rectangle((0, 0, 1035, 581), radius=48, fill=255); im.save(mk)
    d = nf / FPS; z = f"(1.0+0.04*(0.5-0.5*cos(PI*min(t/{max(d, .5):.3f}\\,1))))"
    run([FF, "-v", "error", "-y", "-ss", f"{a.get('ss', 0):.3f}", "-i", a["f"], "-loop", "1", "-i", mk, "-an", "-filter_complex",
         f"[0:v]{fr},scale=1920:1080:flags=lanczos,setsar=1,{GRADE},split[a][b];[a]scale=-2:1920,crop=1080:1920,boxblur=40:3,eq=brightness=-0.25:saturation=0.8[bg];"
         f"[b]scale=w='trunc(1036*{z}/2)*2':h=-2:eval=frame:flags=bicubic,crop=1036:582,format=yuva420p[fg0];[1:v]format=gray,scale=1036:582[m];[fg0][m]alphamerge[fg];"
         f"[bg][fg]overlay=22:620:shortest=1,tpad=stop_mode=clone:stop_duration=2,trim=end_frame={nf},setsar=1,format=yuv420p[v]", "-map", "[v]",
         "-frames:v", str(nf), "-r", "30", "-c:v", "libx264", "-preset", "fast", "-crf", "15"] + TAGS + [o])
    return [o]


def broll_center(f, ss, d):
    """horizontal centre of the main face over the shot (YuNet on 6 frames) as a fraction of the width; None if no face"""
    import cv2
    det = cv2.FaceDetectorYN.create("/Users/aktorking/.ai-video-editor/models/yunet.onnx", "", (640, 360), 0.65)
    xs = []
    for k in range(6):
        t = ss + d * (k + .5) / 6
        r = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", f, "-frames:v", "1", "-vf", "scale=640:-2", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        if not r: continue
        h = len(r) // (640 * 3); img = np.frombuffer(r[:640 * 3 * h], np.uint8).reshape(h, 640, 3)
        det.setInputSize((640, h)); _, fc = det.detect(img)
        if fc is not None and len(fc):
            b = max(fc, key=lambda q: q[2] * q[3])
            if b[2] * b[3] > 640 * h * .002: xs.append((b[0] + b[2] / 2) / 640)
    return float(np.median(xs)) if len(xs) >= 2 else None


def broll_piece(a, nf, o):
    """full-frame 9:16 crop of a B-roll clip, subject at sx, slow 5 % push; 24/25/50 fps -> 30 by frame-rate conversion"""
    f = a["f"]; d = nf / FPS
    a = dict(a)
    dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).stdout.strip())
    if a.get("ss", 0) + d > dur - .12:       # never run off the end of a clip (that froze the last frames)
        a["ss"] = max(0.0, dur - d - .15); print(f"  {os.path.basename(f)}: start moved to {a['ss']:.2f}s so it never freezes")
    if not a.get("card") and not a.get("sx_fixed"):
        c = broll_center(f, a.get("ss", 0), d)
        if c is not None: a["sx"] = c
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", f]).stdout.strip().split(",")[0].split("/")
    fps = float(r[0]) / float(r[1] if len(r) > 1 else 1); fr = "fps=30" if fps > 45 or abs(fps - 30) < .5 else "framerate=fps=30"
    if a.get("card"): return card_piece(a, nf, o, fr)
    z = f"(1.0+0.05*(0.5-0.5*cos(PI*min(t/{max(d, .5):.3f}\\,1))))"; sx = a.get("sx", .5)
    run([FF, "-v", "error", "-y", "-ss", f"{a.get('ss', 0):.3f}", "-i", f, "-an", "-vf",
         f"{fr},scale=-2:1920:flags=lanczos,setsar=1,scale=w=-2:h='trunc(1920*{z}/2)*2':eval=frame:flags=bicubic,"
         f"crop=1080:1920:x='max(0\\,min(iw-1080\\,iw*{sx:.3f}-540))':y='(ih-1920)/2',{GRADE},setsar=1,"
         f"tpad=stop_mode=clone:stop_duration=2,trim=end_frame={nf},format=yuv420p",
         "-frames:v", str(nf), "-r", "30", "-c:v", "libx264", "-preset", "fast", "-crf", "15"] + TAGS + [o])
    return [o]


def gfx_piece(a, nf, o):
    run([FF, "-v", "error", "-y", "-i", a["f"], "-an", "-vf", f"fps=30,scale=1080:1920,setsar=1,tpad=stop_mode=clone:stop_duration=2,trim=end_frame={nf},format=yuv420p",
         "-frames:v", str(nf), "-r", "30", "-c:v", "libx264", "-preset", "fast", "-crf", "15"] + TAGS + [o])
    return [o]


def gfxo_piece(N, S, a, f0, f1, o):
    """an alpha explainer (gfx/scenes.py .mov) over the live shot of Dan, pushed back: darkened, cooled and blurred (he keeps talking behind it)"""
    parts, _ = cam_piece(N, S, a.get("cam", "clv"), f0, f1, o + "_cam")
    lst = o + "_cam.txt"; open(lst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", o + "_cam.mp4"])
    nf = f1 - f0
    run([FF, "-v", "error", "-y", "-i", o + "_cam.mp4", "-i", a["f"], "-filter_complex",
         (f"[0:v]setsar=1[bg];" if a.get("plain") else f"[0:v]gblur=sigma=26,eq=brightness=-0.20:saturation=0.55,colorbalance=bs=.06:bm=.04,setsar=1[bg];")+
         f"[1:v]fps=30,format=rgba,tpad=stop_mode=clone:stop_duration=2[fg];[bg][fg]overlay=0:0:format=auto,trim=end_frame={nf},format=yuv420p[v]",
         "-map", "[v]", "-frames:v", str(nf), "-r", "30", "-c:v", "libx264", "-preset", "fast", "-crf", "15"] + TAGS + [o + ".mp4"])
    for p in parts + [o + "_cam.mp4", lst]: os.remove(p)
    return [o + ".mp4"]


def pic(N, P):
    S = mq.spans(N); end = sum(b - a for a, b in S); NF = round(end * FPS); w = f"{N}/work"; os.makedirs(w, exist_ok=True)
    files = []; log = []
    for k, (f0, f1, kind, a) in enumerate(shots(P, end)):
        o = f"{w}/s{k:02d}"
        if kind in CAM: fs, info = cam_piece(N, S, kind, f0, f1, o); log.append((k, kind, f0 / FPS, f1 / FPS, [round(v) for v in info]))
        elif kind == "gfxo": fs = gfxo_piece(N, S, a, f0, f1, o); log.append((k, kind, f0 / FPS, f1 / FPS, os.path.basename(a["f"])))
        elif kind == "broll": fs = broll_piece(a, f1 - f0, o + ".mp4"); log.append((k, kind, f0 / FPS, f1 / FPS, os.path.basename(a["f"])))
        else: fs = gfx_piece(a, f1 - f0, o + ".mp4"); log.append((k, kind, f0 / FPS, f1 / FPS, os.path.basename(a["f"])))
        files += fs
    open(f"{w}/list.txt", "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in files))
    run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{w}/list.txt", "-c", "copy", f"{w}/base.mp4"])
    got = int(run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", f"{w}/base.mp4"]).stdout)
    for r in log: print("  shot", r)
    print(f"pic: base {got}/{NF} frames", "OK" if got == NF else "MISMATCH"); assert got == NF


# ------------------------------------------------------------------ captions (monk style) + hook + top words
def tass(t): t = max(t, 0); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
SAFE = 690


def wrap(txt, font, size):
    from PIL import ImageFont
    F = ImageFont.truetype(font, size); ws = txt.split(); lines = [""]
    for x in ws:
        c = (lines[-1] + " " + x).strip()
        if F.getlength(c) <= SAFE: lines[-1] = c
        else: lines.append(x)
    if len(lines) == 2 and F.getlength(lines[0]) > 1.6 * F.getlength(lines[1]):     # balance two lines
        allw = ws; best = None
        for i in range(1, len(allw)):
            a, b = " ".join(allw[:i]), " ".join(allw[i:])
            if F.getlength(a) <= SAFE and F.getlength(b) <= SAFE:
                sc = abs(F.getlength(a) - F.getlength(b))
                if best is None or sc < best[0]: best = (sc, a, b)
        if best: lines = [best[1], best[2]]
    return lines


def fresh(N):
    """2026-11-23: voice.npy / words_out.json are made by work/voices.py from spans.json; a re-cut without them desyncs voice and picture"""
    for f in ("voice.npy", "words_out.json"):
        if os.path.getmtime(f"{N}/{f}") < os.path.getmtime(f"{N}/spans.json"): raise SystemExit(f"{N}/{f} is older than spans.json: run work/voices.py {N}")


def caps(N, P):
    fresh(N)
    W = json.load(open(f"{N}/words_out.json")); end = sum(b - a for a, b in mq.spans(N))
    i = 0; units = []
    for ph in P.PHRASES:
        hidden = ph.startswith("#"); toks = ph.lstrip("#").split(); shown = []; ws = []
        for t in toks:
            if t.startswith("[") and t.endswith("]"): shown.append(t[1:-1].replace("_", " ")); continue   # display-only word (a fix, not consumed)
            skip = t.startswith("{") and t.endswith("}"); t_ = t.strip("{}")
            if i >= len(W) or mq.n_(W[i]["w"]) != mq.n_(t_): raise SystemExit(f"phrase {ph!r}: '{t_}' vs word {i} {W[i]['w'] if i < len(W) else 'END'}")
            if not skip: shown.append(t_); ws.append(W[i])
            i += 1
        units.append(dict(text=" ".join(shown), s=ws[0]["s"], e=ws[-1]["e"], hidden=hidden))
    if i != len(W): raise SystemExit(f"phrases cover {i} of {len(W)} words; next: {[w['w'] for w in W[i:i + 6]]}")
    for u in units:                      # hand-checked starts where Whisper glued a word onto a sound (e.g. his wind sound before 'the birds')
        if u["text"] in getattr(P, "CAP_AT", {}): u["s"] = P.CAP_AT[u["text"]]
    hide = list(P.HIDE)
    font = "fonts/PublicSans-Italic.otf"; ev = []
    for k, u in enumerate(units):
        if u["hidden"]: continue
        s = u["s"] - .04; nxt = next((x["s"] for x in units[k + 1:]), end + 1)
        e = min(u["e"] + .7, nxt - .05, end - .05)
        for h0, h1 in hide:
            if s < h0 < e: e = h0 - .02
            if h0 - .02 <= s < h1: s = h1 + .02          # never on top of a graphic: a line that starts under it waits for it to clear
        if e - s < .25 and any(h0 - .02 <= u["s"] < h1 for h0, h1 in hide): continue
        if e - s < .25: e = s + .25
        txt = "\\N".join(wrap(u["text"], font, 56))
        # (Dan 2026-11-23: no dark glow/shadow box behind the captions; thin outline + soft drop shadow only, his night-Short spec)
        ev.append(f"Dialogue: 1,{tass(s)},{tass(e)},C,,0,0,0,,{{\\fad(90,90)}}{txt}")
    # opening hook (print style: YU white line + BodoniH yellow line), top band, clear of his head on the wide
    if P.HOOK:
      l1, l2, h0, h1 = P.HOOK
      ev.append(f"Dialogue: 2,{tass(h0)},{tass(h1)},H1,,0,0,0,,{{\\an8\\pos(540,300)\\fad(220,260)\\blur9\\t(0,260,\\blur4)\\fscx108\\fscy108\\t(0,320,\\fscx100\\fscy100)}}{l1}")
      ev.append(f"Dialogue: 2,{tass(h0 + .45)},{tass(h1)},H2,,0,0,0,,{{\\an8\\pos(540,372)\\fad(200,260)\\blur10\\t(0,300,\\blur4)\\fscx118\\fscy118\\t(0,340,\\fscx100\\fscy100)}}{l2}")
    if getattr(P, "BAM", False) and not os.path.exists(f"{N}/work/bam.mp4"):   # bam.py renders the graphic version
        bams = [w for w in W if mq.n_(w["w"]) == "bam"]
        if hasattr(P, "BAM_T"): bams = [dict(w="bam", s=t) for t in P.BAM_T]          # measured syllable onsets on the cut voice
        for j, b in enumerate(bams):
            e = bams[j + 1]["s"] if j + 1 < len(bams) else min(b["s"] + .38, next((u["s"] for u in units if u["s"] > b["s"] and not u["hidden"]), end) - .05)
            col = "&H0000E3FF&" if j % 2 == 0 else "&H00FFFFFF&"; rot = (-4, 3, -2, 4, -3, 2, 0)[j % 7]
            ev.append(f"Dialogue: 3,{tass(b['s'] - .02)},{tass(e)},B,,0,0,0,,{{\\an8\\pos(540,320)\\c{col}\\frz{rot}\\fscx150\\fscy150\\t(0,110,\\fscx100\\fscy100)\\blur4\\t(0,110,\\blur0)}}BAM")
    hdr = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           "Style: C,Public Sans,56,&H00CEF0FD,&H00CEF0FD,&H00101010,&H8C000000,0,-1,0,0,100,100,0,0,1,2,2,2,192,192,292,1\n"
           "Style: G,Public Sans,56,&HFF000000,&HFF000000,&H8A000000,&HFF000000,0,-1,0,0,100,100,0,0,1,9,0,2,192,192,292,1\n"
           "Style: H1,YU-Helvetica,74,&H00FFFFFF,&H00FFFFFF,&H64000000,&H82000000,0,0,0,0,94,100,-3,0,1,5,3,8,150,150,0,1\n"
           "Style: H2,BodoniH,150,&H0000E3FF,&H0000E3FF,&H78000000,&H82000000,0,0,0,0,100,108,-6,0,1,5,4,8,150,150,0,1\n"
           "Style: B,YU-Helvetica,190,&H0000E3FF,&H0000E3FF,&H00000000,&H96000000,0,0,0,0,96,100,-6,0,1,0,6,8,150,150,0,1\n\n"
           "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    open(f"{N}/work/caps.ass", "w").write(hdr + "\n".join(ev) + "\n")
    json.dump(units, open(f"{N}/work/units.json", "w"), indent=0)
    print(f"caps: {sum(not u['hidden'] for u in units)} caption phrases shown, {sum(u['hidden'] for u in units)} under graphics/top words, {len(W)} words covered")


# ------------------------------------------------------------------ sound
def dec(path, ss=0.0, dur=None):
    cmd = [FF, "-v", "error", "-ss", f"{ss:.3f}"] + (["-t", f"{dur:.3f}"] if dur else []) + ["-i", path, "-map", "0:a:0", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(run(cmd).stdout if False else subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()


def lufs(x):
    p = "/tmp/claude-501/_l.f32"; x.astype(np.float32).tofile(p)
    j = subprocess.run([FF, "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", p, "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(json.loads(j[j.rfind("{"):j.rfind("}") + 1])["input_i"])


def outro_sfx(k):
    import ast
    src = open(BOOK + "/gfx/v_outro.py").read()
    node = [n for n in ast.parse(src).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "OUTRO_SFX"][0]
    return ast.literal_eval(node.value)[k]


def mix(N, P):
    fresh(N); S = mq.spans(N); v1 = np.load(f"{N}/voice.npy"); body = len(v1); tail = int(OF / FPS * SR)
    qj = json.load(open(f"{N}/work/q.json")) if os.path.exists(f"{N}/work/q.json") and getattr(P, "Q", None) else None
    qs = int(round(qj["frames"] / FPS * SR)) if qj else 0           # question pre-roll: the voice starts after it
    L = qs + body + tail
    # voice: the CLV mic is already clean - only a 70 Hz high-pass and a gentle 2:1 glue, nothing else
    p = f"{N}/work/v.f32"; v1.astype(np.float32).tofile(p)
    v = np.frombuffer(subprocess.run([FF, "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", p, "-af",
                                      "highpass=f=70,acompressor=threshold=-20dB:ratio=2:attack=12:release=180:makeup=1", "-f", "f32le", "-ac", "1", "-"],
                                     capture_output=True).stdout, np.float32)[:body]
    v = np.concatenate([v, np.zeros(body - len(v), np.float32)]); V = np.stack([v, v], 1)
    vl = lufs(V)
    # music: one DAN SOUNDTRAX track from frame 0 through the outro, ~7.5 dB under the voice, 0.35 s in, easing to 10 % over the outro
    m = dec(MUSIC_DIR + P.MUSIC, P.MUSIC_SS, L / SR + .5)[:L]
    if len(m) < L: m = np.concatenate([m, np.zeros((L - len(m), 2), np.float32)])
    m *= 10 ** ((vl - 7.5 - lufs(m[:body])) / 20)
    fi = int(.35 * SR); m[:fi] *= np.linspace(0, 1, fi)[:, None]
    g = .1 + .9 * np.cos(np.linspace(0, np.pi / 2, tail)) ** 2; m[qs + body:] *= g[:, None]; m[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR))[:, None]
    y = m.copy(); y[qs:qs + body] += V
    # SFX: tamed, at their planned times; named anchors resolve from the build
    W = json.load(open(f"{N}/words_out.json")); anchors = {}
    try:
        import re; src = open(f"gfx/n1_chatter.py").read() if N == "n1" else ""
        h0, h1 = P.HIDE[0]; nr = next(w["s"] for w in W if mq.n_(w["w"]) == "not" and h0 + 2 < w["s"] < h1)
        anchors["nr"] = nr
    except StopIteration: pass
    b = list(getattr(P, "BAM_T", [])) or [w["s"] for w in W if mq.n_(w["w"]) == "bam"]; anchors["bam"] = b[0] if b else None
    q0 = qs / SR
    hits = [((anchors.get(t) if isinstance(t, str) else t), f, db) for t, f, db in P.SFX]
    hits = [(None if t is None else q0 + t, f, db) for t, f, db in hits] + [(q0 + body / SR + t, f, db) for t, f, db in outro_sfx(P.OUTRO)]
    if qj:   # the question scene: a riser into the slam, a sub hit on it, a soft flare into the answer
        hits += [(0.0, "swoosh-riser-reverb-390309.mp3", -10), (qj["t_big"] - .02, "Cinematic Sub Drop - 03.wav", -6), (q0 - .32, "Flare.wav", -12)]
    last = None; n = 0
    for t, f, db in sorted([h for h in hits if h[0] is not None]):
        if f == last: print(f"  note: {f} twice in a row at {t:.2f}, skipped"); continue
        x = tame(dec(SFXP[f])) * 10 ** (db / 20); i0 = int(t * SR); x = x[:max(0, L - i0)]; y[i0:i0 + len(x)] += x; last = f; n += 1
    p = f"{N}/work/mix.f32"; y.astype(np.float32).tofile(p)
    j = subprocess.run([FF, "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", p, "-af", "loudnorm=I=-15:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(j[j.rfind("{"):j.rfind("}") + 1])
    af = (f"loudnorm=I=-15:TP=-1.5:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}"
          f":offset={j['target_offset']}:linear=true,alimiter=limit=0.84:attack=3:release=60:level=disabled")
    run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", p, "-af", af, "-ar", str(SR), "-c:a", "pcm_s24le", f"{N}/work/audio.wav"])
    os.remove(p); print(f"mix: voice {vl:.1f} LUFS before final, music {P.MUSIC}, {n} SFX (incl. outro hits)")


def asm(N, P):
    S = mq.spans(N); NF = round(sum(b - a for a, b in S) * FPS); w = f"{N}/work"
    out = f"{N}/N{N[1:]} - {P.TITLE}.mp4"
    QF = json.load(open(f"{w}/q.json"))["frames"] if os.path.exists(f"{w}/q.json") and getattr(P, "Q", None) else 0
    gi = os.path.exists(f"{w}/giant.mp4") and getattr(P, "GIANT", None)
    # 2026-11-23: a failed caps step left an old caps.ass in place (N1 "in the floor", N5 0.7 s late); never burn captions older than the words
    if os.path.getmtime(f"{w}/caps.ass") < os.path.getmtime(f"{N}/words_out.json"): raise SystemExit(f"{w}/caps.ass is older than words_out.json: fix PHRASES and run caps")
    bm = os.path.exists(f"{w}/bam.mp4") and os.path.exists(f"{w}/bam.json")
    ov = "[0:v]"
    if gi: ov = f"{ov}[3:v]overlay=0:0:eof_action=pass,format=yuv420p[b0];[b0]"
    if bm:
        bj = json.load(open(f"{w}/bam.json")); ib = 4 if gi else 3
        ov = f"[{ib}:v]setpts=PTS-STARTPTS+{bj['f0']}/30/TB[bm];" + ov + f"[bm]overlay=0:0:eof_action=pass,format=yuv420p[b1];[b1]"
    iq = 3 + bool(gi) + bool(bm)
    if QF:   # question pre-roll, then the answer comes out of the same warm light
        fc = (f"{ov}ass={w}/caps.ass:fontsdir=fonts,fade=in:st=0:d=0.30:color=0xFFF1D6,format=yuv420p[main];"
              f"[{iq}:v]fps=30,format=yuv420p,setsar=1,trim=end_frame={QF},setpts=PTS-STARTPTS[q];"
              f"[1:v]fps=30,scale=1080:1920,format=yuv420p,setsar=1,trim=end_frame={OF},setpts=PTS-STARTPTS[out];[q][main][out]concat=n=3:v=1:a=0[v]")
    else:
        fc = (f"{ov}ass={w}/caps.ass:fontsdir=fonts,format=yuv420p[main];"
              f"[1:v]fps=30,scale=1080:1920,format=yuv420p,setsar=1,trim=end_frame={OF},setpts=PTS-STARTPTS[out];[main][out]concat=n=2:v=1:a=0[v]")
    run([FF, "-v", "error", "-y", "-i", f"{w}/base.mp4", "-i", OUTRO.format(P.OUTRO), "-i", f"{w}/audio.wav"] + (["-i", f"{w}/giant.mp4"] if gi else []) + (["-i", f"{w}/bam.mp4"] if bm else []) + (["-i", f"{w}/q.mp4"] if QF else []) + ["-filter_complex", fc,
         "-map", "[v]", "-map", "2:a", "-frames:v", str(QF + NF + OF), "-r", "30", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high",
         "-level:v", "4.2", "-maxrate", "14M", "-bufsize", "28M", "-g", "60"] + TAGS + ["-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out])
    got = int(run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", out]).stdout)
    print(f"asm: {got}/{QF + NF + OF} frames ({(QF + NF + OF) / FPS:.2f} s)", "OK" if got == QF + NF + OF else "MISMATCH", "->", out)


if __name__ == "__main__":
    N = sys.argv[1]; st = sys.argv[2:] or ["pic", "caps", "mix", "asm"]; P = load(N)
    for s in st: globals()[s](N, P)
