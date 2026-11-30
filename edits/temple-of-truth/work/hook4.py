"""Intro montage v2 (Dan 2026-11-16: "make it look like my references"): the Luang Pi River hook recipe on the 360 footage.
- Dan WIDE (glide path), slow push; line 1 opens on the lantern-lit arcade and swings to him on "these people".
- every spoken word animated: YU-Helvetica white lines, Bodoni-H yellow emphasis, centred lower-middle (mg_build hookfront).
- giant yellow print word BEHIND Dan on the punch word (Archivo Expanded Black, ink texture, white-to-yellow wipe):
  FUTURE / WITCHCRAFT / CHECKOUT DATE; Dan cut out with BiRefNet (key frames + optical flow), composited over it.
- grade, sunset flash between lines, film texture; flare/fade into the welcome clip is done by the audio + assembler.
Stages: python hook4.py shots | matte | mg | comp   (or all). Out: full/asm/hook.mp4 (361 frames at 30 fps)"""
import json, os, re, subprocess, sys, shutil
import numpy as np, cv2
import proj
WD = proj.work + "/"; os.chdir(WD)
sys.path.insert(0, proj.cinematic_tools)
FF = proj.ffmpeg; FPS = 30.0; HK = WD + "hook2/"; os.makedirs(HK + "shots", exist_ok=True)
H = json.load(open("full/hook.json")); PH = json.load(open("full/hook_words.json")); SEGS = H["segs"]; NH = int(round(H["dur"] * FPS))
STAGE = sys.argv[1] if len(sys.argv) > 1 else "all"
GIANT_LINES = [0, 1, 3]       # Temple: the lines that get a giant word + cut-out
LINES = sorted(set(s["line"] for s in SEGS) & set(GIANT_LINES)) if "GIANT_LINES" in globals() else sorted(set(s["line"] for s in SEGS))
def line_span(L):
    ss = [s for s in SEGS if s["line"] == L]; return ss[0]["t0"], ss[-1]["t0"] + ss[-1]["n"] / FPS
# Dan 2026-11-16: "the word future seems cut" (his head hid the U) -> giant words sit in FRONT of him, fully readable
GIANT_BEHIND = True      # v2d (Dan 2026-11-17): words BEHIND him again, placed above his head so no letter is hidden
# PROJECT: the giant yellow word behind Dan for each hook line (line index -> text)
GIANT = {0: "PANIC ATTACK", 1: "THIS WILL PASS", 3: "THE KEY"}   # Temple: line 2 plays over the storm graphic (no giant word, no cut-out)   # v2i: line 2 is now 'you get to do things'
def giant_at(L):
    a, b = line_span(L)
    w = [w for p in PH for w in p["words"] if w["emph"] and a <= w["s"] < b]; return w[0]["s"]

# ------------------------------------------------------------------ 1. shots (4K): hard cuts only (Dan 2026-11-16: "rather a hard cut than long pans")
import hashlib
def words_at(text):
    for p in PH:
        ws = [w["w"].strip(".,").lower() for w in p["words"]]; tk = text.lower().split()
        for i in range(len(ws) - len(tk) + 1):
            if ws[i:i + len(tk)] == tk: return p["words"][i]["s"], (p["words"][i + len(tk)]["s"] if i + len(tk) < len(ws) else p["e"])
    raise ValueError(text)
def shot_specs():
    # r3 (Dan 2026-11-25): "zoom out of the frame a little more, we are too close to the camera, show our full body":
    # the body's FULL two-shot (level stereographic, head to feet), held still on the midpoint of Dan and Ash, extra room above
    # the heads for the giant word; each line a different width so the cuts read
    import reframe as R
    TD, TA, OF = json.load(open("track_dan.json")), json.load(open("track_ash.json")), json.load(open("export_offsets.json"))
    def cm(v): v = np.radians(v); return float(np.degrees(np.arctan2(np.sin(v).mean(), np.cos(v).mean())))
    out = []
    SPLIT = {}      # r7: line 1 is now Dan's panic-attack line (no stick swing) -> one held framing
    _old_split = {0: [40]}          # r3: line 1 (Ash, the stick swinging) = two held framings with a clean cut at 1.33 s, each centred on both
    PIECES_ = []
    for k, s0 in enumerate(SEGS):
        cuts = [0] + SPLIT.get(k, []) + [s0["n"]]
        for j, (q0, q1) in enumerate(zip(cuts[:-1], cuts[1:])): PIECES_.append((k, j, dict(s0, a=round(s0["a"] + q0 / FPS, 4), n=q1 - q0)))
    for k, j, s in PIECES_:
        hu = [2.55, 2.4, 2.55, 2.45][k % 4] + 0      # r7: the +.25 wide bump was for the old Ash line
        sh = dict(mode="dan", clip=s["clip"], a=s["a"], n=s["n"], fov0=0, fov1=0, hu0=hu, hu1=round(hu - .06, 3), head0=.36, head1=.36, ease=(0, 1),
                  proj="stereo", size="FULL", who="pair", hroom=34)
        tg, Yc, Pc, FWc = R.camera_path(s["clip"], "pair"); st = OF[s["clip"]]["start"]
        Ysm = R.gs(Yc, .5); ys = [Ysm[min(int(round((s["a"] + q / FPS + 1) / .01)), len(tg) - 1)] for q in range(s["n"])]; yl = (max(ys) + min(ys)) / 2
        dd = [r[1] for r in TD if r[1] is not None and st + s["a"] <= r[0] <= st + s["a"] + s["n"] / FPS]
        aa = [r[1] for r in TA if r[1] is not None and st + s["a"] <= r[0] <= st + s["a"] + s["n"] / FPS]
        if len(dd) >= 2 and len(aa) >= 2 and abs(((cm(aa) - cm(dd) + 180) % 360) - 180) <= 82:
            md, ma = cm(dd), cm(aa); mid = md + (((ma - md + 180) % 360) - 180) / 2; yl = mid + 360 * round((yl - mid) / 360)
        tops = [R.params(sh, q)[2][2] + hu / 2 for q in range(s["n"])]
        sh["lock"] = [round(float(yl), 3), round(float(max(tops)), 4)]
        if (k, j) == (0, 0): sh["lock"][0] = round(sh["lock"][0] + 6.0, 3)      # r7: centre Dan + Ash on the panic-attack line (pair sat right of centre)
        if False:             # v2h: Dan asked for a natural open - start on him, no empty arcade frame
            na = 14; out.append(dict(mode="fixed", clip=s["clip"], a=s["a"], n=na, yaw0=-30.0, yaw1=-25.0, pitch=6.0, fov0=100, fov1=96, ease=(0, 1)))
            sh.update(a=round(s["a"] + na / FPS, 4), n=s["n"] - na)
        out.append(sh)
    return out
# quick hard-cut inserts over the voice (frames replaced): the plane on "other side of the planet", the real tunnel ride on "through traveling"
def inserts():
    # Temple: line 2 ("you have to stop, and you have to get wet") plays over the storm explainer, timed so STOP. GET WET. lands on his words
    a, b = line_span(2); return [dict(t=round(a, 3), n=int(round((b - a) * FPS)), src=dict(mode="broll", src=os.path.abspath("../gfx/out/storm.mp4"), ss=round(a + 6.63 - (a - 6.0667) - .0, 3) if False else 12.70, grade=""))]
def fname(sh): return HK + "shots/" + hashlib.md5(json.dumps(sh, sort_keys=True).encode()).hexdigest()[:12] + ".mp4"
if STAGE in ("shots", "all"):
    import reframe as R
    SP = shot_specs(); INS = inserts()
    for sh in SP + [dict(i["src"], n=i["n"]) for i in INS]:
        o = fname(sh)
        if not os.path.exists(o):
            (R.render_broll if sh["mode"] == "broll" else R.render_shot)(sh, o + ".tmp.mp4"); os.replace(o + ".tmp.mp4", o); print("shot", sh["mode"], sh["n"], flush=True)
    lst = HK + "shots/list.txt"; open(lst, "w").write("".join(f"file '{fname(sh)}'\n" for sh in SP))
    GRADE = re.search(r'^GRADE = "(.*?)"', open("full_assemble.py").read(), re.M).group(1)
    inp = ["-f", "concat", "-safe", "0", "-i", lst]; fc = "[0:v]null[b0]"; last = "b0"
    for k, i in enumerate(INS):
        inp += ["-i", fname(dict(i["src"], n=i["n"]))]; f0 = int(round(i["t"] * FPS))
        fc += f";[{k + 1}:v]setpts=PTS-STARTPTS+{f0 / FPS:.4f}/TB[i{k}];[{last}][i{k}]overlay=0:0:eof_action=pass[b{k + 1}]"; last = f"b{k + 1}"
    fc += f";[{last}]{GRADE}[v]"
    subprocess.run([FF, "-v", "error", "-y", *inp, "-filter_complex", fc, "-map", "[v]", "-frames:v", str(NH), "-c:v", "libx264", "-preset", "veryfast", "-crf", "12",
                    "-pix_fmt", "yuv420p", HK + "base.mp4"], check=True)
    subprocess.run([FF, "-v", "error", "-y", "-i", HK + "base.mp4", "-vf", "scale=1920:1080:flags=area", "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-pix_fmt", "yuv420p", HK + "base1080.mp4"], check=True)
    json.dump(INS, open(HK + "inserts.json", "w")); print("base ok", flush=True)

# ------------------------------------------------------------------ 2. cut-outs for the giant-word windows (1920x1080 alphas)
if STAGE in ("matte", "all"):
    os.chdir(HK)
    if not os.path.exists("models"): os.symlink(proj.matte_models_dir, "models")
    import matte_tools as MT
    AL = {}
    for L in LINES:
        a, b = line_span(L); k0 = max(int(round((giant_at(L) - .35) * FPS)), int(round(a * FPS))); k1 = int(round(b * FPS))
        # matte only this line's frames: cut the line out of the 1080 base
        sub = f"line{L}.mp4"
        subprocess.run([FF, "-v", "error", "-y", "-i", "base1080.mp4", "-vf", f"select='between(n,{k0},{k1 - 1})',setpts=N/30/TB", "-frames:v", str(k1 - k0),
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-pix_fmt", "yuv420p", sub], check=True)
        na = int(subprocess.run([FF.replace("ffmpeg", "ffprobe"), "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", sub], capture_output=True, text=True).stdout)
        import hashlib; _h = hashlib.md5(open(sub, "rb").read()).hexdigest()[:10]   # r4 (Dan): the cache key is the line's own pixels, never just its number (stale cut-outs from r2 were reused)
        al = MT.biref_alphas(sub, na, 0, step=3, tag=f"hook4_L{L}_{_h}")
        al = list(al) + [al[-1]] * (k1 - k0 - na)          # select can drop the final frame: hold the last matte
        np.save(f"alpha_L{L}.npy", np.stack([(x * 255 + .5).astype(np.uint8) for x in al])); AL[L] = (k0, k1); print("matte line", L, k1 - k0, flush=True)
    json.dump(AL, open("alpha_index.json", "w")); os.chdir(WD)

# ------------------------------------------------------------------ 3. HyperFrames layers (front words + giant words)
if STAGE in ("mg", "all"):
    os.chdir(HK); os.makedirs("mg", exist_ok=True)
    for sub, src in (("fonts", proj.fonts_dir), ("tex", proj.tex_dir)):
        if not os.path.exists(f"mg/{sub}"): shutil.copytree(src, f"mg/{sub}")
    import mg_build as MB
    from html import escape
    from PIL import ImageFont
    # giant word in Archivo Expanded Black (client readability note 2026-11-14), unstretched, two-word phrases stacked
    MB.BASE += ('@font-face{font-family:Arch;src:url(fonts/Archivo.ttf);font-weight:100 900;font-stretch:62% 125%}'
                '.gx{font-family:Arch;font-variation-settings:"wght" 900,"wdth" 125;font-weight:900;letter-spacing:-.01em;white-space:nowrap;text-align:center;left:0;width:1920px;line-height:.9}')
    def _af(size):
        f = ImageFont.truetype("mg/fonts/Archivo.ttf", size); f.set_variation_by_axes([900, 125]); return f
    def glines(word):
        w = word.split(" ")
        if len(w) < 2: return [word]
        i = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:])))); return [" ".join(w[:i]), " ".join(w[i:])]
    def fit(word, width, height, maxF=900):
        Ls = glines(word); f = _af(200); wpx = max(f.getlength(l) - .01 * 200 * (len(l) - 1) for l in Ls); b = f.getbbox("H"); cap = (b[3] - b[1]) / 200; n = len(Ls)
        F = min(maxF, 200 * width / wpx, height / (cap + (n - 1) * .9)); asc, desc = _af(max(int(F), 1)).getmetrics()
        return F, 1.0, (.9 * F - (asc + desc)) / 2 + asc + (n - 1) * .9 * F
    def giant(word, cx, base, width, height, fill, idp, maxF=900):
        F, sy, a = fit(word, width, height, maxF); top = base - a; t = "<br>".join(escape(l) for l in glines(word))
        return (f'<div class="a" id="{idp}w" style="left:{cx-960}px;top:0;width:1920px;height:1080px;transform-origin:960px {base}px">'
                f'<div class="a gx" id="{idp}g1" style="top:{top+16}px;font-size:{F:.1f}px;color:{fill};filter:blur(14px);opacity:.30">{t}</div>'
                f'<div class="a gx ink" id="{idp}g" style="top:{top}px;font-size:{F:.1f}px;color:{MB.W_}">{t}</div>'
                f'<div class="a gx ink" id="{idp}gy" style="--p:0%;clip-path:polygon(0 100%,{MB.WAVE_CLIP},100% 100%);top:{top}px;font-size:{F:.1f}px;color:{fill}">{t}</div></div>'), F
    MB.fit = fit; MB.giant = giant
    spec = []
    units = []
    INS_T = [i["t"] for i in inserts()]
    for pi, p in enumerate(PH):
        L = [w for w in p["words"] if not w["emph"]]; E = [w for w in p["words"] if w["emph"]]
        cont = pi > 0 and not PH[pi - 1]["words"][-1]["w"].rstrip().endswith((".", "!", "?", ","))   # r2: 'is because' continues the sentence -> lowercase
        cap = lambda t, first: (t[0].upper() + t[1:]) if first and not cont else t
        nxt_s = PH[pi + 1]["words"][0]["s"] if pi + 1 < len(PH) else 1e9
        out_t = min([t for t in INS_T if p["e"] - .1 <= t < nxt_s] + [nxt_s, p["e"] + .45 if nxt_s - p["e"] > .6 else nxt_s])   # r2: never linger over the storm insert
        units.append(dict(line=[dict(t=cap(w["w"], i == 0), at=round(max(w["s"] - .04, .02), 3)) for i, w in enumerate(L)],
                          emph=[dict(t=(w["w"][0].upper() + w["w"][1:]).rstrip(".,"), at=round(max(w["s"] - .04, .02), 3)) for w in E], out=round(out_t, 3)))
    spec.append(dict(id="front", type="hookfront", dur=round(NH / FPS, 3), units=units))
    AI = json.load(open("alpha_index.json"))
    for L in LINES:
        a, b = line_span(L); g = GIANT[L]
        # v2d: the word's bottom tucks ~45 px behind the top of his head (highest point in the word window), the rest stays readable above it
        al = np.load(f"alpha_L{L}.npy", mmap_mode="r"); k0, k1 = AI[str(L)]; f0 = max(0, int(round((giant_at(L) - .05) * FPS)) - k0)
        tops = [int(np.argmax((al[f][:, 480:1440] > 128).any(1))) for f in range(f0, len(al), 2) if (al[f][:, 480:1440] > 128).any()]
        top = min(tops) if tops else 380; base = int(min(max(top + 45, 250), 470))
        spec.append(dict(id=f"back{L}", type="hookback", dur=round(b - a, 3), word=g, at=round(giant_at(L) - a - .05, 3), base=base,
                         w=1560 if " " not in g else 1500, h=base - 40, dim=.5))
        print("giant", g, "head top", top, "base", base, flush=True)
    MB.build(spec)
    for s in spec:
        if not os.path.exists(f"mg/{s['id']}.mov"): MB.render(s["id"])
    json.dump(spec, open("mg_spec.json", "w"), indent=0); os.chdir(WD)

# ------------------------------------------------------------------ 4. composite: base -> giant word -> Dan cut-out -> words; then flashes + film
if STAGE in ("comp", "all"):
    W, Hh = 3840, 2160; AL = json.load(open(HK + "alpha_index.json")); ALP = {int(L): np.load(HK + f"alpha_L{L}.npy", mmap_mode="r") for L in AL}
    def rd(path, fmt, w, h, extra=()):
        return subprocess.Popen([FF, "-v", "error", "-i", path, *extra, "-f", "rawvideo", "-pix_fmt", fmt, "-s", f"{w}x{h}", "-"], stdout=subprocess.PIPE, bufsize=10 ** 8)
    base = rd(HK + "base.mp4", "bgr24", W, Hh); front = rd(HK + "mg/front.mov", "bgra", 1920, 1080)
    backs = {}
    for L in LINES:
        a, b = line_span(L); backs[L] = (int(round(a * FPS)), int(round(b * FPS)), rd(HK + f"mg/back{L}.mov", "bgra", 1920, 1080))
    FILM = re.search(r'^FILM = "(.*?)"', open("full_assemble.py").read(), re.M).group(1)
    TEX = proj.tex_dir + "/"
    inputs = ["-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{Hh}", "-r", "30", "-i", "-"]; fc = "[0:v]null[v0]"; last = "v0"
    for k, t in enumerate(H["flashes"]):      # r3 (Dan): "separate clips with a light sun flare transition" - the branded streak, softer, peak on the cut
        inputs += ["-i", os.path.abspath("full/fx/flare_" + ("lr" if k % 2 == 0 else "rl") + ".mov")]
        fc += f";[{k + 1}:v]format=rgba,colorchannelmixer=aa=0.72,setpts=PTS-STARTPTS+{t - 9 / FPS:.4f}/TB[f{k}];[{last}][f{k}]overlay=0:0:eof_action=pass[h{k}]"; last = f"h{k}"
    fc += f";[{last}]{FILM},fade=t=out:st={NH / FPS - .12:.3f}:d=0.12:color=white,format=yuv420p[v]"
    ENC = re.search(r"^ENC = (\[.*?\])\n", open("full_assemble.py").read(), re.M | re.S).group(1); ENC = eval(ENC)
    enc = subprocess.Popen([FF, "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[v]", "-frames:v", str(NH), *ENC, "full/asm/hook.mp4"], stdin=subprocess.PIPE)
    up = lambda x: cv2.resize(x, (W, Hh), interpolation=cv2.INTER_LINEAR)
    for k in range(NH):
        b = np.frombuffer(base.stdout.read(W * Hh * 3), np.uint8).reshape(Hh, W, 3).astype(np.float32); out = b.copy()
        for L, (a0, a1, pr) in backs.items():
            if a0 <= k < a1:
                g = np.frombuffer(pr.stdout.read(1920 * 1080 * 4), np.uint8).reshape(1080, 1920, 4)
                if g[..., 3].any():
                    gu = up(g).astype(np.float32); ga = gu[..., 3:4] / 255; out = out * (1 - ga) + gu[..., :3] * ga
                    k0, k1 = AL[str(L)]
                    if GIANT_BEHIND and k0 <= k < k1:
                        da = up(np.asarray(ALP[L][k - k0], np.float32) / 255)[..., None]; out = out * (1 - da) + b * da     # Dan in front of the word
        # punch-in on each giant word (picture + word + cut-out together; the captions stay still): 1.0 -> 1.07 in 0.22 s, held to the line's end
        t = k / FPS; z = 1.0
        for L in LINES:
            a_, b_ = line_span(L); tg = giant_at(L) - .03
            if tg <= t < b_: x_ = min(1.0, (t - tg) / .22); z = 1 + .07 * (1 - (1 - x_) ** 3)
        if z > 1.0005:
            M_ = np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * Hh * .42]]); out = cv2.warpAffine(out, M_, (W, Hh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        f = np.frombuffer(front.stdout.read(1920 * 1080 * 4), np.uint8).reshape(1080, 1920, 4)
        if f[..., 3].any():
            fu = up(f).astype(np.float32); fa = fu[..., 3:4] / 255; out = out * (1 - fa) + fu[..., :3] * fa
        enc.stdin.write(np.clip(out + .5, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()
    n = int(subprocess.run([FF.replace("ffmpeg", "ffprobe"), "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", "full/asm/hook.mp4"], capture_output=True, text=True).stdout)
    print("hook frames", n, "/", NH); assert n == NH
