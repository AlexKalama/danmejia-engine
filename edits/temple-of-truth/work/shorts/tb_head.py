"""Temple of Truth Shorts builder (Dan + Ash 360 conversation): 9:16 1080x1920 at 30 fps, cut from the APPROVED long-form body
(R7: full/edl.json, full/voice_final.wav, full/words_body.json, full/shots.json). A Short = a list of body-time ranges.
- voice: slices of the approved long-form body voice, every edge snapped into an energy dip, 30 ms crossfades
- picture: every long-form shot re-framed vertically from the 5.7K 360 export: the pair side by side (both whole, never a half
  face), two sizes alternating so every cut changes size, the solo truths as a centred follow on Dan, iPhone B-roll as a 9:16 crop,
  the explainers as full-screen portrait cards (gfx/out/<name>_p.mp4) on their long-form words
- captions: the civilian dynamic style (YU-Helvetica white + BodoniH / Bodoni 72 yellow), centred on x 540, max 690 px, low
- giant Archivo word behind both heads, one DAN SOUNDTRAX bed through the outro, tamed SFX, level 4.2 / 14M encode
usage: tb.py <N> edl,voice,shots,render,caps,giant,mix,asm   (or all)"""
import sys, os, json, re, subprocess, hashlib, math, wave
WD = os.environ.get("DAN_WORK") or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(WD); sys.path.insert(0, WD); sys.path.insert(0, WD + "/shorts")
import numpy as np, cv2
import reframe as R
from tdefs import SHORTS
from vgeo import pair_geo, hu_for, half_angle, cd
FF = "/Users/aktorking/.local/bin/ffmpeg"; FP = FF.replace("ffmpeg", "ffprobe"); FPS = 30.0; SR = 48000; W, H = 1080, 1920
# Dan 2026-11-22: everything truly centred on x 540 with an even 192 px margin (x 192-888); nothing above y 288 (platform UI)
SAFE_X0, SAFE_X1, SAFE_TOP, SAFE_GFX_BOTTOM = 192, 888, 288, 1248; CX = 540
FONTS = "/Users/aktorking/Downloads/danmejia-engine/library/fonts"; MUS = "/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SOUNDTRAX/"
OUTRO = "/Users/aktorking/Documents/DAN FREE MIND HUB/DAN ESSENTIALS/SHORTS OUTRO FOOTAGE.mov"
GFX = os.path.abspath(WD + "/../gfx/out")
N = sys.argv[1]; ST = sys.argv[2].split(","); ALL = "all" in ST; D = SHORTS[N]; O = f"shorts/s{N}/"; os.makedirs(O, exist_ok=True)
def want(s): return ALL or s in ST
def frames(p): return int(subprocess.run([FP, "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
LFS = json.load(open("full/edl.json"))["segs"]; LSH = json.load(open("full/shots.json")); BW_ = json.load(open("full/words_body.json"))
SOLO = {"01", "02", "03", "04"}
def lf_seg(t):
    for s in LFS:
        if s["t0"] <= t < s["t0"] + s["n"] / FPS: return s
def rd(p, ch=2, ss=None, t=None):
    a = [FF, "-v", "error"] + (["-ss", f"{ss:.3f}"] if ss is not None else []) + (["-t", f"{t:.3f}"] if t is not None else []) + ["-i", p, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"]
    y = np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32); return y.reshape(-1, ch).copy() if ch > 1 else y.copy()

# ------------------------------------------------------------------ 1. EDL: body ranges, edges in energy dips, whole frames
_V = None
def body_voice():
    global _V
    if _V is None: _V = rd("full/voice_final.wav", 1)
    return _V
def env10():
    v = body_voice(); h = SR // 100; n = len(v) // h
    return 20 * np.log10(np.sqrt((v[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)
def snap_edges(a, b):
    """a: last quiet 10 ms frame before the first word (within 0.4 s); b: first quiet run (>= 60 ms) after the last word (within 0.5 s)"""
    e = env10(); sp = np.percentile(e[int(a * 100):int(b * 100)], 85); thr = min(sp - 30, -48)
    i = int(round(a * 100)); lo = max(0, i - 40)
    q = [k for k in range(lo, i + 3) if e[k] < thr]
    a2 = (max(q) / 100 + .005) if q else (lo + int(np.argmin(e[lo:i + 3]))) / 100
    j = int(round(b * 100)); hi = min(len(e) - 6, j + 50); b2 = None
    for k in range(j - 2, hi):
        if (e[k:k + 6] < thr).all(): b2 = k / 100 + .06; break
    if b2 is None: b2 = (j + int(np.argmin(e[j:hi]))) / 100
    return a2, b2, thr
if want("edl"):
    segs = []; T = 0.0
    for a0, b0 in D["ranges"]:
        a, b, thr = snap_edges(a0, b0)
        n = int(round((b - a) * FPS)); b = a + n / FPS
        txt = " ".join(w["w"] for w in BW_ if a <= (w["s"] + w["e"]) / 2 < b)
        segs.append(dict(a=round(a, 4), b=round(b, 4), n=n, t0=round(T, 4), text=txt, thr=round(float(thr), 1))); T += n / FPS
    json.dump(dict(segs=segs, dur=T), open(O + "edl.json", "w"), indent=1)
    print("edl", len(segs), "ranges", round(T, 2), "s  + outro 3.73 =", round(T + 3.733, 2))
    for s in segs: print(f"  {s['t0']:6.2f} body {s['a']:8.2f}-{s['b']:8.2f} | {s['text'][:150]} ... {s['text'][-80:]}")
    assert 60 <= T + 3.733 <= 90, "Short must run 60-90 s with the outro"
E = json.load(open(O + "edl.json")); SEGS = E["segs"]; DUR = E["dur"]; NB = sum(s["n"] for s in SEGS)
def tl(tb):
    """body time -> this Short's time (None when the body time is not in the Short)"""
    for s in SEGS:
        if s["a"] - 1e-6 <= tb < s["b"] + 1e-6: return s["t0"] + tb - s["a"]
def words_short():
    out = []
    for s in SEGS:
        for w in BW_:
            m = (w["s"] + w["e"]) / 2
            if s["a"] <= m < s["b"]: out.append(dict(w=w["w"], s=round(s["t0"] + max(w["s"], s["a"]) - s["a"], 3), e=round(s["t0"] + min(w["e"], s["b"]) - s["a"], 3)))
    return out
def at(phrase, hint=None, end=False):
    """Short time of a phrase (searching the Short's words in order; hint = body time near it)"""
    nz = lambda t: re.sub(r"[^a-z0-9']", "", t.lower()); p = [nz(x) for x in phrase.split() if nz(x)]; Wd = words_short(); best = None
    ht = tl(hint) if hint is not None else None
    for i in range(len(Wd) - len(p) + 1):
        if all(nz(Wd[i + k]["w"]) == p[k] for k in range(len(p))):
            d = abs(Wd[i]["s"] - ht) if ht is not None else i
            if best is None or d < best[0]: best = (d, i)
    assert best, f"'{phrase}' is not inside Short {N}"
    return Wd[best[1] + len(p) - 1]["e"] if end else Wd[best[1]]["s"]

# ------------------------------------------------------------------ 2. voice: the approved long-form voice, sliced
if want("voice"):
    v = body_voice(); Fd = int(.03 * SR); parts = []
    fin, fout = np.sin(np.linspace(0, np.pi / 2, Fd)) ** 2, np.cos(np.linspace(0, np.pi / 2, Fd)) ** 2
    for k, s in enumerate(SEGS):
        n = int(round(s["n"] / FPS * SR)); a = int(round(s["a"] * SR)); y = v[a:a + n].copy()
        if len(y) < n: y = np.pad(y, (0, n - len(y)))
        y[:Fd] *= fin
        if k > 0:                                   # the previous range's tail (in its own silence) crossfades under this head
            pb = int(round(SEGS[k - 1]["b"] * SR)); tail = v[pb:pb + Fd].copy(); y[:Fd] += np.pad(tail, (0, Fd - len(tail))) * fout
        parts.append(y)
    parts[-1][-Fd:] *= fout; vv = np.concatenate(parts)
    w_ = wave.open(O + "voice_raw.wav", "wb"); w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((np.clip(vv, -1, 1) * 32767).astype(np.int16).tobytes()); w_.close()
    subprocess.run([FF, "-v", "error", "-y", "-i", O + "voice_raw.wav", "-af", "loudnorm=I=-19:TP=-3:LRA=9:linear=true", "-ar", str(SR), O + "voice.wav"], check=True)
    print("voice", round(len(vv) / SR, 3), "s")

# ------------------------------------------------------------------ 3. shots: every long-form shot re-framed vertically
GF = {}                                              # portrait explainers placed on their long-form words: name -> (t0 Short, dur, file)
for nm in D.get("gfx", []):
    m = next(x for x in json.load(open("full/mg2/manifest.json")) if x["file"].split(".")[0] == nm)
    t0s = tl(m["t0"]); f_ = f"{GFX}/{nm}_p.mp4"
    assert t0s is not None, f"graphic {nm} starts outside Short {N}"
    seg = next(s for s in SEGS if s["a"] <= m["t0"] < s["b"]); dur = min(m["dur"], s_end := (seg["t0"] + seg["n"] / FPS) - t0s)
    GF[nm] = (round(t0s * FPS) / FPS, round(dur * FPS) / FPS, f_)
def spk_share(clip, ra, rb):
    tx = [w for sg in json.load(open(f"tx2/{clip}.json")) for w in sg["w"]]; sp = json.load(open(f"spk/{clip}.json")); c = {"dan": 0.0, "ash": 0.0}
    for w, s_ in zip(tx, sp):
        if ra <= (w[0] + w[1]) / 2 < rb: c[s_] += w[1] - w[0]
    return c
if want("shots"):
    shots = []
    gwin = None
    if D.get("giant"):
        tg = at(D["giant"][1], D["giant"][2]); gwin = (tg - .5, tg + 2.6)
    def gfx_at(t0, t1): return any(a < t1 and t0 < a + d for a, d, _ in GF.values())
    for s in SEGS:
        cuts = set()
        for L in LSH:                               # long-form shot boundaries inside this range (approved cut points)
            if s["a"] < L["t0"] < s["b"]: cuts.add(L["t0"])
        for a, d, _ in GF.values():                 # the explainers start and end on their words
            for x in (a, a + d):
                xb = s["a"] + x - s["t0"]
                if s["a"] + .1 < xb < s["b"] - .1: cuts.add(xb)
        if gwin:
            for x in gwin:
                xb = s["a"] + x - s["t0"]
                if s["a"] + .4 < xb < s["b"] - .4: cuts.add(xb)
        pts = sorted([s["a"]] + list(cuts) + [s["b"]])
        # pacing: a piece over 6 s is split at a word gap (>= 0.12 s) so the size changes every 3-6 s (same voice, jump cut on a pause)
        out = [pts[0]]
        for x0, x1 in zip(pts, pts[1:]):
            cur = x0
            while x1 - cur > 6.0:
                gaps = [w2["s"] - .04 for w1, w2 in zip(BW_, BW_[1:]) if cur + 3.0 < w2["s"] < min(cur + 6.0, x1 - 2.5) and w2["s"] - w1["e"] >= .12]
                if not gaps: break
                cur = max(gaps, key=lambda g: g - cur if g - cur <= 5.0 else 0); out.append(cur)
            out.append(x1)
        out = sorted(set(round(round((x - s["a"]) * FPS) / FPS + s["a"], 4) for x in out))
        for x0, x1 in zip(out, out[1:]):
            n = int(round((x1 - x0) * FPS))
            if n <= 0: continue
            t0 = s["t0"] + round((x0 - s["a"]) * FPS) / FPS
            L = next((L for L in LSH if L["t0"] <= x0 + .01 < L["t0"] + L["n"] / FPS), None)
            if gfx_at(t0 + .02, t0 + n / FPS - .02):
                nm = next(k for k, (a, d, _) in GF.items() if a <= t0 + .02 < a + d); shots.append(dict(mode="gfx", name=nm, n=n, t0=round(t0, 4))); continue
            if L["mode"] == "broll":
                ss = L["ss"] + (x0 - L["t0"]); shots.append(dict(mode="broll", src=L["src"], ss=round(ss, 3), n=n, t0=round(t0, 4), grade=L.get("grade", ""), sx=.5)); continue
            raw = L["a"] + (L.get("k0", 0)) / FPS + (x0 - L["t0"])          # raw clip time of this frame
            c = L["clip"]
            if L.get("who") == "all" or c in SOLO:                      # Dan's solo selfie truths: smooth centred follow, no synthetic blur
                shots.append(dict(mode="dan", clip=c, a=round(raw, 4), n=n, t0=round(t0, 4), fov0=0, fov1=0, head0=.36, head1=.36, ease=(0, 1), proj="stereo",
                                  who="all", lag=5.0, nb=True, kind="SOLO", hroom=22)); continue
            g = pair_geo(c, raw, raw + n / FPS); sp = spk_share(c, raw, raw + n / FPS)
            under_g = gwin is not None and gwin[0] < t0 + n / FPS and t0 < gwin[1]
            shots.append(dict(mode="dan", clip=c, a=round(raw, 4), n=n, t0=round(t0, 4), fov0=0, fov1=0, head0=.36, head1=.36, ease=(0, 1), proj="stereo", who="pair",
                              kind="G" if under_g else "P", gap10=round(g["gap10"], 1), gap90=round(g["gap90"], 1), mid=round(g["mid"], 2), dan=round(g["dan"], 2),
                              ash=round(g["ash"], 2), spk=max(sp, key=sp.get) if sum(sp.values()) > 0 else None, spkshare=round(max(sp.values()) / max(sum(sp.values()), 1e-6), 2)))
    # sizes: wide W / tight T alternate on every cut between two pair shots; a single on the speaker only when they stand far apart
    prev = None; nsingle = 0
    for sh in shots:
        if sh["mode"] != "dan": prev = None; continue
        if sh["kind"] == "SOLO":
            sz = "SW" if prev != "SW" else "ST"; hu = 2.45 if sz == "SW" else 2.15
            sh.update(size=sz, hu0=hu, hu1=round(hu - .06, 3)); prev = sz; continue
        P_ = pair_geo(sh["clip"], sh["a"], sh["a"] + sh["n"] / FPS)
        if sh["kind"] == "G":
            sz = "G"; half = sh["gap90"] / 2 + 20; hroom = 46; yaw = sh["mid"]
        elif sh["gap10"] >= 56 and sh["spk"] and sh["spkshare"] > .8 and sh["n"] >= 2.5 * FPS and prev != "S":
            sz = "S"; half = 30.0; hroom = 24; yaw = sh[sh["spk"]]; nsingle += 1
        else:
            sz = "W" if prev not in ("W", "G") else "T"; half = sh["gap90"] / 2 + (23 if sz == "W" else 15); hroom = 24 if sz == "W" else 20; yaw = sh["mid"]
        hu = float(np.clip(hu_for(half), 2.05 if sz != "G" else 2.5, 3.3))
        if sz == "S": Pq, Fq = (P_["Pd"], P_["Fd"]) if sh["spk"] == "dan" else (P_["Pa"], P_["Fa"])
        else: Pq, Fq = P_["P"], P_["FW"]
        top = 2 * math.tan(math.radians(float(np.percentile(Pq + 1.05 * Fq, 85)) + hroom) / 2)
        sh.update(size=sz, hu0=round(hu, 3), hu1=round(hu - (.07 if sh["n"] > 3 * FPS else .03), 3), lock=[round(yaw, 2), round(top, 4)], hroom=hroom); prev = sz
    m_ = []                                   # no slivers: a shot under 12 frames joins the one before (same framing continues)
    for sh in shots:
        if m_ and sh["n"] < 12 and sh["mode"] == m_[-1]["mode"] and sh.get("clip") == m_[-1].get("clip"): m_[-1]["n"] += sh["n"]
        else: m_.append(sh)
    shots = m_
    for sh in shots:
        key = {k: v for k, v in sh.items() if k not in ("t0", "file_out", "size", "kind", "gap10", "gap90", "spk", "spkshare", "dan", "ash", "mid")}; key["WH"] = (W, H); key["v"] = 2
        sh["file_out"] = "shorts/shots/" + hashlib.md5(json.dumps(key, sort_keys=True).encode()).hexdigest()[:14] + ".mp4"
    assert sum(s["n"] for s in shots) == NB, (sum(s["n"] for s in shots), NB)
    short_ = [s_ for s_ in shots if s_["n"] < 12]; print("  shots under 12 frames:", [(s_["t0"], s_["n"]) for s_ in short_])
    os.makedirs("shorts/shots", exist_ok=True); json.dump(shots, open(O + "shots.json", "w"), indent=1)
    md = {}
    for s in shots: md[s.get("size", s["mode"])] = md.get(s.get("size", s["mode"]), 0) + s["n"]
    print("shots", len(shots), {k: round(v / FPS, 1) for k, v in md.items()}, "graphics", {k: (round(a, 2), d) for k, (a, d, _) in GF.items()})

if want("render"):
    shots = json.load(open(O + "shots.json"))
    GRADE = re.search(r'^GRADE = "(.*?)"', open("full_assemble.py").read(), re.M).group(1)
    def rb(sh, out):                              # iPhone 4K B-roll: a 9:16 crop of the 16:9 frame (2160 tall -> 1920), its long-form grade kept
        subprocess.run([FF, "-v", "error", "-y", "-ss", f"{sh['ss']:.3f}", "-i", sh["src"], "-vf", f"fps=30,scale=-2:1920:flags=lanczos,crop=1080:1920:(iw-1080)*{sh.get('sx', .5)}:0,setsar=1{sh.get('grade', '')}",
                        "-frames:v", str(sh["n"]), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", out], check=True)
    def rg(sh, out):                              # placeholder under a full-screen explainer (the card itself is laid on top in asm, ungraded)
        subprocess.run([FF, "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r=30", "-frames:v", str(sh["n"]), "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", out], check=True)
    for sh in shots:
        if os.path.exists(sh["file_out"]): continue
        tmp = sh["file_out"].replace(".mp4", ".part.mp4")
        if sh["mode"] == "broll": rb(sh, tmp)
        elif sh["mode"] == "gfx": rg(sh, tmp)
        else: R.render_shot(sh, tmp, W, H)
        os.replace(tmp, sh["file_out"]); print("  shot", sh["t0"], sh["mode"], sh.get("size", ""), flush=True)
    bad = [(s["file_out"], frames(s["file_out"]), s["n"]) for s in shots if frames(s["file_out"]) != s["n"]]
    assert not bad, bad
    open(O + "concat.txt", "w").write("".join(f"file '{os.path.abspath(s['file_out'])}'\n" for s in shots))
    subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", O + "concat.txt", "-vf", GRADE + ",format=yuv420p", "-r", "30",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "13", "-pix_fmt", "yuv420p", O + "base.mp4"], check=True)
    print("base frames", frames(O + "base.mp4"), "/", NB); assert frames(O + "base.mp4") == NB

