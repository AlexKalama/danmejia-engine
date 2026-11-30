"""shorts/build.py N [N ...] : book doc ep 1 -> vertical Shorts in the documentary's own style (Dan 2026-11-21: "same style").
Each Short replays passages of the finished film (slate.py) re-framed for 9:16:
  B-roll    -> re-cut from its 4K source as a full-screen vertical shot (subject centred, same grade, slow push)
  graphics  -> the film's explainer / divider as a clean rounded card in the vertical safe box (x 64-888) over its own blurred glow
  text      -> the film's dynamic-text overlays on the same card position; Public Sans Italic subtitles (the film's) hidden under them
  sound     -> the film's own stems (voice, music bed, its SFX hits) cut with the passages; the bed carries on under the Shorts outro
Everything lands at the same moment as in the film. Output: shorts/out/S<N> - <title>.mp4 (1080x1920, level 4.2, 14M cap)."""
import json, os, re, subprocess, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DOC = os.path.dirname(HERE); os.chdir(DOC)
sys.path.insert(0, DOC); sys.path.insert(0, HERE); import render as R
from slate import SLATE, CTA
sys.path.insert(0, "/Users/aktorking/Downloads/danmejia-engine/tools/cinematic"); from sfx_tame import tame
FF = os.path.expanduser("~/.local/bin/ffmpeg"); FP = os.path.expanduser("~/.local/bin/ffprobe"); FPS = 30; SR = 48000
T = json.load(open("timeline.json")); W = T["words"]; SH = json.load(open("shots.json")); CUES = json.load(open("gfx/cues.json"))
OUTRO = "gfx/out/v_outro_{}.mp4"; OF = 120      # 4.0 s, three print-style variations (gfx/v_outro.py), picked per Short in slate.py
FONTS = "/Users/aktorking/Downloads/danmejia-engine/library/fonts"
SFXP = {os.path.basename(p): p for p in json.load(open("/Users/aktorking/Downloads/danmejia-engine/tools/cinematic/sfx_paths.json")).values()}
CX, CY, CW, CH = 64, 520, 824, 464
# B-roll whose subject does not survive a 9:16 crop (couples split, faces cut, text cut, bokeh only): played whole as a rounded
# 16:9 card over its own blurred frame (contact sheet qa/vcrop_*.jpg, 2026-11-21)
CARD = {"the_relationship", "park_car", "bank_check", "good_change", "better_life", "cycle_unaware", "dinner_phones", "dinner_phones_old", "father",
        "feed_body", "meet", "sun_face", "your_father", "family_sofa", "watch_child", "mountain_breath", "feed_couple"}
BW, BH, BX, BY = 1040, 586, 20, 525
# shots too dark for a phone (they trip blackdetect): lifted after the grade. park_car = two headlights in near-black (S1 0:31)
LIFT = {"park_car": ",curves=all='0/0 0.06/0.10 0.25/0.42 0.6/0.78 1/1',eq=saturation=1.1"}          # card box: inside the safe box (nothing right of x 888, nothing above y 288)
TAGS = ["-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
n_ = lambda w: re.sub(r"[^a-z0-9$]", "", w.lower())


def find(ph, after=0, end=False):
    p = [n_(x) for x in ph.split() if n_(x)]
    for i in range(after, len(W) - len(p) + 1):
        if all(n_(W[i + k]["w"]) == p[k] for k in range(len(p))): return (i + len(p) - 1) if end else i
    raise SystemExit("phrase not found: " + ph)


def ranges(s):
    """film-time passages, starting just before the first word and ending in the pause after the last (whole frames)"""
    out = []
    for a_ph, b_ph in s["parts"]:
        i = find(a_ph); j = find(b_ph, i, True)
        a = W[i]["s"] - .22; b = W[j]["e"] + .32
        if i > 0: a = max(a, W[i - 1]["e"] + .06)
        if j + 1 < len(W): b = min(b, W[j + 1]["s"] - .06)
        a = max(a, 0.0); out.append((round(a * FPS) / FPS, round(b * FPS) / FPS))
    if s.get("cta"): out.append((round(CTA[0] * FPS) / FPS, round(CTA[1] * FPS) / FPS))
    return out


def cmask():
    p = "shorts/broll_mask.png"
    if not os.path.exists(p):
        from PIL import Image, ImageDraw
        im = Image.new("L", (BW, BH), 0); ImageDraw.Draw(im).rounded_rectangle((0, 0, BW - 1, BH - 1), radius=44, fill=255); im.save(p)
    return p


def mask():
    p = "shorts/card_mask.png"
    if not os.path.exists(p):
        from PIL import Image, ImageDraw
        im = Image.new("L", (CW, CH), 0); ImageDraw.Draw(im).rounded_rectangle((0, 0, CW - 1, CH - 1), radius=30, fill=255); im.save(p)
    return p


_GB = {}
def gbox(src):
    """the box the graphic actually draws in (bright pixels over its whole length), padded; graphics are black paper + yellow/white ink"""
    if src not in _GB:
        r = subprocess.run([FF, "-v", "error", "-i", src, "-vf", "fps=3,scale=480:270,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
        a = np.frombuffer(r, np.uint8).reshape(-1, 270, 480).max(0) > 70
        ys, xs = np.where(a)
        if len(xs) == 0: _GB[src] = (0, 0, 1920, 1080)
        else:
            x0, x1, y0, y1 = xs.min() * 4 - 40, xs.max() * 4 + 44, ys.min() * 4 - 40, ys.max() * 4 + 44
            x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(1920, x1), min(1080, y1)
            w_, h_ = (x1 - x0) // 2 * 2, (y1 - y0) // 2 * 2
            _GB[src] = (x0, y0, w_, h_)
    return _GB[src]


def piece(o, s, p0, p1):
    """one vertical shot of nf frames from film frames [p0, p1) of shot s"""
    nf = p1 - p0; d = nf / FPS; off = (p0 - s["f0"]) / FPS
    vg = f"gfx/out/v_{s['key']}.mp4"
    if s["kind"] == "g" and os.path.exists(vg):           # the graphic's own vertical version (gfx/v_*.py), full frame, same timing
        pre = f"tpad=start_mode=clone:start_duration={-off:.4f}," if off < 0 else ""     # sliver absorbed before the graphic: hold its first frame
        cmd = [FF, "-v", "error", "-y", "-ss", f"{max(off, 0):.4f}", "-i", vg, "-vf",
               f"fps=30,scale=1080:1920,setsar=1,{pre}tpad=stop_mode=clone:stop_duration=30,trim=end_frame={nf},format=yuv420p",
               "-an", "-frames:v", str(nf), "-r", "30", "-c:v", "libx264", "-preset", "fast", "-crf", "16"] + TAGS + [o]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode: raise SystemExit(f"piece failed {o}: {r.stderr[-400:]}")
        return
    if s["kind"] == "g":
        import gcam
        got = gcam.render(s["src"], max(off, 0.0), nf, o)
        if got != nf: raise SystemExit(f"graphic piece short {o}: {got}/{nf}")
        return
    if False:
        bx, by, bw, bh = gbox(s["src"])
        sc = min(824 / bw, 862 / bh); fw, fh = int(bw * sc) // 2 * 2, int(bh * sc) // 2 * 2
        px, py = 476 - fw // 2, 288 + (862 - fh) // 2
        cmd = [FF, "-v", "error", "-y", "-ss", f"{off:.4f}", "-i", s["src"], "-filter_complex",
               f"color=c=0x050505:s=1080x1920:r=30[bg];"
               f"[0:v]fps=30,format=yuv420p,crop={bw}:{bh}:{bx}:{by},scale={fw}:{fh}:flags=lanczos,format=yuva420p[fg0];"
               f"color=c=white:s={fw - 60}x{fh - 60}:r=30,format=gray,pad={fw}:{fh}:30:30:black,gblur=sigma=14[m];[fg0][m]alphamerge[fg];"
               f"[bg][fg]overlay={px}:{py}:shortest=1,noise=alls=3:allf=t,tpad=stop_mode=clone:stop_duration=2,trim=end_frame={nf},setsar=1,format=yuv420p[v]", "-map", "[v]"]
    elif s["key"] in CARD:
        lift = LIFT.get(s["key"], "")
        ss = max(0.0, s["ss"] + off); fps = float(s.get("fps", 30)); fr = "framerate=fps=30" if abs(fps - 30) > .5 and fps < 45 else "fps=30"
        z = f"(1.0+0.04*(0.5-0.5*cos(PI*min(t/{max(d, .5):.3f}\\,1))))"
        cmd = [FF, "-v", "error", "-y", "-ss", f"{ss:.4f}", "-i", s["src"], "-loop", "1", "-i", cmask(), "-filter_complex",
               f"[0:v]{fr},scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos:in_range=auto:out_range=tv,crop=1920:1080,format=yuv420p,setsar=1,{R.GRADE}{lift},split[a][b];"
               f"[a]scale=-2:1920,crop=1080:1920,boxblur=36:3,eq=brightness=-0.22:saturation=0.8[bg];"
               f"[b]scale=w='trunc({BW}*{z}/2)*2':h=-2:eval=frame:flags=bicubic,crop={BW}:{BH},format=yuva420p[fg0];[1:v]format=gray,scale={BW}:{BH}[m];[fg0][m]alphamerge[fg];"
               f"[bg][fg]overlay={BX}:{BY}:shortest=1,tpad=stop_mode=clone:stop_duration=2,trim=end_frame={nf},setsar=1,format=yuv420p[v]", "-map", "[v]"]
    else:
        ss = max(0.0, s["ss"] + off); fps = float(s.get("fps", 30)); fr = "framerate=fps=30" if abs(fps - 30) > .5 and fps < 45 else "fps=30"
        sx = min(max(float(s.get("sx", .5)), .2), .8)
        z = f"(1.0+0.05*(0.5-0.5*cos(PI*min(t/{max(d, .5):.3f}\\,1))))"
        cmd = [FF, "-v", "error", "-y", "-ss", f"{ss:.4f}", "-i", s["src"], "-vf",
               f"{fr},scale=-2:1920:flags=lanczos:in_range=auto:out_range=tv,format=yuv420p,setsar=1,"
               f"scale=w=-2:h='trunc(1920*{z}/2)*2':eval=frame:flags=bicubic,crop=1080:1920:x='max(0\\,min(iw-1080\\,iw*{sx:.3f}-540))':y='(ih-1920)/2',"
               f"{R.GRADE},setsar=1,tpad=stop_mode=clone:stop_duration=2,trim=end_frame={nf},format=yuv420p"]
    cmd += ["-an", "-frames:v", str(nf), "-r", "30", "-c:v", "libx264", "-preset", "fast", "-crf", "16"] + TAGS + [o]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise SystemExit(f"piece failed {o}: {r.stderr[-400:]}")


def ass(rg, name):
    """the film's subtitles inside the passages, re-timed and re-set for 9:16 (centred on the safe column x 476)"""
    src = open("caps.ass").read().split("[Events]")[1].splitlines()
    ev = []; base = 0.0
    def tsec(x): h, m, s = x.split(":"); return int(h) * 3600 + int(m) * 60 + float(s)
    def tass(t): t = max(t, 0); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
    for a, b in rg:
        for ln in src:
            if not ln.startswith("Dialogue:"): continue
            f = ln.split(",", 9); s0, e0 = tsec(f[1]), tsec(f[2])
            if e0 <= a or s0 >= b: continue
            s1, e1 = max(s0, a) - a + base, min(e0, b) - a + base
            txt = f[9].replace("\\pos(960,928)", "\\pos(476,1330)")
            ev.append(f"Dialogue: 0,{tass(s1)},{tass(e1)},S,,0,0,0,,{txt}")
        base += b - a
    hdr = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           "Style: S,Public Sans,62,&H00E6FBFF,&H00E6FBFF,&H00000000,&H64000000,0,-1,0,0,100,100,0.2,0,1,0,3,5,96,224,0,1\n\n"
           "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    open(name, "w").write(hdr + "\n".join(ev) + "\n")
    return len(ev)


def outro_sfx(k):
    import ast
    src = open(os.path.join(DOC, "gfx", "v_outro.py")).read()
    node = [n for n in ast.parse(src).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "OUTRO_SFX"][0]
    return ast.literal_eval(node.value)[k]


def audio(rg, out, ok="a"):
    V = np.load("shorts/stems/voice.npy", mmap_mode="r"); M = np.load("shorts/stems/music.npy", mmap_mode="r"); X = np.load("shorts/stems/sfx.npy", mmap_mode="r")
    vo, mu, fx = [], [], []
    xv, xm = int(.03 * SR), int(.35 * SR)
    def join(lst, y, xf):
        if not lst: lst.append(y.copy()); return
        prev = lst[-1]; k = min(xf, len(prev), len(y)); c = np.linspace(0, np.pi / 2, k)
        fo, fi = np.cos(c) ** 2, np.sin(c) ** 2
        if y.ndim == 2: fo, fi = fo[:, None], fi[:, None]
        prev[-k:] = prev[-k:] * fo + y[:k] * fi; lst.append(y[k:].copy())
    for a, b in rg:
        i0, i1 = int(round(a * SR)), int(round(b * SR))
        join(vo, np.asarray(V[i0:i1], np.float32), xv); join(mu, np.asarray(M[i0:i1], np.float32), xm); join(fx, np.asarray(X[i0:i1], np.float32), xv)
    v = np.concatenate(vo); m = np.concatenate(mu); x = np.concatenate(fx)
    vv = v if v.ndim == 1 else v.mean(1)
    subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ar", "16000", out.replace("audio.wav", "voice16.wav")],
                   input=vv.astype(np.float32).tobytes(), check=True)
    # the bed keeps going under the Shorts outro, easing to 10 % (cos^2), then out
    tail = int((OF / FPS + .2) * SR); e1 = int(round(rg[-1][1] * SR)); mt = np.asarray(M[e1:e1 + tail], np.float32).copy()
    g = .1 + .9 * np.cos(np.linspace(0, np.pi / 2, len(mt))) ** 2; mt *= g[:, None]; mt[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))[:, None]
    L = len(v) + len(mt); y = np.zeros((L, 2), np.float32)
    y[:len(v)] += v[:, None]; y[:len(m)] += m * 10 ** (2.5 / 20); y[len(m):len(m) + len(mt)] += mt * 10 ** (2.5 / 20); y[:len(x)] += x
    p = SFXP.get("Flare two.wav")                                   # a flare on the first frame (Shorts recipe)
    if p:
        f = subprocess.run([FF, "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        f = tame(np.frombuffer(f, np.float32).reshape(-1, 2).copy()) * 10 ** (-6 / 20); y[:len(f)] += f[:L]
    for t, nm, db in outro_sfx(ok):                                  # the outro's own hits (whoosh, subscribe tick, like flare)
        p = SFXP.get(nm)
        if not p: continue
        f = subprocess.run([FF, "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        f = tame(np.frombuffer(f, np.float32).reshape(-1, 2).copy()) * 10 ** (db / 20); i0 = len(v) + int(t * SR)
        f = f[:max(0, L - i0)]; y[i0:i0 + len(f)] += f
    y.astype(np.float32).tofile(out + ".f32")
    j = subprocess.run([FF, "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", out + ".f32", "-af", "loudnorm=I=-15:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(j[j.rfind("{"):j.rfind("}") + 1])
    af = (f"loudnorm=I=-15:TP=-1.5:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}"
          f":offset={j['target_offset']}:linear=true,alimiter=limit=0.84:attack=3:release=60:level=disabled")
    subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", out + ".f32", "-af", af, "-ar", str(SR), "-c:a", "pcm_s24le", out], check=True)
    os.remove(out + ".f32")


_WM = None
# Dan 2026-11-22: captions hide only under graphics that spell out his words; icon / chart graphics (the curve, the phone, no-change grid,
# loop, dividers) keep the captions underneath (they sit at y ~1215, below the centred graphic, which ends above y ~1020)
TEXT_GFX = {"hedonic", "missing", "equation"}
def retime(words, wav, cache):
    """Dan 2026-11-22: every word on its spoken time. Script words (exact spelling) take their times from large-v3 run on THIS Short's
    own cut voice; matched by sequence alignment; any unmatched word is interpolated between its matched neighbours."""
    import difflib
    import hashlib
    hv = hashlib.md5(open(wav, "rb").read()).hexdigest(); hp = cache + ".md5"
    if os.path.exists(cache) and os.path.exists(hp) and open(hp).read() == hv: tw = json.load(open(cache))
    elif os.path.exists(cache) and not os.path.exists(hp) and os.path.getmtime(cache) > os.path.getmtime(wav) - 1e9 and os.environ.get("RETIME_TRUST_CACHE") == "1":
        tw = json.load(open(cache)); open(hp, "w").write(hv)
    else:
        global _WM
        from faster_whisper import WhisperModel
        _WM = _WM or WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
        segs, _ = _WM.transcribe(wav, language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
        tw = [dict(w=x.word.strip(), s=x.start, e=x.end) for sg in segs for x in sg.words]; json.dump(tw, open(cache, "w")); open(hp, "w").write(hv)
    A = [n_(w["w"]) for w in words]; B = [n_(w["w"]) for w in tw]
    got = [None] * len(words)
    for a0, b0, n in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
        for k in range(n): got[a0 + k] = (tw[b0 + k]["s"], tw[b0 + k]["e"])
    out = [dict(w) for w in words]; nm = 0
    for i, g in enumerate(got):
        if g: out[i]["s"], out[i]["e"] = g; nm += 1
    for i, g in enumerate(got):                       # unmatched: keep its own length, placed after the previous word's new end
        if not g:
            prv = out[i - 1]["e"] if i else 0.0; ln = words[i]["e"] - words[i]["s"]
            nxt = next((out[j]["s"] for j in range(i + 1, len(out)) if got[j]), prv + ln + .05)
            out[i]["s"] = max(prv, min(words[i]["s"], nxt - ln)); out[i]["e"] = min(out[i]["s"] + ln, nxt)
    # snap: a word that starts after a pause starts exactly where the voice comes back in (10 ms energy, measured on this voice)
    r = subprocess.run([FF, "-v", "error", "-i", wav, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    x = np.frombuffer(r, np.float32); k = 160; en = 20 * np.log10(np.sqrt((x[:len(x) // k * k].reshape(-1, k) ** 2).mean(1)) + 1e-9)
    thr = max(-46.0, float(np.percentile(en, 85)) - 24); ns = 0
    def onset(t):
        best = None; quiet = False
        for i in range(max(int((t - .45) * 100), 15), min(int((t + .45) * 100), len(en))):
            if en[i] > thr and (en[i - 6:i] < thr).all() and (best is None or abs(i / 100 - t) < abs(best - t)):
                best = i / 100; quiet = bool((en[i - 15:i] < thr).all())
        return best, quiet
    for i, w in enumerate(out):                          # Whisper often butts words together across a real pause, so look at the audio
        lo = out[i - 1]["s"] + .15 if i else -1.0          # never onto a gap inside the previous word
        hi = out[i + 1]["s"] - .05 if i + 1 < len(out) else 1e9
        o, quiet = onset(w["s"])
        if o is not None and quiet and i: lo = min(lo, o - .02)   # a real pause (>=150 ms) before the onset: no word can live inside it
        if o is not None and lo < o < hi:
            if abs(o - w["s"]) > .03: ns += 1
            w["s"] = o; w["e"] = max(w["e"], o + .08)
            if i: out[i - 1]["e"] = min(out[i - 1]["e"], o - .02) if out[i - 1]["e"] > o else out[i - 1]["e"]
    print(f"retime: {nm}/{len(words)} words matched to the Short's own voice, {ns} starts snapped to the voice onset", flush=True)
    return out


def build(s):
    N = s["n"]; w = f"shorts/work/S{N}"; os.makedirs(w, exist_ok=True); rg = ranges(s)
    # picture: every film shot inside the passages, in order, frame-exact
    plan = []
    for a, b in rg:
        fa, fb = round(a * FPS), round(b * FPS)
        for sh in SH:
            p0, p1 = max(fa, sh["f0"]), min(fb, sh["f1"])
            if p1 - p0 > 0: plan.append((sh, p0, p1))
    # Dan 2026-11-23: never a flash - a film shot that only grazes a passage edge (< 1 s) is absorbed by its neighbouring B-roll
    #   (the neighbour simply plays its own footage a little longer); graphics are never extended past their own frames
    merged = True
    while merged:
        merged = False
        for i, (sh, p0, p1) in enumerate(plan):
            if p1 - p0 >= 30 or len(plan) < 2: continue
            nxt = plan[i + 1] if i + 1 < len(plan) and plan[i + 1][1] == p1 else None
            prv = plan[i - 1] if i > 0 and plan[i - 1][2] == p0 else None
            if nxt and nxt[0]["kind"] != "g": plan[i + 1] = (nxt[0], p0, nxt[2]); del plan[i]; merged = True; break
            if prv and prv[0]["kind"] != "g": plan[i - 1] = (prv[0], prv[1], p1); del plan[i]; merged = True; break
            # Dan 2026-11-23 (2nd note): no B-roll neighbour -> the next graphic starts on its own first frame held, the previous holds its last
            if nxt: plan[i + 1] = (nxt[0], p0, nxt[2]); del plan[i]; merged = True; break
            if prv: plan[i - 1] = (prv[0], prv[1], p1); del plan[i]; merged = True; break
    short = [(sh.get("key"), p1 - p0) for sh, p0, p1 in plan if p1 - p0 < 30]
    assert not short, f"S{N} sub-second pieces left: {short}"
    files = []
    for k, (sh, p0, p1) in enumerate(plan):
        o = f"{w}/p{k:03d}.mp4"; piece(o, sh, p0, p1); files.append(o)
    NF = sum(p1 - p0 for _, p0, p1 in plan)
    # dynamic text: every word, the film's key text lines as the yellow Bodoni-H phrases
    words, emph, base = [], set(), 0.0
    for a, b in rg:
        words += [dict(w=w["w"], s=w["s"] - a + base, e=w["e"] - a + base) for w in W if a <= (w["s"] + w["e"]) / 2 <= b]
        for t in T["texts"]:
            if a <= t["t0"] < b:
                lines = [l.strip() for l in t["text"].split("|") if l.strip()]
                for l in (lines if t["style"] in ("giant", "stack") else lines[-1:]):
                    emph.add(re.sub(r"[^a-z0-9' ]", "", l.lower().replace("\u2019", "'")).strip())
        base += b - a
    emph |= set(s.get("emph", []))
    # the film's dynamic-text moments in their vertical versions (gfx/v_text.py), same timing; captions step aside under them
    ov = []; base = 0.0
    for a, b in rg:
        for t in T["texts"]:
            fn = f"gfx/out/v_{t['name']}.mov"; t1 = t["t0"] + CUES[t["name"]]["dur"]
            o0, o1 = max(a, t["t0"]), min(b, t1)
            if o1 - o0 > .3 and os.path.exists(fn): ov.append((fn, o0 - t["t0"], o1 - o0, base + o0 - a))
        base += b - a
    ov = []                       # Dan 2026-11-22: no mid-screen text overlays; their lines are the yellow key phrases in the one low caption spot
    hide = []; t_ = 0.0           # captions step aside only while an explainer graphic says it all (not on dividers)
    for sh, p0, p1 in plan:
        d_ = (p1 - p0) / FPS
        if sh["kind"] == "g" and sh["key"] in TEXT_GFX: hide.append((t_ + .05, t_ + d_ - .05))
        t_ += d_
    if s.get("cta"):                                  # the book graphic shows his words itself: captions step aside under it
        c0 = sum(b_ - a_ for a_, b_ in rg[:-1]); hide.append((c0 - .05, c0 + rg[-1][1] - rg[-1][0] + .1))
    lo = f"{w}/base_lo.mp4"
    ins = []
    for f in files: ins += ["-i", f]
    subprocess.run([FF, "-v", "error", "-y"] + ins + ["-filter_complex", "".join(f"[{i}:v]" for i in range(len(files))) + f"concat=n={len(files)}:v=1:a=0,scale=108:192[v]",
                    "-map", "[v]", "-c:v", "libx264", "-crf", "30", lo], check=True)
    audio(rg, f"{w}/audio.wav", s.get("outro", "a"))
    words = retime(words, f"{w}/voice16.wav", f"{w}/tx_large.json")
    import dyncaps
    nc = dyncaps.make(words, sorted(emph), lo, f"{w}/caps.ass", f"{w}/units.json", hide, s.get("phrases"))
    fc = ["".join(f"[{i}:v]" for i in range(len(files))) + f"concat=n={len(files)}:v=1:a=0,setpts=PTS-STARTPTS[b0]"]; last = "[b0]"; j = len(files)
    for fn, ss, du, at in ov:
        ins += ["-ss", f"{ss:.4f}", "-t", f"{du:.4f}", "-i", fn]
        fc.append(f"[{j}:v]setpts=PTS-STARTPTS+{at:.4f}/TB,format=yuva420p[o{j}]")
        fc.append(f"{last}[o{j}]overlay=0:0:eof_action=pass[v{j}]"); last = f"[v{j}]"; j += 1
    fc.append(f"{last}ass={w}/caps.ass:fontsdir={FONTS},fade=t=in:st=0:d=0.25,format=yuv420p[main]")
    ins += ["-i", OUTRO.format(s.get("outro", "a"))]; fc.append(f"[{j}:v]fps=30,scale=1080:1920,format=yuv420p,setsar=1,trim=end_frame={OF},setpts=PTS-STARTPTS[out]"); j += 1
    fc.append("[main][out]concat=n=2:v=1:a=0[v]")
    ins += ["-i", f"{w}/audio.wav"]
    out = f"shorts/out/S{N} - {s['title']}.mp4"; os.makedirs("shorts/out", exist_ok=True)
    subprocess.run([FF, "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", f"{j}:a", "-frames:v", str(NF + OF), "-r", "30",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-level:v", "4.2", "-maxrate", "14M", "-bufsize", "28M", "-g", "60"] + TAGS +
                   ["-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out], check=True)
    got = int(subprocess.run([FP, "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", out], capture_output=True, text=True).stdout)
    print(f"S{N} {'OK' if got == NF + OF else 'FRAMES MISMATCH'} {got}/{NF + OF} frames, {len(plan)} shots, {nc} caption phrases, {len(ov)} text moments, emphasis {len(emph)} -> {out}", flush=True)


if __name__ == "__main__":
    want = [int(x) for x in sys.argv[1:]] or [s["n"] for s in SLATE]
    for s in SLATE:
        if s["n"] in want: build(s)
