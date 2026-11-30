"""EDL + plan -> frame-exact picture shots for the whole body (full/shots.json).
Framing (Dan, 2026-11-15: 'pull out a little more'): WIDE 112 / MEDIUM 98 / CLOSE 86 deg, head .36 -> .39.
Every editorial splice changes the size; long takes get picture cuts in word gaps and slow pushes or pull-outs.
Cutaways replace frames of the Dan shots (audio untouched). During card / giant-word beats Dan eases to the right third."""
import json, os
import numpy as np
import full_plan as F, proj
FPS = F.FPS
FOV = {"FULL": 156, "WIDE": 112, "MEDIUM": 98, "MEDIUM+": 93, "CLOSE+": 91, "CLOSE": 86}
TIGHTER = {"FULL": "FULL", "WIDE": "MEDIUM+", "MEDIUM": "CLOSE+", "MEDIUM+": "CLOSE", "CLOSE+": "CLOSE", "CLOSE": "CLOSE"}
def head(f): return round(.36 + (112 - f) / (112 - 86) * .03, 4)
BR = {m["key"]: m for m in json.load(open(proj.broll_manifest))}
# PROJECT: per-B-roll-key colour grade fixes (ffmpeg filter suffix) so stock matches the 360 footage
GRADE = {"pudong_skyline_day": ",eq=contrast=1.12:gamma=0.95:saturation=1.08,colorbalance=gm=-0.05:gh=-0.03:bh=0.02",
         "luxury_ev_night": ",eq=brightness=0.04:gamma=1.15:contrast=1.05", "waibaidu_bridge": ",eq=contrast=1.06:saturation=1.05",
         "underwater_tunnel": ",eq=contrast=1.1:gamma=0.95:saturation=1.05", "bund_architecture": ",eq=contrast=1.04"}
segs = F.SEGS; B = F.beats()
ROOF = ",curves=all='0/0 0.12/0.24 0.35/0.55 0.7/0.85 1/1',eq=saturation=1.2,colorbalance=rs=0.03:bs=-0.03"     # r6: lift the dark carved ceilings (HLG iPhone clips decode dim); the title card keeps its own dark look
OFFS = []      # v2: Dan stays centred; the new graphics are designed around a centred full-body frame
BEATW = [(t0, t1) for k, (t0, t1, off) in B.items()]
def in_beat(t0, t1): return any(a < t1 and t0 < b for a, b in BEATW)
WIDEW = [(B["cta"][0] - .6, B["cta"][1])] if "cta" in B else []    # PROJECT: windows forced to WIDE (the CTA above his head)
def in_wide(t0, t1): return any(a < t1 and t0 < b for a, b in WIDEW)

# v2 (Dan 2026-11-16): the full-body level shot ~70-80 % of the time, WIDE for variety, MEDIUM rare, no CLOSE
# v2d: the light-show views look straight down the tunnel (direction of travel measured from the motion, full/qa/clip12_tunnel_yaw.json)
# PROJECT: Shanghai-only: direction of travel down the clip-12 tunnel (measured ad hoc, no script); other videos have no "tunnel" shots
_TY = json.load(open("full/qa/clip12_tunnel_yaw.json")) if os.path.exists("full/qa/clip12_tunnel_yaw.json") else [[0.0, 0.0]]
def tyaw(a): return float(np.interp(a, [x[0] for x in _TY], [x[1] for x in _TY]))
def tunnel_shot(a, n, t0): return dict(mode="fixed", clip="12", a=a, n=n, t0=t0, yaw0=round(tyaw(a), 1), yaw1=round(tyaw(a + n / FPS), 1), pitch=0.0, fov0=100, fov1=92, ease=(0, 1), lift=1.25, tv=2)
# PROJECT (style): size pattern cycled through long takes; FULL body ~70-80 % (360 vlog framing rule)
shots = []; pat = ["FULL", "FULL", "WIDE", "FULL", "FULL", "FULL", "MEDIUM", "FULL", "FULL", "WIDE"]; pk = [0]; cnt = [0]
def next_size(prev, t0, t1):
    while True:
        if in_wide(t0, t1): return "WIDE"
        s = pat[pk[0] % len(pat)]; pk[0] += 1
        if s == "MEDIUM" and (t1 - t0 < 2.0 or in_beat(t0, t1)): continue
        if s != prev or s == "FULL": return s
CUR = [None]

# Temple helpers: words, speaker labels (spk.py), pair separation (ident.py)
_WC, _SC = {}, {}
def WORDS(c):
    if c not in _WC: _WC[c] = [w for sg_ in json.load(open(f"tx2/{c}.json")) for w_ in [sg_] for w in w_["w"]]
    return _WC[c]
def SPK(c):
    if c not in _SC: _SC[c] = json.load(open(f"spk/{c}.json"))
    return _SC[c]
SOLO_DAN = {"01", "02", "03", "04"}
def who_speaks(c, a, b):
    W_, L_ = WORDS(c), SPK(c); d = {"dan": 0.0, "ash": 0.0}
    for w, l in zip(W_, L_):
        o = min(w[1], b) - max(w[0], a)
        if o > 0: d[l] += o
    return max(d, key=d.get)
_PG = json.load(open("track_pair.json")); _OFF = json.load(open("export_offsets.json"))

_TD = json.load(open("track_dan.json")); _TA = json.load(open("track_ash.json"))
def _win(L, c, a, b):
    st = _OFF[c]["start"]; return [r for r in L if r[1] is not None and st + a <= r[0] <= st + b]
def pair_ok(c, a, b):
    """Dan 2026-11-24: the two-shot centred between them is the default; only when they stand very far apart (> 68 deg)
    would one of them land stretched at an edge (checked on qa/m114.jpg: gaps up to 60 deg frame cleanly)"""
    g = [r[5] for r in _win(_PG, c, a, b) if len(r) > 5]
    return bool(g) and np.percentile(g, 90) <= 100     # r3 (Dan 15:48 / 20:48): the two-shot zoomed out beats a single that crops the other man; FULL hu 2.4 holds gaps to ~120 deg
def target_ok(c, who, a, b):
    """a single only where that person is tracked steadily: found in >= 75 % of samples, no jumps (a carved statue's face
    or a stranger can be mistaken for him), face size like his usual size in this clip"""
    L = _TD if who == "dan" else _TA; st = _OFF[c]["start"]
    allw = [r for r in L if st + a <= r[0] <= st + b]; w = [r for r in allw if r[1] is not None]
    if len(w) < max(2, .6 * len(allw)): return False
    ys = np.unwrap(np.radians([r[1] for r in w])); ps = [r[2] for r in w]
    if np.degrees(np.std(ys)) > 22 or np.std(ps) > 11: return False
    clipw = [r[3] for r in L if r[1] is not None and st <= r[0] <= st + _OFF[c]["dur"]]
    m = float(np.median([r[3] for r in w])); return .65 <= m / float(np.median(clipw)) <= 1.5
def single_fov(c, a, b):
    """a single that keeps the other person fully out of frame: half the view must end before his nearest edge"""
    g = [r[5] for r in _win(_PG, c, a, b) if len(r) > 5]
    gmin = np.percentile(g, 10) if g else 60.0
    return float(np.clip(2 * (gmin - 15), 48, 80)), gmin
def pair_gap(c, a, b):
    st = _OFF[c]["start"]; g = [r[5] for r in _PG if r[1] is not None and len(r) > 5 and st + a <= r[0] <= st + b]
    return float(np.median(g)) if g else 0.0
def dan(clip, a, n, t0, s0, s1=None, extra=None, who="all"):
    cnt[0] += 1
    if s0 == "FULL":       # alternate two scales so FULL-to-FULL jump cuts still read as a cut; long takes push in slowly
        h0 = 2.40 if cnt[0] % 2 else 2.26; h1 = h0 - (.08 if n > 4 * FPS else .03)     # Temple (2026-11-24): head to shins, edges stay straight, the stick hand out of frame (qa/framecmp.jpg)     # v2b: head to feet (Dan: "almost my entire body")
        sh = dict(mode="dan", clip=clip, a=round(a, 4), n=n, t0=round(t0, 4), fov0=0, fov1=0, hu0=h0, hu1=h1, head0=.36, head1=.36, ease=(0, 1), proj="stereo", size="FULL", who=who, hroom=22)
        if extra: sh.update(extra)
        shots.append(sh); return "FULL"
    if s1 is None:
        s1 = s0
        if n > 4 * FPS and cnt[0] % 3 == 0: s1 = TIGHTER[s0]                       # slow push-in
        elif n > 5 * FPS and cnt[0] % 5 == 0 and s0 in ("CLOSE", "CLOSE+"): s1 = "MEDIUM"   # slow pull-out
    f0, f1 = FOV[s0], FOV[s1]
    sh = dict(mode="dan", clip=clip, a=round(a, 4), n=n, t0=round(t0, 4), fov0=f0, fov1=f1, head0=head(f0), head1=head(f1), ease=(0.05, 1.0), size=s0, who=who)
    if f0 >= 105: sh["glide"] = True; sh["gv"] = 2          # gv: glide version (14 deg lag for rect sizes)
    if clip == "05" and a < 1.0 and who != "pair": sh["tight"] = 0.35             # PROJECT: the body opener clip/time             # v2i (Dan): the body opener is centred on him from frame one (no glide lag)
    if extra: sh.update(extra)
    shots.append(sh); return s0

ASH140 = (-46.0, 5.0, 98.0)      # r6: held Ash single at 1:40 (yaw, pitch, rect fov), measured on qa/r6/whip140.jpg
prev = None
for sg in segs:
    t0 = sg["t0"]; n = sg["n"]
    if sg["kind"] == "mute":
        src = sg["src"]
        if src[0] == "broll": shots.append(dict(mode="broll", key=src[1], ss=src[2], n=n, t0=t0))
        elif src[0] == "pov": shots.append(dict(mode="pov", clip=None, n=n, t0=t0, pitch=src[2], fov=src[3]))
        elif src[0] == "tunnel": shots.append(tunnel_shot(src[1], n, t0))
        elif src[0] == "look": shots.append(dict(mode="fixed", clip=src[1], a=src[2], n=n, t0=t0, yaw0=src[3], yaw1=src[4], pitch=src[5], fov0=src[6], fov1=src[6] - 4, ease=(0, 1)))
        prev = None; continue
    pic = sg.get("pic")
    if pic and pic[0] == "broll":
        shots.append(dict(mode="broll", key=pic[1], ss=pic[2], n=n, t0=t0)); prev = None; continue
    if pic and pic[0] == "reveal":
        f0 = 110; shots.append(dict(mode="dan", clip=sg["clip"], a=sg["a"], n=n, t0=t0, fov0=f0, fov1=106, head0=.36, head1=.36, dyaw0=pic[1], dyaw1=0, ease=(0.0, 0.85), size="WIDE"))
        prev = "WIDE"; continue
    if pic and pic[0] == "dan":
        pic = tuple(pic[:3])                       # v2b: no tracked pans inside a shot
        OPEN = {"CLOSE": "MEDIUM", "CLOSE+": "MEDIUM", "MEDIUM+": "WIDE", "MEDIUM": "FULL"}
        pic = (pic[0], OPEN.get(pic[1], pic[1]), OPEN.get(pic[2], pic[2])) + tuple(pic[3:])
        if pic[1] == "FULL" or pic[2] == "FULL": pic = (pic[0], "FULL", "FULL") + tuple(pic[3:])
        if sg.get("split"): sg = dict(sg, split=(sg["split"][0], (sg["split"][1][0], "WIDE", "WIDE") + tuple(sg["split"][1][3:])))
        parts = [(sg["a"], (sg["split"][0] if sg.get("split") else None), pic)]
        if sg.get("split"):
            ts, p2 = sg["split"]; n1 = int(round((ts - sg["a"]) * FPS))
            prev = dan(sg["clip"], sg["a"], n1, t0, pic[1], pic[2], pic[3] if len(pic) > 3 else None)
            prev = dan(sg["clip"], sg["a"] + n1 / FPS, n - n1, t0 + n1 / FPS, p2[1], p2[2], p2[3] if len(p2) > 3 else None)
        else: prev = dan(sg["clip"], sg["a"], n, t0, pic[1], pic[2], pic[3] if len(pic) > 3 else None)
        continue
    # Temple (Dan 2026-11-24): two people. Together -> the pair centred, full body (~70 %); a single on whoever speaks
    # (or, rarely, the listener reacting); far apart -> each gets his own single. Picture cuts sit in word gaps every
    # ~5-8 s and on speaker turns, and every cut changes the size.
    import hashlib as _h; pk[0] = int(_h.md5(f"{sg['clip']}{sg['a']:.1f}".encode()).hexdigest(), 16) % len(pat); cnt[0] = pk[0]
    c = sg["clip"]; W_ = WORDS(c); L_ = SPK(c)
    idx = list(range(sg.get("i", 0), sg.get("j", -1) + 1))
    turns = [(W_[q + 1][0] + W_[q][1]) / 2 for q in idx[:-1] if L_[q + 1] != L_[q] and W_[q + 1][0] - W_[q][1] > .05
             and sg["a"] + .8 < W_[q + 1][0] < sg["b"] - .8]
    cuts = [sg["a"]]; last = sg["a"]
    for g in sorted(set([round(g - .06, 3) for g in sg.get("gaps", [])] + [round(t, 3) for t in turns])):
        is_turn = any(abs(g - t) < .01 for t in turns)
        if (g - last >= 5.0 or (is_turn and g - last >= 1.6)) and sg["b"] - g >= 1.6: cuts.append(g); last = g
    # no pause for 9 s (a fast talker): cut between two words, the widest join in the 6-9 s window
    k = 0
    while k < len(cuts):
        nxt = cuts[k + 1] if k + 1 < len(cuts) else sg["b"]
        if nxt - cuts[k] > 9.0:
            cand = [((W_[q][1] + W_[q + 1][0]) / 2, W_[q + 1][0] - W_[q][1]) for q in idx[:-1] if cuts[k] + 6.0 <= W_[q][1] <= cuts[k] + 9.0 and sg["b"] - W_[q][1] > 2.0]
            if cand: cuts.insert(k + 1, round(max(cand, key=lambda x: x[1])[0], 3))
            k += 1
        else: k += 1
    cuts.append(sg["b"])
    fr = [int(round((x - sg["a"]) * FPS)) for x in cuts]; fr[-1] = n
    for k in range(len(fr) - 1):
        nn = fr[k + 1] - fr[k]
        if nn <= 0: continue
        tt = t0 + fr[k] / FPS; ra, rb = sg["a"] + fr[k] / FPS, sg["a"] + fr[k + 1] / FPS
        spk = who_speaks(c, ra, rb)
        if c == "05" and ra < 83.2 and rb > 79.0:         # r6 (Dan 1:40): Ash is talking - hold on Ash (Dan out of frame), not too close; the whip after 83.15 is a cutaway
            dan(c, ra, nn, tt, "WIDE", who="ash", extra=dict(fov0=ASH140[2], fov1=ASH140[2], head0=.44, head1=.44, nofit=True, glide=False, lock=[ASH140[0], ASH140[1]], r6ash=True)); prev = "S_ASH"; continue
        if c == "05" and ra >= 314.9 and rb <= 321.6:     # r4 (Dan 5:17): zoom in on them, both fully in frame - a tighter centred two-shot
            dan(c, ra, nn, tt, "FULL", who="pair"); shots[-1]["hu0"] = 2.2; shots[-1]["hu1"] = 2.16;    # r6 (Dan): "zoom in a little but not that much" (was 2.08)
            shots[-1]["r4tight"] = True; prev = "PAIR"; continue   # rect fov 96-103 still clipped Ash (qa/r4s_sheet.jpg)
        if c in SOLO_DAN:                         # Dan alone at the temple (the five truths)
            prev = dan(c, ra, nn, tt, next_size(prev, tt, tt + nn / FPS), who="all"); continue
        dok, aok = target_ok(c, "dan", ra, rb), target_ok(c, "ash", ra, rb)
        ok = pair_ok(c, ra, rb) and dok and aok; sf, gmin = single_fov(c, ra, rb)
        CYC = ["PAIR", "PAIR", "PAIR", "S_WIDE", "PAIR", "PAIR", "S_MED", "PAIR"]     # the centred two-shot ~75 %
        kind = CYC[pk[0] % len(CYC)]; pk[0] += 1
        listener = "ash" if spk == "dan" else "dan"
        w_ = listener if (kind == "S_WIDE" and nn < 3.5 * FPS and (pk[0] % 4) == 1 and c != "08") else spk   # now and then: the listener's reaction
        # a clean single keeps the other man fully out of frame (half the view ends before him); Dan holds the stick, so his
        # single needs a wide enough view (>= 64 deg) or it becomes a giant face -> then the two-shot instead
        if not target_ok(c, w_, ra, rb): w_ = spk
        clean = sf >= (64 if w_ == "dan" else 50) and target_ok(c, w_, ra, rb)
        if kind != "PAIR" and not clean: kind = "PAIR" if ok else "S_FULL"
        if kind == "PAIR" and not ok: kind = "S_WIDE" if clean else ("PAIR" if (dok and aok) or pair_gap(c, ra, rb) > 0 else "S_FULL")   # r3: no edge-cropped singles
        # r6 (Dan 2026-11-26): no close singles at all ("too close on our faces... feels low quality"); when we zoom, frame both of us a little tighter
        zoom = kind not in ("PAIR", "S_FULL")      # r6: where a close single used to be, a slightly tighter two-shot
        if zoom: kind = "PAIR" if (ok or (dok and aok) or pair_gap(c, ra, rb) > 0) else "S_FULL"
        if kind == "PAIR":
            dan(c, ra, nn, tt, "FULL", who="pair"); prev = "PAIR"
            if zoom and ok: shots[-1]["hu0"] = 2.2; shots[-1]["hu1"] = 2.16; shots[-1]["zoom"] = True
            g_ = [r[5] for r in _win(_PG, c, ra, rb) if len(r) > 5]; g90 = float(np.percentile(g_, 90)) if g_ else 0.0
            if 64 < g90 <= 82: shots[-1]["hu0"] = round(min(shots[-1]["hu0"] + (g90 - 64) * .012, 2.62), 3); shots[-1]["hu1"] = round(shots[-1]["hu0"] - .05, 3)   # never past 2.62: wider bends the frame into a bowl (qa/r3_gaps.jpg)   # r3: wider apart -> zoom out, both centred
        elif kind == "S_FULL":      # far apart and no clean single: the speaker full body, centred, a tighter width so the other man stays off the edge
            sh_ = spk if target_ok(c, spk, ra, rb) else ("dan" if dok else ("ash" if aok else "all"))
            dan(c, ra, nn, tt, "FULL", who=sh_); shots[-1]["hu0"] = 1.95; shots[-1]["hu1"] = 1.9; prev = "S_FULL"
        else:
            f0 = sf if kind == "S_WIDE" else max(sf - 6, 50)
            prev = dan(c, ra, nn, tt, "WIDE" if kind == "S_WIDE" else "MEDIUM", who=w_, extra=dict(fov0=round(f0, 1), fov1=round(f0 - (3 if nn > 4 * FPS else 0), 1), head0=.44, head1=.44, nofit=True, glide=False))

# ---- cutaways replace frames
def cut_at(T):
    """split the shot that contains timeline time T into two at the nearest frame; returns index of the shot starting at T"""
    for i, sh in enumerate(shots):
        k = int(round((T - sh["t0"]) * FPS))
        if 0 < k < sh["n"]:
            a = dict(sh); b = dict(sh)
            a["n"] = k; b["k0"] = sh.get("k0", 0) + k; b["n"] = sh["n"] - k; b["t0"] = round(sh["t0"] + k / FPS, 4)
            a.setdefault("nf", sh.get("nf", sh["n"])); b.setdefault("nf", sh.get("nf", sh["n"]))
            if "nf" not in sh: a["nf"] = b["nf"] = sh["n"]
            shots[i:i + 1] = [a, b]; return i + 1
        if k == 0: return i
    return len(shots)
CUT = F.cutaways(); used = 0
# a cutaway that runs into the next one ends where the next begins (back-to-back, never skipped)
_tf = [round(c[0] * FPS) for c in CUT]
CUT = [(_tf[k] / FPS, (min(round((T + d) * FPS), _tf[k + 1]) if k + 1 < len(CUT) else round((T + d) * FPS)) / FPS - _tf[k] / FPS, src, force) for k, (T, d, src, force) in enumerate(CUT)]
CUT = [c for c in CUT if c[1] >= .8]
for T, d, src, force in CUT:
    # snap to the frame grid, never on a beat window, never over a mute picture beat
    E = round((T + d) * FPS) / FPS
    if in_beat(T, E) and not force: print("skip cutaway (beat)", round(T, 2), src); continue
    i = cut_at(T); j = cut_at(E)
    if any(s["mode"] != "dan" for s in shots[i:j]): print("skip cutaway (over picture beat)", round(T, 2), src); continue
    n = sum(s["n"] for s in shots[i:j])
    if src[0] == "broll": new = dict(mode="broll", key=src[1], ss=src[2], n=n, t0=round(T, 4))
    elif src[0] == "file": new = dict(mode="broll", file=src[1], ss=src[2], n=n, t0=round(T, 4))
    elif src[0] == "tunnel": new = tunnel_shot(src[1], n, round(T, 4))
    elif src[0] == "card":
        new = dict(mode="card", n=n, t0=round(T, 4), inner=dict(mode="fixed", clip=src[1], a=src[2], yaw0=(round(tyaw(src[2]), 1) if src[1] == "12" else src[3]), yaw1=(round(tyaw(src[2]), 1) - 2 if src[1] == "12" else src[3] - 3), pitch=src[4], fov0=100, fov1=90, ease=(0, 1), lift=1.3))
    elif src[0] == "turn":     # v2b (Dan: "rather a hard cut than long pans"): hard cut to the real view, held with a slight drift, hard cut back
        new = dict(mode="look", n=n, t0=round(T, 4), yaw=src[1], pitch=src[2], fov=src[3])
        if len(src) > 4: new.update(yaw_end=src[4], fov_end=src[5])      # v2j: a designed held move (shop)
    else: new = dict(mode="pov", clip=src[1], n=n, t0=round(T, 4), pitch=src[2], fov=src[3])
    shots[i:j] = [new]; used += d

# ---- shots under half a second merge into a neighbour (they read as flashes)
k = 0
while k < len(shots):
    s = shots[k]
    if s["n"] < 15 and s["mode"] == "dan" and k > 0 and shots[k - 1]["mode"] == "dan" and shots[k - 1]["clip"] == s["clip"] \
       and abs(shots[k - 1]["a"] + (shots[k - 1].get("k0", 0) + shots[k - 1]["n"]) / FPS - (s["a"] + s.get("k0", 0) / FPS)) < .002:
        shots[k - 1]["n"] += s["n"]; shots.pop(k); continue
    k += 1

# ---- resolve sources, pov clips, beat offsets
for i, sh in enumerate(shots):
    sh["file_out"] = f"full/shots/{i:03d}.mp4"
    if sh["mode"] == "broll":
        if "key" in sh:
            m = BR[sh["key"]]; sh["src"] = m["file"]; sh["src_fps"] = m["fps"]; sh["grade"] = GRADE.get(sh["key"], "")
            lo, hi = m["usable_window_s"]; sh["ss"] = float(min(max(sh["ss"], lo), max(lo, hi - sh["n"] / FPS - .05)))
        else: sh["src"] = sh.pop("file"); sh["grade"] = ",eq=contrast=1.12:saturation=1.14:gamma=0.97" if "IPHONE" in sh["src"] else ""     # Temple: the iPhone clips are flat
        if any(k_ in sh["src"] for k_ in ("IMG_0248", "IMG_0249", "IMG_0256")): sh["grade"] = ROOF      # r6 (Dan): the carved roofs were too dark to see
    if sh["mode"] == "pov":
        sh["pv"] = 2                                  # pov version: fixed direction
        # the view Dan is looking at, from the clip and moment under the cut
        mid = sh["t0"] + sh["n"] / FPS / 2
        seg = next((s for s in segs if s["kind"] == "say" and s["t0"] <= mid < s["t0"] + s["n"] / FPS), None)
        if seg is None:   # wordless beat: borrow the moment just before it
            seg = max((s for s in segs if s["kind"] == "say" and s["t0"] < sh["t0"]), key=lambda s: s["t0"])
            sh["clip"] = seg["clip"]; sh["a"] = round(seg["b"] - .2, 4)
        else: sh["clip"] = seg["clip"]; sh["a"] = round(seg["a"] + (sh["t0"] - seg["t0"]), 4)
        sh["a"] = max(sh["a"], 0.0)
    if sh["mode"] == "look":
        seg = next((s for s in segs if s["kind"] == "say" and s["t0"] <= sh["t0"] + .01 < s["t0"] + s["n"] / FPS), None)
        y_, p_, f_ = sh.pop("yaw"), sh.pop("pitch"), sh.pop("fov")
        ye, fe = sh.pop("yaw_end", y_ + 3.0), sh.pop("fov_end", f_ - 4)
        sh.update(mode="fixed", clip=seg["clip"], a=round(seg["a"] + (sh["t0"] - seg["t0"]), 4), yaw0=y_, yaw1=ye, pitch=p_, fov0=f_, fov1=fe, ease=(0, 1), size="LOOK")
    # PROJECT: Shanghai-only locks: the stall view tracked by shop_track.py, the dark tunnel clip lifted
    if sh["mode"] == "fixed" and sh.get("clip") == "08" and abs(sh["a"] - 39.72) < .05: sh["trk"] = "full/qa/shop_track.json"   # v2j: the held stall view, locked
    if sh["mode"] in ("dan", "fixed") and sh.get("clip") == "12" and "lift" not in sh: sh["lift"] = 1.35
    if sh["mode"] == "dan":
        T0 = sh["t0"] - sh.get("k0", 0) / FPS        # timeline time of the parent shot's frame 0
        sh["offs"] = [[round(a - T0, 3), round(b - T0, 3), f] for a, b, f in OFFS if a < sh["t0"] + sh["n"] / FPS and sh["t0"] < b]
# v2c QA: no flash frames - a shot shorter than 6 frames left between two cutaways is absorbed by the shot before it
_m = []
for sh in shots:
    if _m and sh["n"] < 12: _m[-1]["n"] += sh["n"]
    else: _m.append(sh)
if _m and _m[0]["n"] < 12 and len(_m) > 1: _m[1]["n"] += _m[0]["n"]; _m[1]["t0"] = _m[0]["t0"]; _m = _m[1:]
shots[:] = _m
# v2c QA (Dan: no pans that leave him out of frame): where the smoothed path falls far behind him, follow tighter
import numpy as _np, reframe as _R
for sh in shots:
    if sh["mode"] != "dan" or not (sh.get("proj") == "stereo" or sh.get("glide")): continue
    full = sh.get("proj") == "stereo"; tg, Yc, Pc, FWc = _R.camera_path(sh["clip"]); Ys = _R.glide(sh["clip"], 28.0 if full else 14.0)[0]
    ix = [int(_np.clip(round((sh["a"] + (k + sh.get("k0", 0)) / FPS + 1) / 0.01), 0, len(tg) - 1)) for k in range(sh["n"])]
    if max(abs(Ys[j] - Yc[j]) for j in ix) > (22 if full else 14): sh["lag"] = 12.0 if full else 8.0

# r3 (Dan 2026-11-25, 9:33 / 11:40 / 15:48 / 20:48): no follow-pans. Every 360 shot holds still, framed on the middle of its
# subject's travel ("stabilize the camera right where it was"). When the subject drifts further than the frame tolerates,
# the shot gets a clean picture cut to a new held framing with a different size - never a pan. Vertical framing is held too,
# at the highest head position in the piece (headroom never lost).
OVR = [("05", 544.0, 557.0, 134.0)]
YSHIFT = {("05", 339.69): 0.0, ("06", 181.003): 0.0, ("06", 237.913): 0.0}   # r6: qa/r6/edgefix.jpg (5:39, 12:46, 13:42)          # (clip, raw from, raw to, centre yaw): Dan + Ash at the statue (9:33)
LIM_FULL, LIM_RECT, MINF, STILL = 40.0, 16.0, 75, 4.0      # FULL frame is ~180 deg wide: +-20 deg of drift reads as people moving, not the camera; pieces >= 2.5 s
def _ix(sh, k): return int(_np.clip(round((sh["a"] + (k + sh.get("k0", 0)) / FPS + 1) / 0.01), 0, 10 ** 9))
_L = []
_solo_i = [0]
for sh in shots:
    if sh["mode"] != "dan": _L.append(sh); continue
    if sh["clip"] in SOLO_DAN:
        # r4 (Dan 8:20/8:36): in his solo truths Dan is centred the whole time, even while he turns - a smooth follow on him
        # (no held lock: the stick turns with him), one natural FULL width (no bowl, no 112-deg rect stretch), no flash sizes
        x = {k: v for k, v in sh.items() if k not in ("lock", "glide", "gv", "fov0", "fov1")}
        short = sh["n"] < 1.5 * FPS
        if not short: _solo_i[0] += 1
        hu = 2.3 if _solo_i[0] % 2 else 2.48
        x.update(proj="stereo", size="FULL", fov0=0, fov1=0, hu0=hu, hu1=round(hu - .04, 3), head0=.36, head1=.36, hroom=22, ease=[0, 1], lag=5.0, who="all", nb=1)   # r6 nb: no synthetic pan blur (Dan 8:20)
        _L.append(x); continue
    full = sh.get("proj") == "stereo"; who = sh.get("who", "all"); tg, Yc, Pc, FWc = _R.camera_path(sh["clip"], who)
    n = sh["n"]; ix = [min(_ix(sh, k), len(tg) - 1) for k in range(n)]
    pr = [_R.params(sh, k) for k in range(n)]
    Ysm = _R.gs(Yc, 0.5); ys = _np.array([Ysm[j] for j in ix]) if full else _np.array([p_[0] for p_ in pr])     # the travel, not the jitter
    LIM = LIM_FULL if full else LIM_RECT; cuts = [0]; s0 = 0
    for k in range(1, n):
        if ys[s0:k + 1].max() - ys[s0:k + 1].min() > LIM and k - s0 >= MINF: cuts.append(k); s0 = k
    if n - cuts[-1] < MINF and len(cuts) > 1: cuts.pop()
    cuts.append(n)
    for (c_, r_) in YSHIFT:                  # r6: these held pieces lose a face at one end - two held framings instead of one
        for q0, q1 in list(zip(cuts[:-1], cuts[1:])):
            if sh["clip"] == c_ and abs(sh["a"] + (sh.get("k0", 0) + q0) / FPS - r_) < .05 and q1 - q0 >= 60: cuts.insert(cuts.index(q1), q0 + (q1 - q0) // 2)
    for j, (q0, q1) in enumerate(zip(cuts[:-1], cuts[1:])):
        x = dict(sh); x["n"] = q1 - q0; x["k0"] = sh.get("k0", 0) + q0; x["nf"] = sh.get("nf", sh["n"]); x["t0"] = round(sh["t0"] + q0 / FPS, 4)
        seg_y = ys[q0:q1]; yl = float((seg_y.max() + seg_y.min()) / 2)
        if full and sh["clip"] not in SOLO_DAN:     # two people: centre on the real midpoint of Dan and Ash (identity tracks), not the
            ta_ = sh["a"] + x["k0"] / FPS; st_ = _OFF[sh["clip"]]["start"]   # pair track, which a carved statue's face can pull aside
            dd = [r[1] for r in _TD if r[1] is not None and st_ + ta_ <= r[0] <= st_ + ta_ + x["n"] / FPS]
            aa = [r[1] for r in _TA if r[1] is not None and st_ + ta_ <= r[0] <= st_ + ta_ + x["n"] / FPS]
            def _cm(v): v = _np.radians(v); return float(_np.degrees(_np.arctan2(_np.sin(v).mean(), _np.cos(v).mean())))
            if len(dd) >= 2 and len(aa) >= 2 and abs(((_cm(aa) - _cm(dd) + 180) % 360) - 180) <= 82:     # > 82 deg apart = a stranger or a statue read as Ash: keep the planned path
                def _cm(v): v = _np.radians(v); return float(_np.degrees(_np.arctan2(_np.sin(v).mean(), _np.cos(v).mean())))
                md, ma = _cm(dd), _cm(aa); gap = ((ma - md + 180) % 360) - 180; mid = md + gap / 2
                yl = mid + 360 * round((yl - mid) / 360); x["who"] = "pair" if (x.get("who") == "all" or sh.get("hu0", 2.4) < 2.0) else x.get("who")   # r3: the old edge-cropping singles become the centred two-shot
                if x.get("who") == "pair" and abs(gap) > 64: x["hu0"] = round(max(x["hu0"], min(2.4 + (abs(gap) - 64) * .012, 2.62)), 3); x["hu1"] = round(x["hu0"] - .05, 3)
        for c_, r0_, r1_, y_ in OVR:                # hand-measured centres where the face tracks were fooled (qa/r3_breath.jpg)
            if sh["clip"] == c_ and r0_ <= sh["a"] + x["k0"] / FPS < r1_: yl = y_; x["who"] = "pair"
        if full and sh["clip"] not in SOLO_DAN and x["hu0"] < 2.26 and not (sh.get("r4tight") or sh.get("zoom")): x["hu0"] = 2.4 if j % 2 == 0 else 2.6; x["hu1"] = round(x["hu0"] - .05, 3)   # r3: no tight conversation frames (Dan: zoom out, both of us)
        if full:
            if sh["clip"] in SOLO_DAN: x["hu0"] = round(x["hu0"] + .3, 3); x["hu1"] = round(x["hu1"] + .3, 3)    # Dan solo: smaller in frame (Dan r2 "zoom out a little")
            tops = [p_[2][2] + p_[2][1] / 2 for p_ in pr[q0:q1]]
            tz = sh.get("r4tight") or sh.get("zoom")
            if j % 2: x["hu0"] = round(min(x["hu0"] + (.12 if tz else .2), 2.62 if sh["clip"] not in SOLO_DAN else 2.7), 3); x["hu1"] = round(min(x["hu1"] + (.12 if tz else .2), 2.58 if sh["clip"] not in SOLO_DAN else 2.65), 3)
            if sh["clip"] not in SOLO_DAN:      # r6 floor: never closer than the zoom two-shot (2.2) / the normal two-shot (2.25)
                fl = 2.2 if tz else 2.25
                if x["hu0"] < fl: x["hu0"] = fl; x["hu1"] = round(fl - .04, 3)
            x["lock"] = [round(yl, 3), round(float(max(tops)) + (.1 if j % 2 else 0), 4)]
            for (c_, r_), d_ in YSHIFT.items():      # r6 (Dan: no half faces): Dan walks in from the left edge at these held pieces
                if sh["clip"] == c_ and abs(sh["a"] + x["k0"] / FPS - r_) < .05 and d_: x["lock"][0] = round(x["lock"][0] + d_, 3)
        else:
            if j % 2: x["fov0"] = round(sh["fov0"] + 7, 1); x["fov1"] = round(sh["fov1"] + 7, 1)
            x["lock"] = [round(yl, 3), round(float(_np.median([p_[1] for p_ in pr[q0:q1]])), 3)]
        _L.append(x)
print("r3 lock:", sum(1 for s_ in _L if "lock" in s_), "held pieces from", sum(1 for s_ in shots if s_["mode"] == "dan"), "360 shots ->", len(_L), "shots")
shots[:] = _L
import hashlib
for sh in shots:      # content-addressed: a shot is re-rendered only when its own parameters change
    key = {k: v for k, v in sh.items() if k not in ("t0", "file_out", "size")}
    sh["file_out"] = "full/shots/" + hashlib.md5(json.dumps(key, sort_keys=True).encode()).hexdigest()[:14] + ".mp4"
os.makedirs("full/shots", exist_ok=True)
json.dump(shots, open("full/shots.json", "w"), indent=1)
N = sum(s["n"] for s in shots); NE = round(F.EDL["dur"] * FPS)
modes = {}
for s in shots: modes[s["mode"]] = modes.get(s["mode"], 0) + s["n"]
print("shots", len(shots), "frames", N, "edl frames", sum(s["n"] for s in segs), {k: round(v / FPS, 1) for k, v in modes.items()})
assert N == sum(s["n"] for s in segs)
