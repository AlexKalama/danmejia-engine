"""Shanghai Shorts builder: 9:16 1080x1920 at 30 fps, built from the approved long-form cut.
Everything as the long-form (voice chain, 360 framing with Dan centred, real 360 turns, black/yellow graphics, grade, film,
giant Archivo word behind cut-out Dan) except the captions: the non-monk dynamic style (YU-Helvetica white line +
BodoniH / Bodoni 72 italic yellow emphasis line, measured from Dan's Kite / Da Nang / Bottle Beach Shorts).
usage: sb.py <N> edl,voice,shots,render,faces,gfx,caps,giant,brands,mix,asm   (or all)"""
import sys, os, json, re, subprocess, hashlib, math, wave
WD = os.environ.get("DAN_WORK") or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(WD)   # the masterpiece work folder (this file lives in work/shorts/); sys.path.insert(0, WD); sys.path.insert(0, WD + "/shorts")
import numpy as np, cv2
import vad, edges, reframe as R
from sdefs import SHORTS
FF = "/Users/aktorking/.local/bin/ffmpeg"; FP = FF.replace("ffmpeg", "ffprobe"); FPS = 30.0; SR = 48000; W, H = 1080, 1920
# Social safe box (dan-brand-callouts references/safe-zones.md): nothing in the top 288 px or the right 192 px (TikTok / Reels / Shorts UI);
# text and graphics centre on the safe column (x 64-888, centre 476), graphics stay above y 1248.
SAFE_X0, SAFE_X1, SAFE_TOP, SAFE_GFX_BOTTOM = 64, 888, 288, 1248; CX = (SAFE_X0 + SAFE_X1) // 2
FONTS = "/Users/aktorking/Downloads/danmejia-engine/library/fonts"; MUS = "/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SOUNDTRAX/"
OUTRO = "/Users/aktorking/Downloads/danmejia-engine/edits/book-doc/gfx/out/v_outro_a.mp4"   # Dan 2026-11-27/12-02: the black/yellow house-style Shorts outro (4.0 s, silent); the old SHORTS OUTRO FOOTAGE.mov is retired
N = sys.argv[1]; ST = sys.argv[2].split(","); ALL = "all" in ST; D = SHORTS[N]; O = f"shorts/s{N}/"; os.makedirs(O, exist_ok=True)
def want(s): return ALL or s in ST
LF = json.load(open("full/edl.json"))["segs"]
TXW = {}
def rawwords(c):
    if c not in TXW: TXW[c] = [w for sg in json.load(open(f"tx2/{c}.json")) for w in sg["w"]]
    return TXW[c]
def frames(p): return int(subprocess.run([FP, "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)

# ------------------------------------------------------------------ 1. EDL (reuses the approved long-form segments)
def snap_a(c, t):
    on, prev, ok = edges.onset(c, t); a = on - .15
    return max(a, prev + .015) if ok else on - .008
def snap_b(c, t):
    off, nxt, ok = edges.offset(c, t); b = off + .15
    return max(min(b, nxt - .03), off + .02) if ok else off + .008
if want("edl"):
    segs = []; T = 0.0
    for pc in D["pieces"]:
        _, c, a0, *o = pc; o = o[0] if o else {}
        L = next(s for s in LF if s["kind"] == "say" and s["clip"] == c and abs(s["a"] - a0) < .06)
        a, b = L["a"], L["b"]
        if "a" in o: a = o["a"]
        if "a_word" in o: a = snap_a(c, o["a_word"])
        if "b" in o: b = o["b"]
        if "b_word" in o: b = snap_b(c, o["b_word"])
        # Dan: the only cuts are repeats and long awkward silences. Any quiet run over 0.85 s inside the piece is shortened to ~0.35 s.
        d_, thr_ = edges.env(c); i0_, i1_ = int(a * 100) + 5, int(b * 100) - 5; spans = []; x0_ = a; k_ = i0_
        while k_ < i1_:
            if d_[k_] < thr_:
                j_ = k_
                while j_ < i1_ and d_[j_] < thr_: j_ += 1
                if (j_ - k_) / 100 > D.get("squeeze", .85): spans.append((x0_, k_ / 100 + .18)); x0_ = j_ / 100 - .17
                k_ = j_
            else: k_ += 1
        spans.append((x0_, b))
        for a1, b1 in spans:
            n = int(round((b1 - a1) * FPS)); b1 = a1 + n / FPS
            txt = " ".join(w[2].strip() for w in rawwords(c) if a1 <= (w[0] + w[1]) / 2 < b1)
            segs.append(dict(kind="say", clip=c, a=round(a1, 4), b=round(b1, 4), n=n, t0=round(T, 4), text=txt,
                             gaps=[round(w[0], 3) for w0, w in zip(rawwords(c), rawwords(c)[1:]) if a1 < w[0] < b1 and w[0] - w0[1] > .12]))
            T += n / FPS
    json.dump(dict(segs=segs, dur=T), open(O + "edl.json", "w"), indent=1)
    print("edl", len(segs), "segments", round(T, 2), "s  + outro 4.0 =", round(T + 4.0, 2))
    for s in segs: print(f"  {s['t0']:6.2f} {s['clip']} {s['a']:7.2f}-{s['b']:7.2f} {s['text'][:110]}")
E = json.load(open(O + "edl.json")); SEGS = E["segs"]; DUR = E["dur"]; NB = sum(s["n"] for s in SEGS)
import full_plan as F
F.SEGS = SEGS; F.EDL = E                           # the long-form word anchors (at / tl) now map onto this Short
def at(c, p, hint=-1, end=False):
    i, j = F.find(c, p, hint); Wd = F.words(c); t = Wd[j]["e"] if end else Wd[i]["s"]; x = F.tl(c, t)
    assert x is not None, f"'{p}' is not inside Short {N}"
    return x

# ------------------------------------------------------------------ 2. voice (the long-form chain)
if want("voice"):
    src = {}; parts = []; Fd = int(.03 * SR); prev = None
    fin, fout = np.sin(np.linspace(0, np.pi / 2, Fd)) ** 2, np.cos(np.linspace(0, np.pi / 2, Fd)) ** 2
    for sg in SEGS:
        n = int(round(sg["n"] / FPS * SR)); c = sg["clip"]
        if c not in src: src[c] = vad.load2(c)
        a = int(round(sg["a"] * SR)); y = src[c][a:a + n].copy()
        if len(y) < n: y = np.pad(y, (0, n - len(y)))
        cont = prev is not None and prev["clip"] == c and abs(prev["b"] - sg["a"]) < .004
        if not cont:
            y[:Fd] *= fin
            if prev is not None:
                pc = src[prev["clip"]]; pb = int(round(prev["b"] * SR)); tail = pc[pb:pb + Fd].copy()
                if len(tail) < Fd: tail = np.pad(tail, (0, Fd - len(tail)))
                y[:Fd] += tail * fout
        parts.append(y); prev = sg
    parts[-1][-Fd:] *= fout; v = np.concatenate(parts)
    h = int(.02 * SR); nf = len(v) // h; e = 20 * np.log10(np.sqrt((v[:nf * h].reshape(nf, h) ** 2).mean(1)) + 1e-7)
    fl = np.percentile(e[e > -90], 15); sp = e > fl + 14; phr = []; i = 0
    while i < nf:
        if sp[i]:
            j = i
            while j < nf and (sp[j] or (j + 10 < nf and sp[j:j + 10].any())): j += 1
            phr.append((i, j)); i = j
        else: i += 1
    g = np.full(nf, np.nan)
    for a, b in phr:
        ee = e[a:b][sp[a:b]]; lev = 10 * np.log10(np.mean(10 ** (np.sort(ee)[len(ee) // 3:] / 10)) + 1e-12) if len(ee) else -22
        g[a:b] = np.clip(-22 - lev, -6, 6)
    last = 0.0
    for k in range(nf):
        if np.isnan(g[k]): g[k] = last
        else: last = g[k]
    g = np.convolve(np.pad(g, 3, mode="edge"), np.ones(7) / 7, mode="valid"); v = v * 10 ** (np.interp(np.arange(len(v)), np.arange(nf) * h + h / 2, g) / 20)
    w_ = wave.open(O + "voice_lev.wav", "wb"); w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((np.clip(v, -1, 1) * 32767).astype(np.int16).tobytes()); w_.close()
    subprocess.run([FF, "-v", "error", "-y", "-i", O + "voice_lev.wav", "-af", "agate=mode=downward:threshold=0.012:ratio=1.8:range=0.32:attack=6:release=160:knee=4,"
                    "acompressor=threshold=-24dB:ratio=2.2:attack=12:release=140:makeup=2,loudnorm=I=-19:TP=-3:LRA=7:linear=true", "-ar", str(SR), O + "voice.wav"], check=True)
    print("voice", round(len(v) / SR, 3), "s")

# ------------------------------------------------------------------ 3. shots (vertical virtual camera)
BR = {m["key"]: m for m in json.load(open("../broll/manifest.json"))}
def vf2hf(vf): return 2 * math.degrees(math.atan(math.tan(math.radians(vf / 2)) * W / H))
_TY = json.load(open("full/qa/clip12_tunnel_yaw.json")) if os.path.exists("full/qa/clip12_tunnel_yaw.json") else [[0.0, 0.0]]   # Shanghai tunnel only
def tyaw(a): return float(np.interp(a, [x[0] for x in _TY], [x[1] for x in _TY]))
def tunnel(a, n, t0): return dict(mode="fixed", clip="12", a=a, n=n, t0=t0, yaw0=round(tyaw(a), 1), yaw1=round(tyaw(a + n / FPS), 1), pitch=0.0,
                                  fov0=round(vf2hf(104), 2), fov1=round(vf2hf(96), 2), ease=(0, 1), lift=1.25)
def beat_windows():
    if not os.path.exists(O + "mg/manifest.json"): return []
    return [(m["t0"], m["t0"] + m["dur"]) for m in json.load(open(O + "mg/manifest.json"))]
if want("shots"):
    BW = beat_windows(); shots = []; cnt = [0]
    def in_beat(t0, t1): return any(a < t1 and t0 < b for a, b in BW)
    # vertical (tested on stills): head-to-feet puts the selfie stick and grip across the bottom half, so the Shorts use two level
    # head-and-torso sizes with sky above him; every cut changes size; under a top-band graphic he keeps the wider one
    # Dan 2026-11-18: "you should see the entire me in 70-80 % of the time" - head-to-feet level stereographic (the stick at the
    # bottom is accepted, as in the long-form), alternating two scales so jump cuts read; one closer waist shot in five for rhythm.
    # Under a top-band graphic or the giant word: still the whole body, smaller, with sky above the head (FULLG), so no text meets his face.
    SIZES = [("FULL", 2.62, 13), ("WAIST", 1.92, 31), ("FULL2", 2.40, 13), ("FULL", 2.62, 13), ("WAIST", 1.92, 31), ("FULL2", 2.40, 13), ("FULL", 2.62, 13)]
    GSIZES = [("FULLG", 3.1, 40), ("BEAT", 1.92, 31), ("FULLG", 3.1, 40)]      # both leave sky above the head for the graphic
    if D.get("giant"):
        tgw = at(D["giant"][1], D["giant"][2], D["giant"][3]); BW.append((tgw - .45, tgw + 2.45))
    def dan(c, a, n, t0):
        t1 = t0 + n / FPS
        gw = bool(D.get("giant")) and (tgw - .45) < t1 and t0 < (tgw + 2.45)
        sh = dict(mode="dan", clip=c, a=round(a, 4), n=n, t0=round(t0, 4), fov0=0, fov1=0, head0=.36, head1=.36, ease=(0, 1),
                  proj="stereo", lag=5.0, tight=.35, beat=in_beat(t0, t1), gw=gw)
        if c == "12": sh["lift"] = 1.35
        shots.append(sh)
    def assign_sizes():
        """~75 % of Dan's time head-to-feet: a closer shot only while the closer share is under 25 % (never two in a row, never over 8 s);
        every cut changes size (the two full scales alternate); under a graphic both choices keep sky above the head"""
        D_ = [x for x in shots if x["mode"] == "dan"]; tot = sum(x["n"] for x in D_); close = 0; prev = None; fa = 0
        for x in D_:
            want_close = prev not in ("WAIST", "BEAT") and close + x["n"] <= .25 * tot + 45 and x["n"] <= 8 * FPS and not x.get("gw")   # the giant word: always the full body, sky above
            if x["beat"]: sz, hu, hr = ("FULLG", 3.4, 40) if fa % 2 == 0 else ("FULLG", 3.2, 36)    # under a graphic: always the whole of him, small, face high above the captions
            else: sz, hu, hr = ("WAIST", 1.92, 31) if want_close else (("FULL", 2.62, 13) if fa % 2 == 0 else ("FULL2", 2.40, 13))
            if sz in ("WAIST", "BEAT"): close += x["n"]
            else: fa += 1
            if sz in ("WAIST", "BEAT"): hu = 2.05                   # the closer shot is a waist-up, never a big face low in the frame
            FACE_AT = {"FULL": .19, "FULL2": .21, "FULLG": .54, "WAIST": .28, "BEAT": .56}   # under a graphic his face sits a little lower since graphics start at the safe top (y 288)     # under a graphic: lower, so the graphic keeps its full size     # face pinned (camera angle can't drop it onto the captions)
            x.update(size=sz, hu0=hu, hu1=round(hu - (.08 if x["n"] > 4 * FPS else .03), 3), hroom=hr, face_at=FACE_AT[sz]); x.pop("beat", None); x.pop("gw", None); prev = sz
            if x["clip"] == "12":     # the tunnel car: camera close above him - wide view with his face pinned in the upper third (Dan: "too close, down there")
                hu, fat = ((3.6, .30) if fa % 2 else (3.35, .31)) if sz.startswith("FULL") else (2.7, .34)
                x.update(hu0=hu, hu1=round(hu - .05, 3), face_at=fat)
    for sg in SEGS:
        cuts = [sg["a"]]; last = sg["a"]
        for gp in sg["gaps"]:
            if gp - last >= 4.0 and sg["b"] - gp >= 2.5: cuts.append(gp - .06); last = gp
        cuts.append(sg["b"]); fr = [int(round((x - sg["a"]) * FPS)) for x in cuts]; fr[-1] = sg["n"]
        for k in range(len(fr) - 1):
            if fr[k + 1] > fr[k]: dan(sg["clip"], sg["a"] + fr[k] / FPS, fr[k + 1] - fr[k], sg["t0"] + fr[k] / FPS)
    def cut_at(T):
        for i, sh in enumerate(shots):
            k = int(round((T - sh["t0"]) * FPS))
            if 0 < k < sh["n"]:
                a_ = dict(sh); b_ = dict(sh); nf = sh.get("nf", sh["n"])
                a_["n"] = k; b_["k0"] = sh.get("k0", 0) + k; b_["n"] = sh["n"] - k; b_["t0"] = round(sh["t0"] + k / FPS, 4); a_["nf"] = b_["nf"] = nf
                shots[i:i + 1] = [a_, b_]; return i + 1
            if k == 0: return i
        return len(shots)
    CUT = []
    if D["cuts"] == "tunnel":            # the long-form tunnel plan, mapped onto this Short
        def chain(t, parts):
            out = []
            for d_, s_ in parts: out.append((t, d_, ("tunnel", s_))); t += d_
            return out
        T_ = F.tl
        if T_("12", 72.54) is not None and T_("12", 83.57) is not None:
            CUT += chain(T_("12", 72.54), [(3.7, 20.0), (3.7, 88.0), (T_("12", 83.57) - T_("12", 72.54) - 7.4, 92.0)])
        if T_("12", 98.0) is not None: CUT += [(T_("12", 98.0), 3.2, ("tunnel", 96.5))]
        dark = []                                      # the black car stretches, clipped to every piece of this Short that lies inside them
        for x, y in ((114.54, 117.6), (118.79, 121.59), (142.0, 155.0)):
            for sg in SEGS:
                if sg["clip"] == "12" and sg["a"] < y and sg["b"] > x:
                    a_, b_ = max(x, sg["a"]), min(y, sg["b"]); dark.append((sg["t0"] + a_ - sg["a"], sg["t0"] + b_ - sg["a"]))
        dark.sort(); md = []
        for x_, y_ in dark:                             # dark stretches less than 1.5 s apart become one (no 1-s flash of the black car)
            if md and x_ - md[-1][1] < 1.5: md[-1] = (md[-1][0], max(md[-1][1], y_))
            else: md.append((x_, y_))
        dark = md
        srcs = iter([42.0, 46.0, 182.0, 170.0, 174.0, 186.0, 14.0, 190.0, 50.0])     # measured: the bright light-show stretches (138-154 is dark between sections)
        for a_, b_ in dark:
            k_ = max(1, int(round((b_ - a_) / 3.4)))
            CUT += [(a_ + q * (b_ - a_) / k_, (b_ - a_) / k_, ("tunnel", next(srcs))) for q in range(k_)]
        if T_("12", 183.15) is not None:                    # the closing line: the light show runs to the outro (Dan is dark in the last second)
            last = max(sg["t0"] + sg["n"] / FPS for sg in SEGS); CUT += [(T_("12", 183.15), last - T_("12", 183.15), ("tunnel", 178.0))]
        if T_("12", 84.0) is not None:                      # vertical check: the car is still black for ~6.5 s after 83.6 (long-form wide frame read it)
            CUT += chain(T_("12", 83.60), [(3.3, 162.0), (3.3, 166.0)])
    else:
        for c, ph, hint, off, d_, src in D["cuts"]:
            T_ = F.tl(c, ph) if isinstance(ph, float) else at(c, ph, hint)
            assert T_ is not None, (c, ph)
            if isinstance(d_, tuple):
                end_ = F.tl(*d_)
                if end_ is None: end_ = max(sg["t0"] + sg["n"] / FPS for sg in SEGS if sg["clip"] == d_[0] and sg["a"] < d_[1])
                d_ = end_ - T_
            CUT.append((T_ + off, d_, src))
    CUT.sort(key=lambda x: x[0])
    for T, d_, src in CUT:
        E_ = round((T + d_) * FPS) / FPS; i = cut_at(round(T * FPS) / FPS); j = cut_at(E_); n = sum(s["n"] for s in shots[i:j])
        if n < 12: continue
        T = shots[i]["t0"]
        if src[0] == "broll": new = dict(mode="broll", key=src[1], ss=src[2], n=n, t0=T, sx=src[3] if len(src) > 3 else .5)
        elif src[0] == "tunnel": new = tunnel(src[1], n, T)
        else:
            seg = next(s for s in SEGS if s["t0"] <= T + .01 < s["t0"] + s["n"] / FPS); a_ = round(seg["a"] + (T - seg["t0"]), 4)
            if src[0] == "hold":           # one continuous held view (raw read straight through the audio splices), locked on its subject
                new = dict(mode="fixed", clip=seg["clip"], a=a_, n=n, t0=T, yaw0=src[1], yaw1=src[4], pitch=src[2], fov0=round(vf2hf(src[3]), 2),
                           fov1=round(vf2hf(src[5]), 2), ease=(0, 1), trk=src[6], trk_off=int(round((a_ - src[7]) * FPS)), size="HOLD")
            elif src[0] == "tilt":         # a designed move: (yaw0, yaw1, pitch0, pitch1, vfov) eased over the shot
                new = dict(mode="fixed", clip=seg["clip"], a=a_, n=n, t0=T, yaw0=src[1], yaw1=src[2], pitch=src[3], pitch1=src[4],
                           fov0=round(vf2hf(src[5]), 2), fov1=round(vf2hf(src[5] - 6), 2), ease=(0, 1), size="LOOK")
            elif src[0] == "pov":          # what Dan is looking at (opposite his face), fixed direction
                tg_, Y_, P_, FW_ = R.camera_path(seg["clip"]); i_ = int(np.clip(round((a_ + n / FPS / 2 + 1) / .01), 0, len(tg_) - 1)); yv = float(R.pov_yaw(seg["clip"])[i_])
                new = dict(mode="fixed", clip=seg["clip"], a=a_, n=n, t0=T, yaw0=round(yv, 1), yaw1=round(yv + 3, 1), pitch=src[1],
                           fov0=round(vf2hf(src[2]), 2), fov1=round(vf2hf(src[2] - 5), 2), ease=(0, 1), size="POV")
            else:
                new = dict(mode="fixed", clip=seg["clip"], a=a_, n=n, t0=T, yaw0=src[1], yaw1=src[1] + 3.0, pitch=src[2],
                           fov0=round(vf2hf(src[3]), 2), fov1=round(vf2hf(src[3] - 5), 2), ease=(0, 1), size="LOOK")
            if seg["clip"] == "12": new["lift"] = 1.35
        shots[i:j] = [new]
    assign_sizes()
    m_ = []                                   # no slivers: a shot under 12 frames joins the one before
    for sh in shots:
        if m_ and sh["n"] < 12: m_[-1]["n"] += sh["n"]
        else: m_.append(sh)
    shots = m_
    for sh in shots:
        if sh["mode"] == "broll":
            m = BR[sh["key"]]; sh["src"] = m["file"]; sh["src_fps"] = m["fps"]; lo, hi = m["usable_window_s"]
            sh["ss"] = float(min(max(sh["ss"], lo), max(lo, hi - sh["n"] / FPS - .05)))
        key = {k: v for k, v in sh.items() if k not in ("t0", "file_out", "size")}; key["WH"] = (W, H)
        sh["file_out"] = "shorts/shots/" + hashlib.md5(json.dumps(key, sort_keys=True).encode()).hexdigest()[:14] + ".mp4"
    assert sum(s["n"] for s in shots) == NB, (sum(s["n"] for s in shots), NB)
    os.makedirs("shorts/shots", exist_ok=True); json.dump(shots, open(O + "shots.json", "w"), indent=1)
    md = {}
    for s in shots: md[s.get("size", s["mode"])] = md.get(s.get("size", s["mode"]), 0) + s["n"]
    dt = sum(v for k, v in md.items() if k in ("FULL", "FULL2", "FULLG", "WAIST", "CHEST", "BEAT")); fb = sum(v for k, v in md.items() if k.startswith("FULL"))
    print("shots", len(shots), {k: round(v / FPS, 1) for k, v in md.items()}, "full body share of Dan time", round(100 * fb / max(dt, 1)), "%")

if want("render"):
    shots = json.load(open(O + "shots.json"))
    def rb(sh, out):
        fr = "fps=30" if abs(sh["src_fps"] - 30) < .2 else "framerate=fps=30"
        subprocess.run([FF, "-v", "error", "-y", "-ss", f"{sh['ss']:.3f}", "-i", sh["src"], "-vf", f"{fr},scale=-2:1920:flags=lanczos,crop=1080:1920:(iw-1080)*{sh.get('sx', .5)}:0,setsar=1",
                        "-frames:v", str(sh["n"]), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", out], check=True)
    for sh in shots:
        if os.path.exists(sh["file_out"]): continue
        tmp = sh["file_out"].replace(".mp4", ".part.mp4")
        if sh["mode"] == "broll": rb(sh, tmp)
        else: R.render_shot(sh, tmp, W, H)
        os.replace(tmp, sh["file_out"]); print("  shot", sh["t0"], sh["mode"], sh.get("size", ""), flush=True)
    bad = [(s["file_out"], frames(s["file_out"]), s["n"]) for s in shots if frames(s["file_out"]) != s["n"]]
    assert not bad, bad
    open(O + "concat.txt", "w").write("".join(f"file '{os.path.abspath(s['file_out'])}'\n" for s in shots))
    GRADE = re.search(r'^GRADE = "(.*?)"', open("full_assemble.py").read(), re.M).group(1)
    subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", O + "concat.txt", "-vf", GRADE + ",format=yuv420p", "-r", "30",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "13", "-pix_fmt", "yuv420p", O + "base.mp4"], check=True)
    print("base frames", frames(O + "base.mp4"), "/", NB); assert frames(O + "base.mp4") == NB

# ------------------------------------------------------------------ 3b. faces (text must never sit on his face)
if want("faces"):
    sys.path.insert(0, "/Users/aktorking/Downloads/danmejia-engine/vendor/ai-video-editor/plugins/ai-editor/skills/style-edit/scripts"); import face as FACE
    det = FACE.detector(540, 960); det.setScoreThreshold(.5); FB = {}
    pr = subprocess.Popen([FF, "-v", "error", "-i", O + "base.mp4", "-vf", "scale=540:960", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    k = 0
    while True:
        b = pr.stdout.read(540 * 960 * 3)
        if len(b) < 540 * 960 * 3: break
        if k % 5 == 0:
            _, fs = det.detect(np.frombuffer(b, np.uint8).reshape(960, 540, 3))
            if fs is not None and len(fs):
                f_ = max(fs, key=lambda r: r[2] * r[3]); x, y, w, h = [float(v) * 2 for v in f_[:4]]
                FB[k] = [round(x), round(y - .35 * h), round(w), round(h * 1.55)]      # head box: forehead/cap above, chin below
        k += 1
    json.dump(FB, open(O + "faces.json", "w")); print("faces", len(FB), "of", k // 5 + 1, "sampled frames")
def face_band(t0_, t1_):
    """lowest face bottom and highest face top (1920 space) while [t0_, t1_] is on screen, None when no face"""
    if not os.path.exists(O + "faces.json"): return None
    FB = json.load(open(O + "faces.json")); ks = [int(k) for k in FB if t0_ * FPS - 5 <= int(k) <= t1_ * FPS + 5]
    if not ks: return None
    return min(FB[str(k)][1] for k in ks), max(FB[str(k)][1] + FB[str(k)][3] for k in ks)

# ------------------------------------------------------------------ 4. graphics: the long-form beats, re-timed, cropped into the top band
if want("gfx") and D["beats"]:
    import mg2_build as MG
    MG.ROOT = O + "mg"; os.makedirs(MG.ROOT, exist_ok=True)
    MG.scrim = lambda *a, **k: ""; MG.scrim_js = lambda d: ""      # vertical: the top-band shade in asm replaces the side scrims
    if os.path.exists(MG.ROOT + "/manifest.json"): os.remove(MG.ROOT + "/manifest.json")
    MG.build(D["beats"])
    for nm in D["beats"]:
        if "--keep" in sys.argv and os.path.exists(f"{MG.ROOT}/{nm}.mov"): continue
        if os.path.exists(f"{MG.ROOT}/{nm}.mov"): os.remove(f"{MG.ROOT}/{nm}.mov")
        MG.render(nm)
    man = json.load(open(MG.ROOT + "/manifest.json"))
    for m in man:                                  # crop box: where the graphic ever draws (alpha), sampled over its length
        p = subprocess.run([FF, "-v", "error", "-i", m["file"], "-vf", "fps=4,scale=960:540,format=rgba,alphaextract", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        A = np.frombuffer(p, np.uint8).reshape(-1, 540, 960).max(0) > 200     # solid elements only (the soft scrims stay out of the box)
        ys, xs = np.where(A); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        m["crop"] = [int(x0 * 4) - 24, int(y0 * 4) - 24, int(x1 * 4) + 24, int(y1 * 4) + 24]
        print("beat", m["name"], "t0", m["t0"], "dur", m["dur"], "crop(4K)", m["crop"])
    json.dump(man, open(MG.ROOT + "/manifest.json", "w"), indent=1)

# ------------------------------------------------------------------ 5. dynamic captions (non-monk Shorts spec)
def _dedupe(ws):
    """drop a token that starts on the same instant as the word before it and repeats one of the two previous words
    (a phrase fix like 'this this is the entrance' once left 'this is This the entrance')"""
    import re as _re
    c = lambda t: _re.sub(r"[^a-z]", "", t.lower()); out = []
    for w in ws:
        if out and abs(w["s"] - out[-1]["s"]) < .03 and c(w["w"]) in [c(x["w"]) for x in out[-2:]]: continue
        if out and c(w["w"]) == c(out[-1]["w"]) and w["s"] < out[-1]["e"] - .05: continue     # the same word twice, overlapping in time: one token from each word list
        out.append(w)
    return out
def caption_words():
    """the long-form's corrected caption words where the Short uses long-form audio, the raw transcript elsewhere"""
    LW = json.load(open("full/words_body.json")); out = []
    for sg in SEGS:
        x = sg["a"]
        for L in sorted([s for s in LF if s["kind"] == "say" and s["clip"] == sg["clip"] and s["a"] < sg["b"] and s["b"] > sg["a"]], key=lambda s: s["a"]):
            r0, r1 = max(sg["a"], L["a"]), min(sg["b"], L["b"])
            if r0 > x + .05:   # a stretch the long-form does not use: raw words
                out += [dict(w=w[2].strip(), s=sg["t0"] + w[0] - sg["a"], e=sg["t0"] + w[1] - sg["a"]) for w in rawwords(sg["clip"]) if x <= (w[0] + w[1]) / 2 < r0]
            b0, b1 = L["t0"] + r0 - L["a"], L["t0"] + r1 - L["a"]
            out += [dict(w=w["w"], s=w["s"] - b0 + sg["t0"] + r0 - sg["a"], e=w["e"] - b0 + sg["t0"] + r0 - sg["a"]) for w in LW if b0 <= (w["s"] + w["e"]) / 2 < b1]
            x = r1
        if x < sg["b"] - .05: out += [dict(w=w[2].strip(), s=sg["t0"] + w[0] - sg["a"], e=sg["t0"] + w[1] - sg["a"]) for w in rawwords(sg["clip"]) if x <= (w[0] + w[1]) / 2 < sg["b"]]
    FIX = {"oh we got": "So, we got", "check how date": "checkout date", "checkout day": "checkout date", "a -maps": "Amap", "amaps": "Amap"}
    out.sort(key=lambda w: w["s"]); words = [w for w in out if re.sub(r"[^a-z]", "", w["w"].lower()) not in {"uh", "um"}]
    i = 0; res = []
    while i < len(words):
        two = " ".join(re.sub(r"[^a-z\- ]", "", x["w"].lower()) for x in words[i:i + 3])
        hit = next((k for k in FIX if two.startswith(k)), None)
        if hit:
            n = len(hit.split()); r = FIX[hit].split(); tail = re.sub(r"^[A-Za-z'\-]+", "", words[i + n - 1]["w"])
            for q, t in enumerate(r): res.append(dict(w=t + (tail if q == len(r) - 1 else ""), s=words[i + min(q, n - 1)]["s"], e=words[i + min(q, n - 1)]["e"]))
            i += n
        else: res.append(words[i]); i += 1
    return _dedupe(res)
def units(words):
    """2-5 word units; a unit ends on punctuation, a pause or its emphasis phrase (the yellow second line)"""
    EM = sorted({e.lower() for e in D["emph"]}, key=lambda s: -len(s.split()))
    core = lambda t: re.sub(r"[^a-z0-9\- ]", "", t.lower())
    U = []; cur = []; i = 0
    while i < len(words):
        w = words[i]; hit = None
        for e in EM:
            n = len(e.split()); seq = " ".join(core(x["w"]) for x in words[i:i + n])
            if seq == e: hit = n; break
        if hit:
            if len(cur) > 3: U.append(dict(line=cur, em=[])); cur = []
            U.append(dict(line=cur, em=words[i:i + hit])); cur = []; i += hit; continue
        if cur and (w["s"] - cur[-1]["e"] > .45 or len(cur) >= 4): U.append(dict(line=cur, em=[])); cur = []
        cur.append(w); i += 1
        if re.search(r"[.?!,]$", w["w"]) and len(cur) >= 2: U.append(dict(line=cur, em=[])); cur = []
    if cur: U.append(dict(line=cur, em=[]))
    m = []                                   # a lone word without emphasis joins its neighbour
    for u in U:
        if m and not u["em"] and not m[-1]["em"] and len(u["line"]) == 1 and len(m[-1]["line"]) < 5 and u["line"][0]["s"] - m[-1]["line"][-1]["e"] < .45: m[-1]["line"] += u["line"]
        else: m.append(u)
    return m
def ass_time(t): t = max(t, 0); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
def voice_tx():
    """word timings straight from this Short's own voice (large-v3), cached"""
    if os.path.exists(O + "tx_voice.json"): return json.load(open(O + "tx_voice.json"))
    from faster_whisper import WhisperModel
    subprocess.run([FF, "-v", "error", "-y", "-i", O + "voice.wav", "-ar", "16000", "-ac", "1", O + "_v16.wav"], check=True)
    m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
    segs, _ = m.transcribe(O + "_v16.wav", language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    out = [[round(w.start, 3), round(w.end, 3), w.word.strip()] for s_ in segs for w in s_.words]
    json.dump(out, open(O + "tx_voice.json", "w")); os.remove(O + "_v16.wav"); return out
def timed_words():
    """caption text = the corrected words; timing = this Short's own audio (aligned word to word)"""
    import difflib
    base = caption_words(); tx = voice_tx(); nz = lambda t: re.sub(r"[^a-z0-9]", "", t.lower())
    a = [nz(w["w"]) for w in base]; b = [nz(w[2]) for w in tx]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False); got = [None] * len(base)
    for blk in sm.get_matching_blocks():
        for q in range(blk.size): got[blk.a + q] = (tx[blk.b + q][0], tx[blk.b + q][1])
    i = 0                                         # unmatched runs: 1-2 words (spelling) spread evenly between neighbours; longer runs
    while i < len(base):                          # (the transcription skipped a phrase) keep their measured times from the edit
        if got[i] is not None: i += 1; continue
        j = i
        while j < len(base) and got[j] is None: j += 1
        p = got[i - 1] if i > 0 else None; q_ = got[j] if j < len(base) else None
        if j - i <= 2 and p and q_ and q_[0] - p[1] > .05:
            step = (q_[0] - p[1]) / (j - i)
            for k_ in range(i, j): got[k_] = (p[1] + (k_ - i) * step, p[1] + (k_ - i + 1) * step - .02)
        else:
            for k_ in range(i, j): got[k_] = (base[k_]["s"], base[k_]["e"])
        i = j
    for i, w in enumerate(base): w["s"], w["e"] = got[i]
    print("caption words", len(base), "matched to the voice", sum(1 for blk in sm.get_matching_blocks() for _ in range(blk.size)))
    return base
if want("caps"):
    from PIL import ImageFont
    # v4 (Dan 2026-11-18 night): back to the first S1 sample he called "beautiful letters", with only his notes applied:
    # a touch lighter (no synthetic bold) and tighter, smaller than the 106 px try (it spanned edge to edge), Bodoni-H taller,
    # lines squeezed closer, whole short phrases (max 3 words) appearing on their spoken time (not word by word), one fixed position,
    # effects centred on the measured line width (libass renders ~0.95 x the PIL estimate at these settings).
    WS, WSX, WSP = 88, 94, -5
    YS, YSY, YSP = 138, 112, -8          # Dan: every Bodoni-H the SAME size, always (no per-phrase scaling)
    SAFE = 760                           # social-safe centre column (like / comment buttons, other screens): text never wider
    Y1 = 1215; Y2 = Y1 + 49            # Dan: the lines almost touch (yellow ink starts 4 px under the white baseline)
    Y2B = Y1 + 54; YL2 = Y1 + 62; YSTACK = 97     # Bodoni italic second line / second white line / stacked Bodoni-H line step
    fYU = ImageFont.truetype(f"{FONTS}/YUHelveticaBold.ttf", WS); fBH = ImageFont.truetype(f"{FONTS}/BodoniHBoldItalic.ttf", YS); fB72 = ImageFont.truetype(f"{FONTS}/Bodoni72BookItalic.ttf", 110)
    def w_b72(t): return .97 * (fB72.getlength(t) - 3 * (len(t) - 1))
    def w_white(t): return .95 * (fYU.getlength(t) * WSX / 100 + WSP * (len(t) - 1))
    def w_yel(t): return .97 * (fBH.getlength(t) + YSP * (len(t) - 1))
    words = timed_words()
    INLK = {"shanghai", "china", "alipay", "amap", "amaps", "didi", "uber", "pudong", "bund", "yuan", "dallas", "miami", "google", "maps", "meituan", "chinese", "american", "grab", "yuyuan", "garden", "sightseeing", "tunnel", "oriental", "pearl", "tower", "kfc", "wechat"}
    EM = sorted({e.lower() for e in D["emph"]}, key=lambda s: -len(s.split()))
    core = lambda t: re.sub(r"[^a-z0-9\- ]", "", t.lower())
    U = []; cur = []; i = 0
    while i < len(words):
        w = words[i]; hit = None
        for e_ in EM:
            n_ = len(e_.split()); seq = " ".join(core(x["w"]) for x in words[i:i + n_])
            if seq == e_: hit = n_; break
        if hit:
            if len(cur) > 2 or (cur and w_white(" ".join(x["w"] for x in cur)) > SAFE): U.append(dict(line=cur, em=[])); cur = []
            U.append(dict(line=cur, em=words[i:i + hit])); cur = []; i += hit; continue
        newsent = bool(cur) and w["w"][:1].isupper() and re.sub(r"[^A-Za-z']", "", w["w"]) not in ("I", "I'm", "I'll", "I've", "I'd") \
                  and re.sub(r"[^a-z]", "", w["w"].lower()) not in INLK                  # a capitalised word starts a new sentence: never in the same phrase
        if cur and (newsent or w["s"] - cur[-1]["e"] > .40 or len(cur) >= 4 or w_white(" ".join(x["w"] for x in cur + [w])) > 2 * SAFE - 40): U.append(dict(line=cur, em=[])); cur = []
        cur.append(w); i += 1
        if re.search(r"[.?!]$", w["w"]) or (re.search(r",$", w["w"]) and len(cur) >= 2): U.append(dict(line=cur, em=[])); cur = []
    if cur: U.append(dict(line=cur, em=[]))
    m_ = []                                  # a lone word joins the unit before only inside the same sentence
    for u in U:
        if m_ and not u["em"] and not m_[-1]["em"] and len(u["line"]) == 1 and len(m_[-1]["line"]) < 3 and not re.search(r"[.?!]$", m_[-1]["line"][-1]["w"]) \
           and u["line"][0]["s"] - m_[-1]["line"][-1]["e"] < .40 and w_white(" ".join(x["w"] for x in m_[-1]["line"] + u["line"])) <= 700: m_[-1]["line"] += u["line"]
        else: m_.append(u)
    FN = {"i", "a", "an", "the", "to", "and", "of", "that", "so", "but", "you", "in", "is", "at", "for", "with", "through", "into", "your", "my", "we", "it"}
    for q in range(len(m_) - 1):          # a phrase never ends on a small connecting word: it moves to the start of the next phrase
        u_, v_ = m_[q], m_[q + 1]
        while (not u_["em"]) and len(u_["line"]) > 1 and re.sub(r"[^a-z]", "", u_["line"][-1]["w"].lower()) in FN and not re.search(r"[.?!,]$", u_["line"][-1]["w"]) \
              and len(v_["line"]) < 4 and (v_["line"] + v_["em"])[0]["s"] - u_["line"][-1]["e"] < .45:
            v_["line"].insert(0, u_["line"].pop())
    m_ = [u_ for u_ in m_ if u_["line"] or u_["em"]]
    U = m_; json.dump(U, open(O + "units.json", "w"), indent=0)
    hdr = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           f"Style: W,YU-Helvetica,{WS},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,{WSX},100,{WSP},0,1,0,0,8,0,0,0,1\n"
           f"Style: Y,BodoniH,{YS},&H0000FCFC,&H0000FCFC,&H00000000,&H2E001C1E,-1,-1,0,0,100,{YSY},{YSP},0,1,0,0,8,0,0,0,1\n"
           "Style: B,Bodoni 72,110,&H0000FCFC,&H0000FCFC,&H00000000,&H00000000,0,-1,0,0,100,108,-3,0,1,0,0,8,0,0,0,1\n"
           "Style: D,Arial,20,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1\n\n"
           "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    ev = []
    def T(t): return ass_time(t)
    def ms(x): return int(round(x * 1000))
    def dlg(L, a, b, st, tags, text): ev.append(f"Dialogue: {L},{T(a)},{T(b)},{st},,0,0,0,,{{{tags}}}{text}")
    def rect(x, y, w, h): return f"m {x:.0f} {y:.0f} l {x + w:.0f} {y:.0f} l {x + w:.0f} {y + h:.0f} l {x:.0f} {y + h:.0f} "
    def draw(L, a, b, x0, y0, path, tags): dlg(L, a, b, "D", f"\\an7\\pos({x0:.0f},{y0:.0f})\\bord0\\shad0\\p1{tags}", path + "{\\p0}")
    _r = subprocess.run([FF, "-v", "error", "-i", O + "base.mp4", "-vf", "scale=108:192,format=gray", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    BL = np.frombuffer(_r, np.uint8).reshape(-1, 192, 108)
    def bright(t0_, t1_):
        ks = range(max(int(t0_ * FPS), 0), min(int(t1_ * FPS) + 1, len(BL)), 3)
        vals = [BL[k][119:140, 20:88].astype(np.float32) for k in ks] or [np.zeros((1, 1))]
        return max(float(v.mean()) for v in vals), max(float((v > 190).mean()) for v in vals)
    YEL = "&H00E3FF&"; used = {}; nback = 0
    IN1 = ["rise", "scan", "rise", "blurzoom", "rise", "rise", "scan", "rise", "blurzoom", "rise"]
    IN2 = ["glow", "frame", "typed", "glow", "frame", "glow", "typed"]
    sent_start = True; j = -1
    for k, u in enumerate(U):
        ws = u["line"] + u["em"]; s = ws[0]["s"] - .05; nxt = U[k + 1] if k + 1 < len(U) else None
        e = ((nxt["line"] + nxt["em"])[0]["s"] - .05) if nxt else ws[-1]["e"] + .5
        e = min(e, ws[-1]["e"] + .8); e = max(e, ws[-1]["e"] + .1, s + .3)
        if nxt: e = min(e, (nxt["line"] + nxt["em"])[0]["s"] - .07)      # one phrase at a time: it is gone before the next appears
        D_ = e - s
        l1 = " ".join(x["w"] for x in u["line"]).replace("’", "'"); l2 = " ".join(x["w"] for x in u["em"]).strip(" ,.").replace("’", "'")
        if sent_start: l1 = l1[:1].upper() + l1[1:] if l1 else l1; l2 = l2[:1].upper() + l2[1:] if (l2 and not l1) else l2
        sent_start = bool(re.search(r"[.?!]$", ws[-1]["w"]))
        l1 = re.sub(r"[.,]$", "", l1)
        if u["em"]: j += 1
        out_mark = bool(l2) and j % 4 == 1 and D_ > 1.2
        out_blur = (not out_mark) and k % 3 == 2 and D_ > .8
        bm, bh = bright(s, e)
        if bm > 135 or bh > .22:                 # a soft, low glow behind the words only where the picture is bright
            wmax = min(800, max(w_white(l1) if l1 else 0, w_yel(l2) if l2 else 0))
            dlg(0, s, e, "D", f"\\an7\\pos({CX - wmax / 2 - 20:.0f},{Y1 + 4:.0f})\\bord0\\shad0\\1c&H000000&\\1a&HA8&\\blur40\\fad(160,110)\\p1",
                rect(0, 0, wmax + 40, (150 if l2 else 80)) + "{\\p0}"); nback += 1
        fast = D_ < .7 or (nxt is not None and (nxt["line"] + nxt["em"])[0]["s"] - ws[-1]["e"] < .2)
        if fast: out_mark = out_blur = False                  # fast speech: the phrase just cuts to the next one (no out animation)
        INL = {"shanghai", "china", "alipay", "amap", "didi", "uber", "pudong", "bund", "yuan", "dallas", "miami", "ancestors", "planet", "witchcraft"}
        def inline(t):                                   # Dan's inline keyword: a word in the white line turned yellow
            return " ".join(("{\\c&H00FCFC&}" + x + "{\\c&HFFFFFF&}") if re.sub(r"[^a-z]", "", x.lower()) in INL or re.match(r"^\$?\d", x) else x for x in t.split(" "))
        two = None
        if l1 and not l2 and len(u["line"]) >= 2 and (w_white(l1) > SAFE or (len(u["line"]) >= 4 and w_white(l1) > 560)):     # long plain phrase: two tight lines, same size
            cut_ = len(u["line"]) // 2; two = (" ".join(x["w"] for x in u["line"][:cut_]), re.sub(r"[.,]$", "", " ".join(x["w"] for x in u["line"][cut_:])))
        if two:
            nt = used.get("two", 0); yel2 = nt % 2 == 1          # Dan: the second line often in yellow Bodoni italic, not white every time
            for li, (txt, yy, mul) in enumerate(((two[0], Y1, 1.0), (two[1], YL2, 1.0))):
                st_ = s if li == 0 else max(s, u["line"][len(u["line"]) // 2]["s"] - .05)
                if li == 1 and yel2 and w_b72(txt) <= SAFE:
                    tg = "\\an8"
                    yb_ = Y2B
                    dlg(1, st_, e, "B", f"{tg}\\pos({CX + 2},{yb_ + 3})\\1c&H001412&\\1a&H62&\\blur5\\fad(120,60)", txt)
                    dlg(2, st_, e, "B", f"{tg}\\move({CX},{yb_ + 22},{CX},{yb_},0,260)\\blur14\\t(0,260,\\blur0)\\fad(100,60)", txt)
                    continue
                tg = "\\an8"
                dlg(2, st_, e, "W", f"{tg}\\move({CX},{yy + 12},{CX},{yy},0,200)\\blur6\\t(0,200,\\blur0)\\fad(90,0)", inline(txt))
            used["two"] = nt + 1; used["two_bodoni"] = used.get("two_bodoni", 0) + int(yel2); l1 = ""
        if l1:
            sc = 1.0; w1 = w_white(l1); tag = "\\an8"
            mode = IN1[k % len(IN1)] if D_ > .7 else "rise"; used[mode] = used.get(mode, 0) + 1
            fo = "\\t({},{},\\blur12\\alpha&HFF&)".format(ms(D_ - .24), ms(D_)) if out_blur else ""
            if mode == "blurzoom": ent = f"\\pos({CX},{Y1})\\fscx{WSX * 1.1:.0f}\\fscy110\\blur14\\alpha&HFF&\\t(0,320,0.6,\\fscx{WSX}\\fscy100\\blur0\\alpha&H00&)"
            else: ent = f"\\move({CX},{Y1 + 14},{CX},{Y1},0,220)\\blur6\\t(0,220,\\blur0)\\fad(90,0)"
            clip = ""
            if mode == "scan":                  # sci-fi: smoked box + corner ticks centred on the measured line, wiping in with the words
                x0, x1 = CX - w1 / 2 - 24, CX + w1 / 2 + 24; by0, by1 = Y1 - 8, Y1 + 86
                clip = f"\\clip({x0:.0f},0,{x0:.0f},1920)\\t(0,260,\\clip({x0:.0f},0,{x1:.0f},1920))"
                draw(5, s, min(e, s + .5), x0, by0, rect(0, 0, x1 - x0, by1 - by0), f"\\1c&H1A1A1A&\\1a&H5A&{clip}\\t(280,480,\\1a&HFF&)")
                tk = ""; Lk, th, Wb, Hb = 20, 3, x1 - x0, by1 - by0
                for cx, cy, dx, dy in ((0, 0, 1, 1), (Wb, 0, -1, 1), (0, Hb, 1, -1), (Wb, Hb, -1, -1)):
                    tk += rect(cx if dx > 0 else cx - Lk, cy if dy > 0 else cy - th, Lk, th) + rect(cx if dx > 0 else cx - th, cy if dy > 0 else cy - Lk, th, Lk)
                draw(6, s, min(e, s + .95), x0, by0, tk, f"\\1c&HFFFFFF&\\clip({x0 - 4:.0f},0,{x0 - 4:.0f},1920)\\t(0,260,\\clip({x0 - 4:.0f},0,{x1 + 4:.0f},1920))\\t(780,950,\\1a&HFF&)")
                ent = f"\\pos({CX},{Y1})"
            fd = "" if mode == "blurzoom" else "\\fad(90,0)" if mode == "scan" else ""
            dlg(2, s, e, "W", f"{tag}{ent}{clip}{fd}{fo}", inline(l1))
        if l2:
            sc = 1.0; tag = "\\an8"; y2 = Y2 if l1 else Y1 - 10
            EMST = "Y"
            if w_yel(l2) > SAFE:
                if w_b72(l2) <= SAFE and len(l2.split(" ")) != 2: EMST = "B"            # thinner Bodoni italic, its own fixed size
                elif " " in l2:                                                          # break into two lines, same size (two-word key phrases keep Bodoni-H)
                    ww_ = l2.split(" "); cut_ = min(range(1, len(ww_)), key=lambda c: abs(w_yel(" ".join(ww_[:c])) - w_yel(" ".join(ww_[c:]))))
                    l2 = " ".join(ww_[:cut_]) + "\\N" + " ".join(ww_[cut_:])
                    if max(w_yel(" ".join(ww_[:cut_])), w_yel(" ".join(ww_[cut_:]))) > SAFE: EMST = "B"
                else: EMST = "B"
            used["em_style_" + EMST] = used.get("em_style_" + EMST, 0) + 1
            w2 = max((w_yel if EMST == "Y" else w_b72)(x_) for x_ in l2.split("\\N"))
            t2 = max(u["em"][0]["s"] - .05, s); D2 = e - t2
            mode2 = IN2[j % len(IN2)] if D2 > .5 else "glow"; used["em_" + mode2] = used.get("em_" + mode2, 0) + 1
            stack = "\\N" in l2
            if stack: mode2 = "glow"; out_mark = False                          # stacked Bodoni-H: two tight lines, simple rise
            if EMST == "B" and l1: y2 = Y2B
            hard = "\\4c&H001C1E&\\4a&H2E&\\xshad3\\yshad4"
            mk = "\\t({},{},\\alpha&HFF&)".format(ms(D2 - .12), ms(D2)) if out_mark else ("\\t({},{},\\blur12\\alpha&HFF&)".format(ms(D2 - .24), ms(D2)) if out_blur and D2 > .7 else "")
            x0, x1 = CX - w2 / 2 - 22, CX + w2 / 2 + 22; by0, by1 = y2 + 6, y2 + (YS * YSY / 100 if EMST == "Y" else 120) * (1 + l2.count("\\N")) * 1.0
            if mode2 == "typed":
                td = min(.6, max(.3, .045 * len(l2))); cl = f"\\clip({x0:.0f},0,{x0:.0f},1920)\\t(0,{ms(td)},\\clip({x0:.0f},0,{x1:.0f},1920))"
                dlg(4, t2, e, EMST, f"{tag}\\pos({CX},{y2}){hard}{cl}\\fad(0,60){mk}", l2)
                draw(6, t2, t2 + td + .3, x0 + 16, y2 + 18, rect(0, 0, 4, by1 - by0 - 22),
                     f"\\1c&HFFFFFF&\\move({x0 + 16:.0f},{y2 + 18},{x1 - 16:.0f},{y2 + 18},0,{ms(td)})\\t({ms(td + .08)},{ms(td + .12)},\\1a&HFF&)\\t({ms(td + .2)},{ms(td + .24)},\\1a&H00&)")
            else:
                for li_, ln_ in enumerate(l2.split("\\N")):                      # stacked lines sit 6 px apart (measured ink), not the font's loose line gap
                    yy_ = y2 + li_ * YSTACK; tt_ = t2 + li_ * .08
                    dlg(3, tt_, min(e, tt_ + .4), EMST, f"{tag}\\move({CX},{yy_ + 30},{CX},{yy_},0,260)\\1a&H40&\\blur20\\shad0\\t(0,260,\\blur10\\1a&HFF&)", ln_)
                    dlg(4, tt_, e, EMST, f"{tag}\\move({CX},{yy_ + 30},{CX},{yy_},0,260){hard}\\blur16\\t(0,260,\\blur0)\\fad(100,60){mk}", ln_)
            if mode2 == "frame":
                Wb, Hb, th = x1 - x0, by1 - by0, 3; fr = rect(0, 0, Wb, th) + rect(0, Hb - th, Wb, th) + rect(0, 0, th, Hb) + rect(Wb - th, 0, th, Hb); cx = (x0 + x1) / 2
                draw(5, t2 + .12, e, x0, by0, fr, f"\\1c{YEL}\\clip({cx:.0f},0,{cx:.0f},1920)\\t(0,300,\\clip({x0 - 4:.0f},0,{x1 + 4:.0f},1920))\\blur.6\\fad(0,90){mk}")
            if out_mark:
                a_ = e - .32; cl = f"\\clip({x0:.0f},0,{x0:.0f},1920)\\t(0,180,\\clip({x0:.0f},0,{x1:.0f},1920))"
                draw(7, a_, e, x0, by0 + 4, rect(0, 0, x1 - x0, by1 - by0 - 8), f"\\1c{YEL}{cl}\\t(200,320,\\1a&HFF&)")
                dlg(8, a_, e, EMST, f"{tag}\\pos({CX},{y2})\\1c&H101010&\\bord0\\shad0{cl}\\t(200,320,\\alpha&HFF&)", l2)
    open(O + "caps.ass", "w").write(hdr + "\n".join(ev) + "\n")
    print("caption units", len(U), "emphasis", sum(1 for u in U if u["em"]), "effects", used, "backed", nback)

# ------------------------------------------------------------------ 6. the giant word behind Dan (hook)
if want("giant") and D.get("giant"):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    word, c, ph, hint = D["giant"]; tg = at(c, ph, hint) - .03
    sent_end = next((sg["t0"] + sg["n"] / FPS for sg in SEGS if sg["t0"] <= tg < sg["t0"] + sg["n"] / FPS), tg + 2.0)
    k0, k1 = int(round((tg - .35) * FPS)), min(int(round(min(tg + 2.4, sent_end + .2) * FPS)), NB)
    nxt = [int(round(s_["t0"] * FPS)) for s_ in json.load(open(O + "shots.json")) if s_["mode"] != "dan" and s_["t0"] * FPS > k0 + 6]
    if nxt: k1 = min(k1, min(nxt))                     # never runs into a cutaway
    sub = O + "giant_src.mp4"
    subprocess.run([FF, "-v", "error", "-y", "-i", O + "base.mp4", "-vf", f"select='between(n,{k0},{k1 - 1})',setpts=N/30/TB", "-frames:v", str(k1 - k0),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-pix_fmt", "yuv420p", sub], check=True)
    shots = json.load(open(O + "shots.json")); on_dan = all(s["mode"] == "dan" for s in shots if s["t0"] < k1 / FPS and s["t0"] + s["n"] / FPS > k0 / FPS)
    ALP = None
    if on_dan:
        os.chdir("/Users/aktorking/Downloads/danmejia-engine/edits/lumpi-river"); sys.path.insert(0, "/Users/aktorking/Downloads/danmejia-engine/tools/cinematic")
        import matte_tools as MT
        MT.W, MT.H = W, H
        na = int(subprocess.run([FP, "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", os.path.join(WD, sub)], capture_output=True, text=True).stdout) - 1
        al = MT.biref_alphas(os.path.join(WD, sub), na, 0, step=3, tag=f"short{N}_giant_{k0}_{k1}"); os.chdir(WD)
        al = list(al) + [al[-1]] * (k1 - k0 - na)          # select can drop the final frame: hold the last matte
        ALP = [(np.clip(x, 0, 1) * 255 + .5).astype(np.uint8) if x is not None else None for x in al]
    # the word: Archivo Expanded Black, yellow print, white-to-yellow wipe, glow; two words stacked
    fa = lambda s_: (lambda f: (f.set_variation_by_axes([900, 125]), f)[1])(ImageFont.truetype(f"{FONTS}/Archivo.ttf", s_))
    lines = word.split(" ") if (" " in word and len(word) > 9) else [word]
    F0 = 400; wmax = max(fa(F0).getlength(l) for l in lines); FS = int(min(F0 * 760 / wmax, 300)); f = fa(FS); asc, desc = f.getmetrics(); LH = int(FS * .9)     # Dan: a clear margin either side (~800 px)
    blockH = LH * (len(lines) - 1) + asc
    if ALP is not None:
        tops = [int(np.argmax((a[:, 300:780] > 128).any(1))) for a in ALP[int(.35 * FPS):] if a is not None and (a[:, 300:780] > 128).any()]
        head = min(tops) if tops else 300
    else: head = 760
    base_y = int(min(max(head + 70, blockH + SAFE_TOP + 10), 1000))    # the word's bottom tucks behind the top of his head; its top stays under the safe top
    ink = cv2.resize(cv2.imread("/Users/aktorking/Downloads/danmejia-engine/edits/lumpi-river/mg/tex/ink.png", cv2.IMREAD_GRAYSCALE), (W, H)).astype(np.float32) / 255
    def word_img(col):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = base_y - blockH
        for q, l in enumerate(lines):
            lw = f.getlength(l); d.text((CX - lw / 2, y + q * LH), l, font=f, fill=col + (255,))
        return np.asarray(im).astype(np.float32) / 255
    WY = word_img((255, 227, 0)); WW = word_img((255, 255, 255)); GL = cv2.GaussianBlur(WY[..., 3], (0, 0), 18)
    inkm = np.clip(.55 + .45 * ink, 0, 1)
    rd = subprocess.Popen([FF, "-v", "error", "-i", sub, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "medium",
                            "-crf", "12", "-pix_fmt", "yuv420p", O + "giant.mp4"], stdin=subprocess.PIPE)
    ys_ = np.arange(H, dtype=np.float32)[:, None]; top_w = base_y - blockH; bot_w = base_y + desc
    for k in range(k1 - k0):
        raw_ = rd.stdout.read(W * H * 3)
        if len(raw_) == W * H * 3: b = np.frombuffer(raw_, np.uint8).reshape(H, W, 3).astype(np.float32)      # select can drop the final frame: hold the last one
        t = (k0 + k) / FPS - tg
        out = b.copy()
        if t > -.02:
            u = min(1.0, max(t, 0) / .34); sc = .86 + .14 * (1 - (1 - u) ** 3) + .025 * math.sin(min(u, 1) * math.pi) ; blur = 12 * (1 - u)
            fade = min(1.0, max(0.0, (k1 / FPS - (k0 + k) / FPS) / .25)) * min(1.0, max(t, 0) / .12)
            wp = min(1.0, max(0.0, (t - .08) / .42)); edge = bot_w - wp * (bot_w - top_w + 40)          # yellow wipes up over the white
            M = np.float32([[sc, 0, (1 - sc) * W / 2], [0, sc, (1 - sc) * base_y]])
            wy = cv2.warpAffine(WY, M, (W, H)); ww = cv2.warpAffine(WW, M, (W, H)); gl = cv2.warpAffine(GL, M, (W, H))
            if blur > .5: wy = cv2.GaussianBlur(wy, (0, 0), blur); ww = cv2.GaussianBlur(ww, (0, 0), blur)
            mix = np.clip((ys_ - edge) / 18 + .5, 0, 1)[..., None]; col = wy[..., :3] * mix + ww[..., :3] * (1 - mix)
            a = np.maximum(wy[..., 3], ww[..., 3]) * inkm * fade
            out = out * (1 - (.32 * gl * fade)[..., None]) + np.array([0, 227, 255], np.float32) * (.32 * gl * fade)[..., None]
            out = out * (1 - a[..., None]) + col[..., ::-1] * 255 * a[..., None]
            if ALP is not None and k < len(ALP) and ALP[k] is not None:
                da = ALP[k].astype(np.float32)[..., None] / 255; out = out * (1 - da) + b * da
            z = 1 + .06 * (1 - (1 - min(1.0, max(t, 0) / .22)) ** 3)        # the punch-in on the word (picture, word and cut-out together)
            Mz = np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H * .4]]); out = cv2.warpAffine(out, Mz, (W, H), borderMode=cv2.BORDER_REFLECT)
        enc.stdin.write(np.clip(out + .5, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait(); rd.kill()
    json.dump(dict(k0=k0, k1=k1, tg=round(tg, 3), word=word, base_y=base_y, matte=ALP is not None), open(O + "giant.json", "w"))
    print("giant", word, "frames", k0, k1, "matte", ALP is not None, "base_y", base_y)

# ------------------------------------------------------------------ 6b. brand callouts (skill dan-brand-callouts): a subtle logo chip when Dan names a brand
BRK = "/Users/aktorking/Downloads/danmejia-engine/.claude/skills/dan-brand-callouts/scripts"
if want("brands") and D.get("brands", True):
    import shutil
    busy = []                                    # never on top of a graphic, the giant word or a B-roll card: those already carry the moment
    if os.path.exists(O + "mg/manifest.json"): busy += [[m["t0"] - .3, m["t0"] + m["dur"] + .3] for m in json.load(open(O + "mg/manifest.json"))]
    if os.path.exists(O + "giant.json"): g_ = json.load(open(O + "giant.json")); busy.append([g_["k0"] / FPS, g_["k1"] / FPS + .3])
    busy += [[s_["t0"], s_["t0"] + s_["n"] / FPS] for s_ in json.load(open(O + "shots.json")) if s_["mode"] == "broll"]
    json.dump(busy, open(O + "brands_busy.json", "w"))
    subprocess.run([sys.executable, BRK + "/find_mentions.py", O + "units.json", O + "brands_cues.json", "--max", "4", "--busy", O + "brands_busy.json",
                    "--dur", f"{NB / FPS:.3f}"], check=True)
    names_ = sorted({b for c in json.load(open(O + "brands_cues.json")) for b in c["brands"]})
    if names_: subprocess.run([sys.executable, BRK + "/brand_logo.py", "get", *names_], check=True)
    if os.path.isdir(O + "brands"): shutil.rmtree(O + "brands")
    subprocess.run([sys.executable, BRK + "/callout.py", "build", O + "brands_cues.json", O + "brands", "--faces", O + "faces.json", "--render", "--stills"], check=True)

# ------------------------------------------------------------------ 7. sound: voice + one track through the outro + varied dark SFX
PATHS = json.load(open("/Users/aktorking/Downloads/danmejia-engine/tools/cinematic/sfx_paths.json"))
def sfx(prefix): return next(v for k, v in PATHS.items() if k.startswith(prefix))
def rd(p, ch=2, ss=None, t=None):
    a = [FF, "-v", "error"] + (["-ss", f"{ss:.3f}"] if ss is not None else []) + (["-t", f"{t:.3f}"] if t is not None else []) + ["-i", p, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"]
    y = np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32); return y.reshape(-1, ch).copy() if ch > 1 else y.copy()
def wr(p, y):
    y = np.clip(y, -1, 1); w_ = wave.open(p, "wb"); w_.setnchannels(2); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((y * 32767).astype(np.int16).tobytes()); w_.close()
def lufs_norm(y, I, tag):
    wr(O + f"_{tag}_i.wav", y); subprocess.run([FF, "-v", "error", "-y", "-i", O + f"_{tag}_i.wav", "-af", f"loudnorm=I={I}:TP=-6:LRA=11:linear=true", "-ar", str(SR), O + f"_{tag}_o.wav"], check=True)
    o = rd(O + f"_{tag}_o.wav"); os.remove(O + f"_{tag}_i.wav"); os.remove(O + f"_{tag}_o.wav")
    return o[:len(y)] if len(o) >= len(y) else np.pad(o, ((0, len(y) - len(o)), (0, 0)))
OUTD = 4.0
OUTRO_HITS = [(0.05, "whoosh 4 Low", -6.0), (1.75, "HUD Screen - 01", -6.0), (2.55, "Flare two", -8.0)]   # v_outro.py OUTRO_SFX["a"] (the outro is silent)
if want("mix"):
    sys.path.insert(0, "/Users/aktorking/Downloads/danmejia-engine/tools/cinematic"); import sfx_tame
    TOT = NB / FPS + OUTD; NS = int(round(TOT * SR)); M = np.zeros((NS, 2), np.float32)
    def put(y, t, g=1.0):
        i0 = int(round(t * SR)); y = y if y.ndim == 2 else np.repeat(y[:, None], 2, 1); n = min(len(y), NS - i0)
        if n > 0 and i0 >= 0: M[i0:i0 + n] += y[:n] * g
    v = rd(O + "voice.wav", 1); put(v, 0.0)
    trk, ss = D["music"]; mu = rd(MUS + trk, 2, ss)
    while len(mu) < NS: mu = np.concatenate([mu, rd(MUS + trk, 2, 20.0)])
    mu = lufs_norm(mu[:NS], -26.5, "mu")                       # ~7.5 dB under the voice (Shorts)
    env = np.ones(NS); k = int(.35 * SR); env[:k] = np.linspace(0, 1, k) ** 2
    o0 = int(round(NB / FPS * SR)); env[o0:] = np.cos(np.linspace(0, np.pi / 2, NS - o0)) ** 2 * .9 + .1 * np.linspace(1, 0, NS - o0)   # eases out over the outro
    put(mu * env[:, None], 0.0)
    # SFX: varied, dark, tamed; never the same twice in a row; one per visual event
    shots = json.load(open(O + "shots.json")); ev = []
    pal_cut = ["Whoosh low slow", "5_Classical_Whoosh", "whoosh 4 Low", "Reverse riser 01", "swoosh-riser"]
    pal_gfx = ["HUD Screen - 01", "HUD Screen - 02", "HUD Screen - 03", "Soft Glitchy Hiss 02"]
    pal_glitch = ["glitch 01", "glitch 03", "glitch 05", "CINEMATIC GLITCH (29)", "sound_garage-glitch-fx-transitions-5"]
    ci = gi = xi = 0
    for s in shots:
        if s["mode"] in ("fixed", "broll") and s["t0"] > .5:
            if ci % 2 == 0: ev.append((s["t0"] - .25, pal_cut[(ci // 2) % len(pal_cut)], -2.0))
            else: ev.append((s["t0"] - .05, pal_glitch[xi % len(pal_glitch)], -4.0)); xi += 1
            ci += 1
    if os.path.exists(O + "mg/manifest.json"):
        for m in json.load(open(O + "mg/manifest.json")): ev.append((m["t0"] + .05, pal_gfx[gi % len(pal_gfx)], -3.0)); gi += 1
    if os.path.exists(O + "giant.json"):
        g = json.load(open(O + "giant.json")); ev.append((g["tg"] - 1.1, "Riser Dark", -3.0)); ev.append((g["tg"] - .02, "Cinematic Sub Drop - 03", -1.0))
    ev.append((.0, "Flare two", -4.0))
    U_ = json.load(open(O + "units.json")); keys = [u["em"][0]["s"] for u in U_ if u["em"]]
    imp = ["Cinematic Sub Drop - 01", "Cinematic Sub Drop - 04", "Cinematic Sub Drop - 02", "Cinematic Sub Drop - 05"]
    taken = [t for t, _, _ in ev]; q = 0
    for t in keys[2::4]:                                   # every fourth emphasis line gets a felt low hit (never near another effect)
        if all(abs(t - x) > 2.5 for x in taken) and q < 4: ev.append((t - .02, imp[q % 4], -6.0)); taken.append(t); q += 1
    js = [s_["t0"] for a_, s_ in zip(shots, shots[1:]) if a_["mode"] == "dan" and s_["mode"] == "dan"]
    for t in js[1::3]:
        if all(abs(t - x) > 2.0 for x in taken) and len(ev) < 15: ev.append((t - .04, pal_glitch[xi % len(pal_glitch)], -8.0)); taken.append(t); xi += 1
    if os.path.exists(O + "brands/manifest.json"):           # one quiet HUD select per brand chip, alternating so it never repeats
        CAT_ = {r["name"]: r["path"] for r in json.load(open("/Users/aktorking/Downloads/danmejia-engine/library/sfx_dan/catalog.json"))}
        for q_, m in enumerate(json.load(open(O + "brands/manifest.json"))):
            nm_ = ["Select - 02", "Select - 01", "Select - 03"][q_ % 3]
            if nm_ in CAT_: PATHS.setdefault(nm_, CAT_[nm_]); ev.append((m["t"] + .06, nm_, -7.0))
    ev = sorted(ev)[:16] + [(NB / FPS + t_, n_, g_) for t_, n_, g_ in OUTRO_HITS]
    for t, name, gdb in ev:
        y = sfx_tame.tame(rd(sfx(name), 2), SR) if True else None
        pk = int(np.argmax(np.abs(y).sum(1))) / SR if "Riser" in name or "riser" in name else 0.0
        put(y, max(t - pk if "Riser" in name else t, 0), 10 ** (gdb / 20))
    wr(O + "mix_raw.wav", M)
    subprocess.run([FF, "-v", "error", "-y", "-i", O + "mix_raw.wav", "-af", "loudnorm=I=-15:TP=-1.5:LRA=9:linear=true,alimiter=limit=0.84:level=false", "-ar", str(SR), "-c:a", "pcm_s16le", O + "mix.wav"], check=True)
    print("mix", round(TOT, 2), "s;", len(ev), "SFX:", ", ".join(f"{t:.1f} {n[:18]}" for t, n, _ in ev))

# ------------------------------------------------------------------ 8. assemble: base (+giant) -> graphics -> captions -> film -> outro -> mix
if want("asm"):
    FILM = re.search(r'^FILM = "(.*?)"', open("full_assemble.py").read(), re.M).group(1)
    sh_ = np.zeros((900, W, 4), np.uint8); sh_[..., 3] = (np.clip(1 - np.arange(900) / 900, 0, 1) ** 1.6 * 150).astype(np.uint8)[:, None]
    cv2.imwrite(O + "shade.png", sh_)                  # top-band shade under a graphic (legible over bright sky)
    ins = ["-i", O + "base.mp4"]; fc = "[0:v]setpts=PTS-STARTPTS[b0]"; last = "b0"; idx = 1
    if os.path.exists(O + "giant.json"):
        g = json.load(open(O + "giant.json")); ins += ["-i", O + "giant.mp4"]
        fc += f";[{idx}:v]setpts=PTS-STARTPTS+{g['k0'] / FPS:.4f}/TB[gw];[{last}][gw]overlay=0:0:eof_action=pass[b{idx}]"; last = f"b{idx}"; idx += 1
    if os.path.exists(O + "mg/manifest.json"):
        for m in json.load(open(O + "mg/manifest.json")):
            x0, y0, x1, y1 = m["crop"]; x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, 3840), min(y1, 2160); cw, ch = x1 - x0, y1 - y0
            room = SAFE_GFX_BOTTOM - SAFE_TOP; fbd = face_band(m["t0"], m["t0"] + m["dur"])
            if fbd: room = max(380, min(room, fbd[0] - 30 - SAFE_TOP))     # the whole graphic stays above his head, below the top UI band, and big enough to read
            s_ = min((SAFE_X1 - SAFE_X0) / cw, room / ch); ow, oh = int(cw * s_) // 2 * 2, int(ch * s_) // 2 * 2
            ox = SAFE_X0 + (SAFE_X1 - SAFE_X0 - ow) // 2; oy = SAFE_TOP + max(0, (room - oh) // 2)      # never in the top 288 px or the right button column
            print("  graphic", m["name"], "box y", oy, oy + oh, "face top", fbd[0] if fbd else None)
            t0_, t1_ = m["t0"], m["t0"] + m["dur"]
            ins += ["-loop", "1", "-framerate", "30", "-t", f"{m['dur']:.3f}", "-i", O + "shade.png"]
            fc += (f";[{idx}:v]format=rgba,fade=t=in:st=0:d=0.3:alpha=1,fade=t=out:st={m["dur"] - .35:.3f}:d=0.35:alpha=1,setpts=PTS-STARTPTS+{t0_:.4f}/TB[sh{idx}]"
                   f";[{last}][sh{idx}]overlay=0:0:eof_action=pass[b{idx}]"); last = f"b{idx}"; idx += 1
            ins += ["-i", m["file"]]
            fc += (f";[{idx}:v]format=rgba,crop={cw}:{ch}:{x0}:{y0},scale={ow}:{oh}:flags=lanczos,setpts=PTS-STARTPTS+{m['t0']:.4f}/TB[m{idx}]"
                   f";[{last}][m{idx}]overlay={ox}:{oy}:eof_action=pass[b{idx}]"); last = f"b{idx}"; idx += 1
    if os.path.exists(O + "brands/manifest.json"):
        for m in json.load(open(O + "brands/manifest.json")):
            if not os.path.exists(m["file"]): continue
            ins += ["-i", m["file"]]
            fc += f";[{idx}:v]format=rgba,setpts=PTS-STARTPTS+{m['t']:.4f}/TB[bc{idx}];[{last}][bc{idx}]overlay=0:0:eof_action=pass[b{idx}]"; last = f"b{idx}"; idx += 1
    fc += f";[{last}]subtitles={O}caps.ass:fontsdir={FONTS},{FILM},format=yuv420p[body]"
    ins += ["-i", OUTRO]; fc += f";[{idx}:v]fps=30,scale=1080:1920,setsar=1,format=yuv420p[ou];[body][ou]concat=n=2:v=1:a=0[v]"; idx += 1
    ins += ["-i", O + "mix.wav"]
    nT = NB + int(round(OUTD * FPS)); out = f"shorts/S{N} - {D['title']}.mp4"
    subprocess.run([FF, "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[v]", "-map", f"{idx}:a", "-frames:v", str(nT),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-level:v", "4.2", "-maxrate", "14M", "-bufsize", "28M", "-g", "60",
                    "-pix_fmt", "yuv420p", "-af", "apad", "-shortest", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True)
    print("short", out, "frames", frames(out), "/", nT, "dur", round(nT / FPS, 2))
