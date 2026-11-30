"""Final assembly, 4K 29.97: hook (dynamic words, sunset flashes) | welcome (muted) | title | body (grade, graphics, captions,
vignette, grain; rendered in chunks cut where nothing is on screen) | THANKS FOR WATCHING 2, then the mix.
usage: full_assemble.py [hook|welcome|title|body|end|join|all]"""
import json, os, subprocess, sys, re
import numpy as np, proj
FF = proj.ffmpeg; FP = proj.ffprobe; FPS = 30.0
FD = proj.fonts_dir
ESS = proj.essentials_dir + "/"; TEX = proj.tex_dir + "/"
A = "full/asm/"; os.makedirs(A, exist_ok=True)
STAGE = sys.argv[1] if len(sys.argv) > 1 else "all"
TLN = json.load(open("full/timeline.json")); NH, NW, NT, NB, NE = TLN["NH"], TLN["NW"], TLN["NT"], TLN["NB"], TLN["NE"]
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "16", "-profile:v", "high", "-level:v", "5.1", "-pix_fmt", "yuv420p", "-r", "30",
       "-g", "60", "-bf", "3", "-refs", "4", "-rc-lookahead", "20", "-maxrate", "60M", "-bufsize", "120M", "-video_track_timescale", "30000", "-an"]
GRADE = "eq=contrast=1.05:saturation=1.08:gamma=0.985,colorbalance=rh=0.015:bh=-0.015:rm=0.01:bm=-0.01,unsharp=5:5:0.35:5:5:0"
FILM = "vignette=angle=0.32,noise=alls=4:allf=t"
def run(*a): subprocess.run([FF, "-v", "error", "-y", *map(str, a)], check=True)
def frames(p): return int(subprocess.run([FP, "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().rstrip(",").split(",")[0])
HDR = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: S,Public Sans,47,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,-1,0,0,100,100,0.2,0,1,0,3,5,0,0,0,1",
       "Style: H,YU-Helvetica,66,&H00F7F8FA,&H00F7F8FA,&H00000000,&H78000000,-1,0,0,0,100,100,-1.5,0,1,0,4,5,0,0,0,1",
       "Style: HY,BodoniH,80,&H0000E3FF,&H0000E3FF,&H00000000,&H78000000,-1,-1,0,0,100,100,-1,0,1,0,4,5,0,0,0,1", "", "[Events]",
       "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
def ts(t): t = max(t, 0); h = int(t // 3600); m = int(t % 3600 // 60); return f"{h}:{m:02d}:{t % 60:05.2f}"

# ------------------------------------------------------------------ hook
if STAGE in ("hook", "all"):
    HK = json.load(open("full/hook.json")); HW = json.load(open("full/hook_words.json"))
    open(A + "hook_list.txt", "w").write("".join(f"file '{os.path.abspath(s['file_out'])}'\n" for s in HK["shots"]))
    run("-f", "concat", "-safe", "0", "-i", A + "hook_list.txt", "-c", "copy", A + "hook_base.mp4")
    ev = []
    for p in HW:                       # each word appears as spoken; positions are fixed, so the line never reflows
        s0 = p["words"][0]["s"]; parts = []
        for w in p["words"]:
            dt = int(round((w["s"] - s0) * 1000))
            tag = "{\\fnBodoniH\\i1\\b1\\fs88\\c&H00E3FF&}" if w["emph"] else "{\\fnYU-Helvetica\\i0\\b1\\fs68\\c&HFAF8F7&}"
            parts.append(tag + "{\\alpha&HFF&\\blur8\\t(" + str(dt) + "," + str(dt + 140) + ",\\alpha&H00&\\blur0)}" + w["w"])
        ev.append(f"Dialogue: 0,{ts(s0 - .03)},{ts(p['e'])},H,,0,0,0,,{{\\an5\\pos(960,800)\\q2\\fad(0,90)}}" + " ".join(parts))
    open(A + "hook.ass", "w").write("\n".join(HDR + ev) + "\n")
    flashes = HK["flashes"]
    fc = f"[0:v]{GRADE}[g]"; inputs = ["-i", A + "hook_base.mp4"]; ii = 1; last = "g"
    for k, t in enumerate(flashes):
        inputs += ["-loop", "1", "-framerate", "30", "-t", "0.36", "-i", TEX + "sunset.png"]
        fc += f";[{ii}:v]format=rgba,scale=3840:2160,fade=t=in:st=0:d=0.08:alpha=1,fade=t=out:st=0.1:d=0.25:alpha=1,setpts=PTS-STARTPTS+{t - .08:.3f}/TB[f{k}];[{last}][f{k}]overlay=0:0:eof_action=pass[h{k}]"
        last = f"h{k}"; ii += 1
    fc += f";[{last}]ass={A}hook.ass:fontsdir={FD},{FILM},fade=t=out:st={NH / FPS - .12:.3f}:d=0.12:color=white,format=yuv420p[v]"
    run(*inputs, "-filter_complex", fc, "-map", "[v]", "-frames:v", NH, *ENC, A + "hook.mp4")
    print("hook", frames(A + "hook.mp4"), "/", NH)

# ------------------------------------------------------------------ welcome (muted) and end screen
if STAGE in ("welcome", "all"):
    # PROJECT: welcome clip (frame count = NW in full_audio.py)
    run("-i", ESS + "DAN FREE MIND OUTSIDE WALK INTRO.mp4", "-loop", "1", "-t", "0.32", "-i", TEX + "sunset.png", "-filter_complex",
        "[0:v]fps=30,scale=3840:2160:flags=lanczos,setsar=1,format=yuv420p[a];[1:v]format=rgba,scale=3840:2160,fade=t=out:st=0:d=0.3:alpha=1[s];[a][s]overlay=0:0:eof_action=pass,format=yuv420p[v]",
        "-map", "[v]", "-frames:v", NW, *ENC, A + "welcome.mp4")
    print("welcome", frames(A + "welcome.mp4"), "/", NW)
if STAGE in ("end", "all"):
    # PROJECT: end screen (frame count = NE in full_audio.py)
    run("-i", ESS + "THANKS FOR WATCHING 2.mp4", "-vf", "fps=30,scale=3840:2160:flags=lanczos,setsar=1,fade=t=in:st=0:d=0.3:color=white,format=yuv420p",
        "-frames:v", NE, *ENC, A + "end.mp4")
    print("end", frames(A + "end.mp4"), "/", NE)

# ------------------------------------------------------------------ title card
if STAGE in ("title", "all"):
    # Temple: the HyperFrames title (gfx/out/title.mov, alpha) over the carved shrine arch (iPhone IMG_0249, 4K 60p -> 30p, slow push)
    SHR = "/Users/aktorking/Documents/DAN FREE MIND HUB/CLAUDE EDIT RAW FILES/Temple of Truth - Anxiety Conversation with Ash/IPHONE MOV/IMG_0249.MOV"
    run("-ss", "0.6", "-i", SHR, "-i", os.path.abspath("../gfx/out/title.mov"), "-filter_complex",
        f"[0:v]fps=30,scale=4224:2376:flags=lanczos,crop=3840:2160:'(iw-3840)/2+n*0.6':'(ih-2160)/2',setsar=1,{GRADE},eq=brightness=-0.04[b];[1:v]fps=30,scale=3840:2160:flags=lanczos,format=rgba[t];[b][t]overlay=0:0:shortest=1,{FILM},fade=t=in:st=0:d=0.14:color=white,format=yuv420p[v]",
        "-map", "[v]", "-frames:v", NT, *ENC, A + "title.mp4")
    print("title", frames(A + "title.mp4"), "/", NT)

# ------------------------------------------------------------------ body, in chunks
if STAGE in ("body", "all") or STAGE.startswith("chunk") or STAGE.startswith("range"):
    shots = json.load(open("full/shots.json")); EV = json.load(open("full/subs_body.json"))
    DAYCUT = [s["t0"] for s in json.load(open("full/edl.json"))["segs"] if s.get("tag") == "callback"]
    G = [dict(file=os.path.abspath("full/mg2/" + os.path.basename(m["file"])), t0=m["t0"], t1=m["t0"] + m["dur"]) for m in json.load(open("full/mg2/manifest.json"))]   # v2 animated graphics
    # r3 (Dan 2026-11-25 13:17): a branded flare transition on every switch between the conversation and Dan's solo pieces
    SOLO = {"01", "02", "03", "04"}; SG_ = [x for x in json.load(open("full/edl.json"))["segs"] if x["kind"] == "say"]
    TR = [round(x["t0"], 4) for p_, x in zip(SG_, SG_[1:]) if (p_["clip"] in SOLO) != (x["clip"] in SOLO) or (x["clip"] in SOLO and p_["clip"] != x["clip"])]
    json.dump(TR, open("full/transitions.json", "w"))
    # r3 (Dan 11:20): no subtitles while a graphic or dynamic text is on screen - each caption keeps only its clear time
    GW = sorted((g["t0"] - .12, g["t1"] + .12) for g in G)
    def clear_parts(e):
        parts = [(e["s"], e["e"])]
        for a_, b_ in GW:
            nx = []
            for s_, e_ in parts:
                if b_ <= s_ or a_ >= e_: nx.append((s_, e_)); continue
                if a_ > s_: nx.append((s_, a_))
                if b_ < e_: nx.append((b_, e_))
            parts = nx
        return [(s_, e_) for s_, e_ in parts if e_ - s_ >= .35]
    EV = [dict(e, s=s_, e=e_) for e in EV for s_, e_ in clear_parts(e)]
    bounds = [0]; T = 0
    for sh in shots: T += sh["n"]; bounds.append(T)
    def busy(f):
        t = f / FPS
        return any(g["t0"] - .1 <= t <= g["t1"] + .1 for g in G) or any(e["s"] - .05 <= t <= e["e"] + .05 for e in EV) or any(abs(t - x) < .45 for x in TR)
    cuts = [0]; target = 45 * FPS
    for b in bounds[1:-1]:
        if b - cuts[-1] >= target and not busy(b): cuts.append(b)
    cuts.append(bounds[-1])
    chunks = list(zip(cuts[:-1], cuts[1:]))
    if STAGE.startswith("range"):     # range:<t0>:<t1> -> one piece snapped outward to shot bounds (for samples)
        _, ra, rb = STAGE.split(":"); fa_ = max(b for b in bounds if b <= float(ra) * FPS); fb_ = min(b for b in bounds if b >= float(rb) * FPS)
        chunks = [(fa_, fb_)]; print("range", fa_, fb_, round(fa_ / FPS, 2), round(fb_ / FPS, 2))
    else: json.dump(chunks, open(A + "chunks.json", "w")); print("chunks", len(chunks), [round((b - a) / FPS, 1) for a, b in chunks])
    want = None
    if STAGE.startswith("chunk"): want = [int(x) for x in STAGE[5:].split(",")]
    for ci, (f0, f1) in enumerate(chunks):
        if want is not None and ci not in want: continue
        out = A + (f"range_{f0}_{f1}.mp4" if STAGE.startswith("range") else f"body_{ci:02d}.mp4")
        if os.path.exists(out) and frames(out) == f1 - f0: continue
        T0, T1 = f0 / FPS, f1 / FPS
        lst = [s for s, (a, b) in zip(shots, zip(bounds[:-1], bounds[1:])) if a >= f0 and b <= f1]
        open(out.replace(".mp4", "_list.txt"), "w").write("".join(f"file '{os.path.abspath(s['file_out'])}'\n" for s in lst))
        inputs = ["-f", "concat", "-safe", "0", "-i", out.replace(".mp4", "_list.txt")]; fc = f"[0:v]{GRADE}[g]"; last = "g"; ii = 1
        for g in G:            # each graphic is an alpha .mov placed full-frame at its start (it carries its own in/out animation)
            if not (g["t0"] < T1 and g["t1"] > T0): continue
            a = g["t0"] - T0; skip = max(0.0, -a)
            fc += (f";movie={g['file']},trim=start={skip:.4f},setpts=PTS-STARTPTS,fps=30,scale=3840:2160:flags=lanczos,format=rgba,"
                   f"setpts=PTS+{max(a, 0):.4f}/TB[o{ii}];[{last}][o{ii}]overlay=0:0:eof_action=pass:format=auto[v{ii}]"); last = f"v{ii}"; ii += 1
        for t_ in DAYCUT:      # v2h: night -> morning time jump, a soft white flash like the hook's (peak on the cut)
            if T0 <= t_ - .1 and t_ + .4 <= T1:
                fc += (f";color=c=white:s=3840x2160:r=30:d=0.45,format=rgba,colorchannelmixer=aa=0.85,fade=t=in:st=0:d=0.1:alpha=1,fade=t=out:st=0.12:d=0.3:alpha=1,"
                       f"setpts=PTS+{t_ - .1 - T0:.4f}/TB[fl{ii}];[{last}][fl{ii}]overlay=0:0:eof_action=pass:format=auto[v{ii}]"); last = f"v{ii}"; ii += 1
        for k_, t_ in enumerate(TR):     # the flare peaks on the cut frame (frame 9 of 18)
            if T0 <= t_ - .3 and t_ + .3 <= T1:
                fc += (f";movie={os.path.abspath('full/fx/flare_' + ('lr' if k_ % 2 == 0 else 'rl') + '.mov')},setpts=PTS-STARTPTS,format=rgba,"
                       f"setpts=PTS+{t_ - 9 / FPS - T0:.4f}/TB[tr{ii}];[{last}][tr{ii}]overlay=0:0:eof_action=pass:format=auto[v{ii}]"); last = f"v{ii}"; ii += 1
        ev = [e for e in EV if e["s"] < T1 and e["e"] > T0]
        # r3 (Dan 2026-11-25): "remove the blur shadow in the subtitles" - clean white words, no halo, no drop shadow, no blur
        lines = [f"Dialogue: 1,{ts(max(e['s'], T0) - T0)},{ts(min(e['e'], T1) - T0)},S,,0,0,0,,{{\\an5\\pos(960,928)\\bord1.6\\3c&H000000&\\3a&H30&\\shad0\\fad(70,80)}}{e['text']}" for e in ev]
        open(out.replace(".mp4", "_subs.ass"), "w").write("\n".join(HDR + lines) + "\n")
        endfade = f",fade=t=out:st={T1 - T0 - .5:.3f}:d=0.5" if ci == len(chunks) - 1 and False else ""
        fc += f";[{last}]ass={out.replace(".mp4", "_subs.ass")}:fontsdir={FD},{FILM}{endfade},format=yuv420p[vout]"
        run(*inputs, "-filter_complex", fc, "-map", "[vout]", "-frames:v", f1 - f0, *ENC, out.replace(".mp4", "_tmp.mp4"))
        n = frames(out.replace(".mp4", "_tmp.mp4")); assert n == f1 - f0, (ci, n, f1 - f0); os.replace(out.replace(".mp4", "_tmp.mp4"), out); print("chunk", ci, n, flush=True)

# ------------------------------------------------------------------ join + mux
if STAGE in ("join", "all"):
    chunks = json.load(open(A + "chunks.json"))
    parts = [A + "hook.mp4", A + "welcome.mp4", A + "title.mp4"] + [A + f"body_{i:02d}.mp4" for i in range(len(chunks))] + [A + "end.mp4"]
    open(A + "all.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    # r4 disk: one pass (concat + mix) straight to FINAL, no video.mp4; each body chunk is deleted once ffmpeg has moved past it
    import time
    body = [os.path.abspath(A + f"body_{i:02d}.mp4") for i in range(len(chunks))]
    pr = subprocess.Popen([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", A + "all.txt", "-i", "full/mix.wav", "-map", "0:v", "-map", "1:a",
                           "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest", "-movflags", "+faststart", A + "FINAL_4K.mp4"])
    while pr.poll() is None:
        time.sleep(3)
        op = subprocess.run(["/usr/sbin/lsof", "-p", str(pr.pid)], capture_output=True, text=True).stdout
        cur = [i for i, b in enumerate(body) if b in op]
        if cur:
            for b in body[:cur[0]]:
                if os.path.exists(b): os.remove(b); print("freed", os.path.basename(b), flush=True)
    assert pr.returncode == 0, "join failed"
    for b in body:
        if os.path.exists(b): os.remove(b)
    N = NH + NW + NT + NB + NE; n = frames(A + "FINAL_4K.mp4"); print("final frames", n, "/", N); assert n == N
    print("final ok")
