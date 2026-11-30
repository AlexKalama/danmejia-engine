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
OUTRO = "/Users/aktorking/Downloads/danmejia-engine/edits/book-doc/gfx/out/v_outro_a.mp4"   # Dan 2026-11-27: the black/yellow print-style outro (book-doc Shorts "a"), no book mention
GFX = os.path.abspath(WD + "/../gfx/out")
N = sys.argv[1]; ST = sys.argv[2].split(","); ALL = "all" in ST; D = SHORTS[N]; O = f"shorts/s{N}/"; os.makedirs(O, exist_ok=True)
def want(s): return ALL or s in ST
def frames(p): return int(re.findall(r"\d+", subprocess.run([FP, "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)[0])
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
    """a = start of the first word, b = START of the last word (its end is looked up). The cut goes in real silence when there is one
    close by, otherwise in the deepest energy dip between the word and its neighbour (never inside a word)."""
    e = env10(); il = min(range(len(BW_)), key=lambda k: abs(BW_[k]["s"] - b)); be = BW_[il]["e"]
    i0 = min(range(len(BW_)), key=lambda k: abs(BW_[k]["s"] - a))
    pe = BW_[i0 - 1]["e"] if i0 > 0 else a - .5; ns = BW_[il + 1]["s"] if il + 1 < len(BW_) else be + .5
    sp = np.percentile(e[int(a * 100):int(be * 100)], 85); thr = min(sp - 30, -48)
    i = int(round(a * 100)); q = [k for k in range(i - 25, i + 5) if e[k] < thr]
    if q: a2 = max(q) / 100 + .005
    else: lo, hi = int(min(pe, a - .3) * 100), i + 5; a2 = (lo + int(np.argmin(e[lo:hi]))) / 100
    j = int(round(be * 100)); b2 = None
    for k in range(j - 5, j + 45):
        if (e[k:k + 5] < thr).all(): b2 = k / 100 + .05; break
    if b2 is None: lo, hi = j - 4, int(max(ns, be + .35) * 100); b2 = (lo + int(np.argmin(e[lo:hi]))) / 100 + .01
    return a2, b2, thr
if want("edl"):
    segs = []; T = 0.0
    for r_ in D["ranges"]:
        a0, b0 = r_[:2]; a, b, thr = snap_edges(a0, b0)
        if len(r_) > 2 and r_[2] is not None: a = r_[2]          # hand-set edge, measured on the energy curve (shorts/edgeplot.py)
        if len(r_) > 3 and r_[3] is not None: b = r_[3]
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
            if s["a"] - (D.get("pre", 0) if s is SEGS[0] else 0) <= m < s["b"]: out.append(dict(w=w["w"], s=round(s["t0"] + max(w["s"], s["a"]) - s["a"], 3), e=round(s["t0"] + min(w["e"], s["b"]) - s["a"], 3)))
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
    for f_ in ("tx_voice.json", "units.json"):           # a new voice invalidates its cached transcript (stale captions bug, S2 2026-11-27)
        if os.path.exists(O + f_): os.remove(O + f_)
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
def card_lead(f_):
    """seconds of near-black at the start of a portrait card (its fade-up), capped at 1.2 s; cached in shorts/gf_leads.json"""
    cp_ = "shorts/gf_leads.json"; C_ = json.load(open(cp_)) if os.path.exists(cp_) else {}
    if f_ not in C_:
        r_ = subprocess.run([FF, "-v", "error", "-t", "2", "-i", f_, "-vf", "scale=270:480,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
        F_ = np.frombuffer(r_, np.uint8).reshape(-1, 480, 270)
        k_ = next((i for i, f in enumerate(F_) if (f < 29).mean() < .98 or (f > 70).mean() > .004), len(F_))
        C_[f_] = round(min(k_, 36) / FPS, 4); json.dump(C_, open(cp_, "w"), indent=0)
    return C_[f_]
GLEAD = {}
GF = {}                                              # portrait explainers placed on their long-form words: name -> (t0 Short, dur, file)
for nm in D.get("gfx", []):
    m = next(x for x in json.load(open("full/mg2/manifest.json")) if x["file"].split(".")[0] == nm)
    t0s = tl(m["t0"]); f_ = f"{GFX}/{nm}_p.mp4"
    assert t0s is not None, f"graphic {nm} starts outside Short {N}"
    seg = next(s for s in SEGS if s["a"] <= m["t0"] < s["b"]); dur = min(m["dur"], s_end := (seg["t0"] + seg["n"] / FPS) - t0s)
    lead = card_lead(f_)                             # skip the card's own fade-up from black: the live shot holds until the card has content
    GF[nm] = (round((t0s + lead) * FPS) / FPS, round((dur - lead) * FPS) / FPS, f_); GLEAD[nm] = lead
def ov_lead(f_):
    """seconds before an alpha overlay's words show (its dark backing blob fades in first), minus a 0.3 s lead-in; cached in shorts/ov_leads.json"""
    cp_ = "shorts/ov_leads.json"; C_ = json.load(open(cp_)) if os.path.exists(cp_) else {}
    if f_ not in C_:
        r_ = subprocess.run([FF, "-v", "error", "-t", "6", "-i", f_, "-vf", "scale=270:480,format=rgba", "-f", "rawvideo", "-"], capture_output=True).stdout
        F_ = np.frombuffer(r_, np.uint8).reshape(-1, 480, 270, 4)
        k_ = next((i for i, f in enumerate(F_) if ((f[..., 3] > 200) & (f[..., :3].max(-1) > 150)).mean() > .002), 0)
        C_[f_] = round(max(0, k_ / FPS - .3), 4); json.dump(C_, open(cp_, "w"), indent=0)
    return C_[f_]
OVLEAD = {}
OV = {}                                              # alpha overlays in the top band (truth cards, the not-medical-advice notice): picture stays, framed lower
for nm in D.get("ovl", []):
    m = next(x for x in json.load(open("full/mg2/manifest.json")) if x["file"].split(".")[0] == nm)
    t0s = tl(m["t0"]); assert t0s is not None, f"overlay {nm} starts outside Short {N}"
    seg = next(s for s in SEGS if s["a"] <= m["t0"] < s["b"]); dur = min(m["dur"], (seg["t0"] + seg["n"] / FPS) - t0s)
    OV[nm] = (round(t0s * FPS) / FPS, round(dur * FPS) / FPS, f"{GFX}/{nm}_p.mov"); OVLEAD[nm] = round(ov_lead(f"{GFX}/{nm}_p.mov") * FPS) / FPS   # framing still plans for the whole window; picture and SFX start with the words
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
        for a, d, _ in OV.values():
            for x in (a - .3, a + d + .2):
                xb = s["a"] + x - s["t0"]
                if s["a"] + .4 < xb < s["b"] - .4: cuts.add(xb)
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
                low = (gwin is not None and gwin[0] < t0 + n / FPS and t0 < gwin[1]) or any(a - .3 < t0 + n / FPS and t0 < a + d + .2 for a, d, _ in OV.values())
                shots.append(dict(mode="dan", clip=c, a=round(raw, 4), n=n, t0=round(t0, 4), fov0=0, fov1=0, head0=.36, head1=.36, ease=(0, 1), proj="stereo",
                                  who="all", lag=5.0, nb=True, kind="SOLO", hroom=46 if low else 22)); continue
            if L.get("who") in ("dan", "ash"):                          # the long-form's held single on the speaker (Dan r6: show the speaker)
                shots.append(dict(mode="dan", clip=c, a=round(raw, 4), n=n, t0=round(t0, 4), fov0=0, fov1=0, head0=.36, head1=.36, ease=(0, 1), proj="stereo", who="pair",
                                  kind="LS", one=L["who"], yaw=L["lock"][0])); continue
            g = pair_geo(c, raw, raw + n / FPS); sp = spk_share(c, raw, raw + n / FPS)
            under_g = (gwin is not None and gwin[0] < t0 + n / FPS and t0 < gwin[1]) or any(a - .3 < t0 + n / FPS and t0 < a + d + .2 for a, d, _ in OV.values())
            shots.append(dict(mode="dan", clip=c, a=round(raw, 4), n=n, t0=round(t0, 4), fov0=0, fov1=0, head0=.36, head1=.36, ease=(0, 1), proj="stereo", who="pair",
                              kind="G" if under_g else "P", lfl=L.get("lock"), lfhu=L.get("hu0"), gap10=round(g["gap10"], 1), gap90=round(g["gap90"], 1), gap75=round(g["gap75"], 1), mid=round(g["mid"], 2), ctr=round(g["ctr"], 2), ext=round(g["ext"], 1), dan=round(g["dan"], 2),
                              ash=round(g["ash"], 2), spk=max(sp, key=sp.get) if sum(sp.values()) > 0 else None, spkshare=round(max(sp.values()) / max(sum(sp.values()), 1e-6), 2)))
    for _ in range(3):
        out_ = []
        for sh in shots:
            if sh["mode"] == "dan" and sh["kind"] in ("P", "G") and sh["ext"] + 21 > 49.4 and sh["n"] >= 3 * FPS:
                k = sh["n"] // 2; ta = sh["a"] + k / FPS
                tb_ = [w["s"] for w in BW_ if abs((w["s"] - (ta - sh["a"] + sh["t0"]) * 0) - 0) >= 0]   # (word gaps are in body time; use the frame middle)
                for part, (a_, n_, t_) in enumerate(((sh["a"], k, sh["t0"]), (ta, sh["n"] - k, sh["t0"] + k / FPS))):
                    g = pair_geo(sh["clip"], a_, a_ + n_ / FPS); x = dict(sh); x.update(a=round(a_, 4), n=n_, t0=round(t_, 4), ctr=round(g["ctr"], 2), ext=round(g["ext"], 1), gap10=round(g["gap10"], 1))
                    out_.append(x)
            else: out_.append(sh)
        shots = out_
    # sizes: wide W / tight T alternate on every cut between two pair shots; a single on the speaker only when they stand far apart
    prev = None; nsingle = 0
    for sh in shots:
        if sh["mode"] != "dan": prev = None; continue
        if sh["kind"] == "SOLO":
            sz = "SW" if prev != "SW" else "ST"; hu = 2.45 if sz == "SW" else 2.15
            sh.update(size=sz, hu0=hu, hu1=round(hu - .06, 3)); prev = sz; continue
        P_ = pair_geo(sh["clip"], sh["a"], sh["a"] + sh["n"] / FPS)
        if sh["kind"] == "LS":
            Pq, Fq = (P_["Pd"], P_["Fd"]) if sh["one"] == "dan" else (P_["Pa"], P_["Fa"]); hu = 2.3
            top = 2 * math.tan(math.radians(float(np.percentile(Pq + 1.05 * Fq, 85)) + 22) / 2)
            sh.update(size="S", hu0=hu, hu1=round(hu - .05, 3), lock=[round(sh["yaw"], 2), round(top, 4)], hroom=22); prev = "S"; continue
        hneed = hu_for(sh["ext"] + (18 if sh["kind"] == "G" else 21))
        if sh.get("lfl") and sh["ext"] > 45:     # crowd: the trackers jumped to strangers (or the stick swung
            hu = max(float(sh.get("lfhu") or 2.4), 2.9)                                   # them out): hold the long-form's approved framing instead
            print("  LF framing at", sh["t0"], "ctr", sh["ctr"], "ext", sh["ext"], "LF yaw", round(sh["lfl"][0] % 360, 1))
            sh.update(size="LF", hu0=round(hu, 3), hu1=round(hu - .05, 3), lock=[round(sh["lfl"][0], 2), round(sh["lfl"][1], 4)], hroom=0); prev = "W"; continue
        if sh["kind"] == "G":
            sz = "G"; half = sh["ext"] + 18; hroom = 46; yaw = sh["ctr"]
        elif sh["gap10"] >= 56 and sh["spk"] and sh["spkshare"] > .8 and sh["n"] >= 2.5 * FPS and prev != "S":
            sz = "S"; half = 40.0; hroom = 24; yaw = sh[sh["spk"]]; nsingle += 1
        else:
            sz = "W" if prev not in ("W", "G") else "T"; half = sh["ext"] + (27 if sz == "W" else 22); hroom = 24 if sz == "W" else 20; yaw = sh["ctr"]   # Dan 2026-11-27: zoom out, both whole   # covers where both of them go during the whole shot
        hu = float(np.clip(hu_for(half), 2.45 if sz != "G" else 2.6, 3.4))
        if hu_for(half) > 3.4: print("  WARNING shot", sh["t0"], "needs hu", round(hu_for(half), 2), "(they move a lot)")
        if sz == "S": Pq, Fq = (P_["Pd"], P_["Fd"]) if sh["spk"] == "dan" else (P_["Pa"], P_["Fa"])
        else: Pq, Fq = P_["P"], P_["FW"]
        top = 2 * math.tan(math.radians(float(np.percentile(Pq + 1.05 * Fq, 85)) + hroom) / 2)
        sh.update(size=sz, hu0=round(hu, 3), hu1=round(hu - (.07 if sh["n"] > 3 * FPS else .03), 3), lock=[round(yaw, 2), round(top, 4)], hroom=hroom); prev = sz
    m_ = []                                   # no slivers: a shot under 12 frames joins a neighbour of the same kind (same framing continues)
    for sh in shots:
        if m_ and sh["n"] < 12 and sh["mode"] == m_[-1]["mode"] and sh.get("clip") == m_[-1].get("clip") and sh.get("name") == m_[-1].get("name"): m_[-1]["n"] += sh["n"]
        elif m_ and m_[-1]["n"] < 12 and sh["mode"] == m_[-1]["mode"] and sh.get("clip") == m_[-1].get("clip") and sh.get("name") == m_[-1].get("name"):
            sh = dict(sh); sh["n"] += m_[-1]["n"]; sh["t0"] = m_[-1]["t0"]; sh["a"] = m_[-1].get("a", sh.get("a")); m_[-1] = sh
        else: m_.append(sh)
    shots = [x for x in m_ if not (x["mode"] == "gfx" and x["n"] < 12)] if all(x["n"] >= 12 for x in m_ if x["mode"] != "gfx") else m_
    for x in m_:
        if x["mode"] == "gfx" and x["n"] < 12: print("  WARNING gfx sliver", x)
    shots = m_
    i_ = 0                                    # a sliver (< 12 frames) from another clip: its neighbour's own footage runs over it (same voice, synced clip time)
    while i_ < len(shots):
        s_ = shots[i_]
        if s_["n"] < 12 and s_["mode"] == "dan" and len(shots) > 1:
            if i_ + 1 < len(shots) and shots[i_ + 1]["mode"] == "dan" and "a" in shots[i_ + 1] and (i_ == 0 or shots[i_ - 1]["mode"] != "dan"):
                nx = shots[i_ + 1]; nx["a"] = round(nx["a"] - s_["n"] / FPS, 4); nx["n"] += s_["n"]; nx["t0"] = s_["t0"]; print("  sliver at", s_["t0"], "absorbed by next"); shots.pop(i_); continue
            if i_ > 0 and shots[i_ - 1]["mode"] == "dan":
                shots[i_ - 1]["n"] += s_["n"]; print("  sliver at", s_["t0"], "absorbed by previous"); shots.pop(i_); continue
        i_ += 1
    for ta_, tb_ in D.get("merge", {}).items():      # one continuous take instead of quick re-framed cuts (Dan: "it keeps on cutting")
        grp = [s_ for s_ in shots if ta_ - .05 <= s_["t0"] < tb_ - .05]
        if len(grp) > 1 and all(g.get("clip") == grp[0].get("clip") and g["mode"] == "dan" for g in grp):
            grp[0]["n"] = sum(g["n"] for g in grp); shots = [s_ for s_ in shots if s_ is grp[0] or s_ not in grp[1:]]; print("  merged", ta_, "->", tb_)
    for sh in shots:                          # hand-checked angles (shorts/yawtest.py) for shots where both trackers lost them in a crowd
        for t_, yw in D.get("yawfix", {}).items():
            if abs(sh["t0"] - t_) < .05 and sh.get("lock"): sh["lock"] = [float(yw), sh["lock"][1]]; print("  yaw fix at", sh["t0"], "->", yw)
        for t_, h_ in D.get("hufix", {}).items():      # a wider held frame where they stand far apart (yawtest.py N t0 yaw hu)
            if abs(sh["t0"] - t_) < .05: sh["hu0"] = float(h_); sh["hu1"] = round(float(h_) - .05, 3); print("  width fix at", sh["t0"], "->", h_)
        for t_, dy in D.get("follow", {}).items():      # the stick swings them through a held frame: a quick level follow on Dan, offset toward Ash
            if abs(sh["t0"] - t_) < .05 and sh["mode"] == "dan": sh.pop("lock", None); sh.update(who="all", lag=5.0, nb=True, hroom=30, dyaw0=float(dy)); print("  follow at", sh["t0"], "offset", dy)
    for sh in shots:
        key = {k: v for k, v in sh.items() if k not in ("t0", "file_out", "size", "kind", "lfl", "lfhu", "gap10", "gap90", "spk", "spkshare", "dan", "ash", "mid")}; key["WH"] = (W, H); key["v"] = 2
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


# ------------------------------------------------------------------ 5. dynamic captions (non-monk Shorts spec)
def _dedupe(ws):
    """drop a token that starts on the same instant as the word before it and repeats one of the two previous words
    (a phrase fix like 'this this is the entrance' once left 'this is This the entrance')"""
    import re as _re
    c = lambda t: _re.sub(r"[^a-z]", "", t.lower()); out = []
    for w in ws:
        if out and abs(w["s"] - out[-1]["s"]) < .03 and c(w["w"]) in [c(x["w"]) for x in out[-2:]]: continue
        if out and c(w["w"]) == c(out[-1]["w"]) and w["s"] < out[-1]["e"] - .05: continue     # the same word twice, overlapping in time: one token from each word list
        if out and c(w["w"]) and c(w["w"]) == c(out[-1]["w"]) and c(w["w"]) not in ("really", "very") and not _re.search(r"[.?!,]$", out[-1]["w"]) and w["s"] - out[-1]["e"] < .7:
            w = dict(w, s=out[-1]["s"]); out[-1] = w; continue          # a stutter ("when when") the audio keeps: the caption shows the word once
        out.append(w)
    return out
STUT = {"when", "i", "the", "a", "and", "to", "you", "so", "that", "it", "we", "is", "my", "if", "but", "in", "of", "this", "like", "what", "they", "he"}
def caption_words():
    """the approved long-form caption words (full_caps corrections) inside this Short; captions stop under the full-screen explainers"""
    ws = [w for w in words_short() if re.sub(r"[^a-z]", "", w["w"].lower()) not in {"uh", "um"}]
    return _dedupe(ws)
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
    SAFE = 690                           # social-safe centre column (like / comment buttons, other screens): text never wider
    Y1 = 1215; Y2 = Y1 + 49            # Dan: the lines almost touch (yellow ink starts 4 px under the white baseline)
    Y2B = Y1 + 54; YL2 = Y1 + 62; YSTACK = 97     # Bodoni italic second line / second white line / stacked Bodoni-H line step
    fYU = ImageFont.truetype(f"{FONTS}/YUHelveticaBold.ttf", WS); fBH = ImageFont.truetype(f"{FONTS}/BodoniHBoldItalic.ttf", YS); fB72 = ImageFont.truetype(f"{FONTS}/Bodoni72BookItalic.ttf", 110)
    def w_b72(t): return .97 * (fB72.getlength(t) - 3 * (len(t) - 1))
    def w_white(t): return .95 * (fYU.getlength(t) * WSX / 100 + WSP * (len(t) - 1))
    def w_yel(t): return .97 * (fBH.getlength(t) + YSP * (len(t) - 1))
    words = timed_words()
    words = [w for w in words if not any(a - .05 <= (w['s'] + w['e']) / 2 < a + d + .05 for a, d, _ in GF.values())]   # no captions under an explainer
    INLK = {"ash", "nellie", "steph", "eleanor", "roosevelt", "thailand", "taoism", "buddhism", "hinduism", "allah", "god", "anicca", "pt", "eastern", "chinese", "asian", "okay", "shanghai", "china", "alipay", "amap", "amaps", "didi", "uber", "pudong", "bund", "yuan", "dallas", "miami", "google", "maps", "meituan", "chinese", "american", "grab", "yuyuan", "garden", "sightseeing", "tunnel", "oriental", "pearl", "tower", "kfc", "wechat"}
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
           f"Style: W,YU-Helvetica,{WS},&H00FFFFFF,&H00FFFFFF,&H40000000,&H90000000,0,0,0,0,{WSX},100,{WSP},0,1,1.6,1.4,8,0,0,0,1\n"
           f"Style: Y,BodoniH,{YS},&H0000FCFC,&H0000FCFC,&H00000000,&H2E001C1E,-1,-1,0,0,100,{YSY},{YSP},0,1,0,0,8,0,0,0,1\n"
           "Style: B,Bodoni 72,110,&H0000FCFC,&H0000FCFC,&H40000000,&H90000000,0,-1,0,0,100,108,-3,0,1,1.4,1.4,8,0,0,0,1\n"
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
        for a_, d_, _ in GF.values():                                      # a phrase never runs on under a full-screen explainer
            if s < a_ < e: e = a_ - .02
        D_ = e - s
        l1 = " ".join(x["w"] for x in u["line"]).replace("’", "'"); l2 = " ".join(x["w"] for x in u["em"]).strip(" ,.").replace("’", "'")
        if sent_start: l1 = l1[:1].upper() + l1[1:] if l1 else l1; l2 = l2[:1].upper() + l2[1:] if (l2 and not l1) else l2
        sent_start = bool(re.search(r"[.?!]$", ws[-1]["w"]))
        l1 = re.sub(r"[.,]$", "", l1)
        if u["em"]: j += 1
        out_mark = bool(l2) and j % 4 == 1 and D_ > 1.2
        out_blur = (not out_mark) and k % 3 == 2 and D_ > .8
        bm, bh = bright(s, e)
        if False:                 # a soft, low glow behind the words only where the picture is bright
            wmax = min(800, max(w_white(l1) if l1 else 0, w_yel(l2) if l2 else 0))
            dlg(0, s, e, "D", f"\\an7\\pos({CX - wmax / 2 - 20:.0f},{Y1 + 4:.0f})\\bord0\\shad0\\1c&H000000&\\1a&HA8&\\blur40\\fad(160,110)\\p1",
                rect(0, 0, wmax + 40, (150 if l2 else 80)) + "{\\p0}"); nback += 1
        fast = D_ < .7 or (nxt is not None and (nxt["line"] + nxt["em"])[0]["s"] - ws[-1]["e"] < .2)
        if fast: out_mark = out_blur = False                  # fast speech: the phrase just cuts to the next one (no out animation)
        INL = {"anicca", "nellie", "steph", "eleanor", "roosevelt"}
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
    word, ph, hint = D["giant"]; tg = at(ph, hint) - .03
    Wd_ = words_short(); sent_end = next((w["e"] for w in Wd_ if w["s"] >= tg and re.search(r"[.?!]$", w["w"])), tg + 2.0)
    k0, k1 = int(round((tg - .35) * FPS)), min(int(round(min(tg + 2.4, sent_end + .2) * FPS)), NB)
    nxt = [int(round(s_["t0"] * FPS)) for s_ in json.load(open(O + "shots.json")) if (s_["mode"] != "dan" or s_.get("kind") != "G") and s_["t0"] * FPS > k0 + 6]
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
        # BiRefNet on the 1080x1080 top square (heads + shoulders, where the word sits), key every 2 frames, 3-frame median (Dan 2026-11-23)
        al = MT.biref_alphas(os.path.join(WD, sub), na, 0, step=2, region=(0, 0, 1080, 1080), tag=f"temple_s{N}_giant_{k0}_{k1}_" + hashlib.md5(open(os.path.join(WD, sub), "rb").read()).hexdigest()[:8]); os.chdir(WD)
        al = [np.clip(a, 0, 1) if a is not None else None for a in al]
        sm = []
        for k_ in range(len(al)):
            win = [al[j] for j in (k_ - 1, k_, k_ + 1) if 0 <= j < len(al) and al[j] is not None]
            sm.append(np.median(np.stack(win), 0) if len(win) == 3 else al[k_])
        al = sm; al = list(al) + [al[-1]] * (k1 - k0 - na)          # select can drop the final frame: hold the last matte
        ALP = [(np.clip(x, 0, 1) * 255 + .5).astype(np.uint8) if x is not None else None for x in al]
    # the word: Archivo Expanded Black, yellow print, white-to-yellow wipe, glow; two words stacked
    fa = lambda s_: (lambda f: (f.set_variation_by_axes([900, 125]), f)[1])(ImageFont.truetype(f"{FONTS}/Archivo.ttf", s_))
    lines = word.split(" ") if (" " in word and len(word) > 9) else [word]
    F0 = 400; wmax = max(fa(F0).getlength(l) for l in lines); FS = int(min(F0 * 690 / wmax, 300)); f = fa(FS); asc, desc = f.getmetrics(); LH = int(FS * .9)     # Dan: a clear margin either side (~800 px)
    blockH = LH * (len(lines) - 1) + asc
    if ALP is not None:
        tops = [int(np.argmax((a[:1080, 150:930] > 128).any(1))) for a in ALP[int(.35 * FPS):] if a is not None and (a[:1080, 150:930] > 128).any()]
        head = min(tops) if tops else 300
    else: head = 760
    base_y = int(min(max(head + min(70, int(.36 * .72 * asc)), blockH + SAFE_TOP + 10), 1000))   # heads hide at most ~1/3 of the letters (S2 read "RIGHT N")    # the word's bottom tucks behind the top of his head; its top stays under the safe top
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

# ------------------------------------------------------------------ 7. sound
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
OUTRO_HITS = [(0.05, "whoosh 4 Low", -6.0), (1.75, "HUD Screen - 01", -6.0), (2.55, "Flare two", -8.0)]   # v_outro.py OUTRO_SFX["a"] (the outro has no audio)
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
    for p_, s in zip(shots, shots[1:]):
        if s["mode"] == "broll" or (s.get("kind") == "SOLO") != (p_.get("kind") == "SOLO") or (p_["mode"] == "gfx" and s["mode"] != "gfx"):
            ev.append((s["t0"] - .25, pal_cut[ci % len(pal_cut)], -2.0)); ci += 1
    for nm, (a, d, f_) in list(GF.items()) + list(OV.items()): ev.append((a + OVLEAD.get(nm, 0) + .05, pal_gfx[gi % len(pal_gfx)], -3.0 if nm in GF else -7.0)); gi += 1
    if os.path.exists(O + "giant.json"):
        g = json.load(open(O + "giant.json")); ev.append((g["tg"] - 1.1, "Riser Dark", -3.0)); ev.append((g["tg"] - .02, "Cinematic Sub Drop - 03", -1.0))
    ev.append((.0, "Flare two", -4.0))
    U_ = json.load(open(O + "units.json")); keys = [u["em"][0]["s"] for u in U_ if u["em"]]
    imp = ["Cinematic Sub Drop - 01", "Cinematic Sub Drop - 04", "Cinematic Sub Drop - 02", "Cinematic Sub Drop - 05"]
    taken = [t for t, _, _ in ev]; q = 0
    for t in keys[2::4]:                                   # every fourth emphasis line gets a felt low hit (never near another effect)
        if all(abs(t - x) > 2.5 for x in taken) and q < 4: ev.append((t - .02, imp[q % 4], -6.0)); taken.append(t); q += 1
    js = [s_["t0"] for a_, s_ in zip(shots, shots[1:]) if a_["mode"] == "dan" and s_["mode"] == "dan" and a_.get("kind") != "SOLO"]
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
    for nm, (a, d, f_) in GF.items():               # full-screen portrait explainers, on their words, ungraded
        ins += ["-i", f_]
        fc += (f";[{idx}:v]trim=start={GLEAD[nm]:.4f}:duration={d:.4f},setpts=PTS-STARTPTS+{a:.4f}/TB,format=yuv420p[g{idx}]"
               f";[{last}][g{idx}]overlay=0:0:eof_action=pass[b{idx}]"); last = f"b{idx}"; idx += 1
    for nm, (a, d, f_) in OV.items():               # top-band alpha overlays (truth cards, notice)
        ins += ["-i", f_]
        fc += f";[{idx}:v]trim=start={OVLEAD[nm]:.4f}:duration={d - OVLEAD[nm]:.4f},setpts=PTS-STARTPTS+{a + OVLEAD[nm]:.4f}/TB,format=rgba[o{idx}];[{last}][o{idx}]overlay=0:0:eof_action=pass[b{idx}]"; last = f"b{idx}"; idx += 1
    shots_ = json.load(open(O + "shots.json"))                 # the branded flare on every switch between the conversation and a solo truth
    for p_, s in zip(shots_, shots_[1:]):
        if (s.get("kind") == "SOLO") != (p_.get("kind") == "SOLO") and p_["mode"] != "gfx" and s["mode"] != "gfx":
            t_ = s["t0"] - 9 / FPS
            fc += (f";movie={os.path.abspath('full/fx/flare_lr.mov')},setpts=PTS-STARTPTS+{t_:.4f}/TB,format=rgba,scale=-2:1920,crop=1080:1920[f{idx}]"
                   f";[{last}][f{idx}]overlay=0:0:eof_action=pass[b{idx}]"); last = f"b{idx}"; idx += 1
    fc += f";[{last}]subtitles={O}caps.ass:fontsdir={FONTS},{FILM},format=yuv420p[body]"
    idx = len(ins) // 2                                        # flares come from movie= sources, so input numbers follow the -i list, not the labels
    ins += ["-i", OUTRO]; fc += f";[{idx}:v]fps=30,scale=1080:1920,setsar=1,format=yuv420p[ou];[body][ou]concat=n=2:v=1:a=0[v]"; idx += 1
    ins += ["-i", O + "mix.wav"]
    nT = NB + int(round(OUTD * FPS)); out = f"shorts/S{N} - {D['title']}.mp4"
    subprocess.run([FF, "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[v]", "-map", f"{idx}:a", "-frames:v", str(nT),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-level:v", "4.2", "-maxrate", "14M", "-bufsize", "28M", "-g", "60",
                    "-pix_fmt", "yuv420p", "-af", "apad", "-shortest", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True)
    print("short", out, "frames", frames(out), "/", nT, "dur", round(nT / FPS, 2))
