"""v2 editorial cut: a clean opening (Dan introduces Lumpi River), then raw 18:00->34:18 with fillers, repeats, restarts and tangents removed at word level.
Boundaries snap to the quietest 5 ms near each word edge. Sources live on one 'proxy2' timeline: p = raw (raw < 40 s) or p = raw - 1036 (raw >= 1076 s).
Output cut2.json: spans {a,b (proxy seconds), mute (seconds of muted lead-in), t0, af, bf}, words in body time."""
import json, re, wave
import numpy as np
FPS = 30; SR = 48000
d = json.load(open("raw_transcript.json"))
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower())
ALL = []
for s in d["segments"]:
    for w in s["words"]:
        n = norm(w["w"])
        if n or w["w"].strip(): ALL.append(dict(text=w["w"].strip(), n=n, s=w["s"], e=w["e"], keep=False))
def idx_of(seq, t, span=8.0):
    back = 0.25 if seq.startswith("^") else 1.5; seq = seq.lstrip("^").split()
    for i in range(len(ALL) - len(seq) + 1):
        if t - back <= ALL[i]["s"] <= t + span:
            j = i; k = 0; got = []
            while k < len(seq) and j < len(ALL):
                if ALL[j]["n"] == "": j += 1; continue
                if ALL[j]["n"] != seq[k]: break
                got.append(j); j += 1; k += 1
            if k == len(seq): return got
    return None
# ---- what stays
def keep_range(t0, t1):
    for w in ALL:
        if t0 <= w["s"] < t1: w["keep"] = True
first = idx_of("today is a really special day", 3.0); lastw = idx_of("gone so much better", 14.0)
assert first and lastw
for i in range(first[0], lastw[-1] + 1): ALL[i]["keep"] = True
keep_range(1080.0, 2058.45)
CUTS = [
 (1089.8, "the first is like you're there you're thinking but you have a little bit of concentration i mean"), (1103.9, "they want to really go deep how these levels of samadhi concentration work"), (1115.5, "right"), (1118.9, "you'll be lucky to get even a moment of stillness"),
 (1124.0, "you know"), (1125.0, "right"), (1126.2, "you know the ocean"), (1139.0, "like|one topic"), (1145.8, "this is zero right yeah"), (1147.9, "you know"),
 (1178.1, "you know"), (1185.2, "right"), (1188.8, "you know"), (1248.0, "you see"), (1249.0, "obviously"), (1277.9, "little pauses"),
 (1282.1, "i think this is really interesting because"), (1300.4, "actually what i'm saying is"), (1307.8, "it has to unwind"), (1366.6, "we start to get little pauses"), (1376.4, "yeah"),
 (1389.3, "but that is still level zero it's still level one now"), (1410.7, "kanika samadhi"),
 (1422.5, "so already even just this just these brief moments of stillness you're already having some inner experiences at this point"), (1432.9, "so little with these little levels of stillness"),
 (1449.9, "some of you felt heavy yesterday like weird"), (1462.6, "you get all sorts of weird effects"), (1463.8, "yeah"), (1481.3, "but then you start to gain"),
 (1548.4, "i don't know how this is coming towards level three i said level two would be three to five minutes of stillness"), (1570.6, "or something like that"),
 (1604.2, "^upachara samadhi"), (1605.3, "you're getting close to it basically is what he's saying"), (1614.6, "i said"), (1635.2, "the third one"), (1642.3, "it's really that"), (1649.0, "but yeah"),
 (1659.9, "is that what it means"), (1680.4, "for a long period of time"), (1686.4, "yeah"), (1690.6, "now i have a guide"), (1700.1, "so for me understanding these is like okay i know i have to see"),
 (1546.9, "is it still level one"), (1743.6, "like"), (1757.7, "it just cannot compare"), (1878.7, "why would you tell them what they can do to keep going deeper"), (1886.8, "what would you tell them"),
 (1893.9, "from a nap"), (1926.5, "honestly"),
 (1976.0, "is find a deep"), (1992.6, "okay amazing i hope you guys helped"), (2012.5, "like"), ]
fail = []
for t, ph in CUTS:
    cutpart = ph.lstrip("^").split("|")[0]; g = idx_of(ph.replace("|", " "), t)
    if not g: fail.append((t, ph[:40])); continue
    for i in g[:len(cutpart.split())]: ALL[i]["keep"] = False
# fillers the first transcript never saw (confirmed by later decodes): pseudo-words that force a splice exactly around them
for ra, rb in json.load(open("extra_cuts.json")):
    ALL.append(dict(text="", n="x", s=ra, e=rb, keep=False, pseudo=True))
for p_ in [w for w in ALL if w.get("pseudo")]:           # first-pass word times smear across a filler it never saw: such words really come after it
    for w in ALL:
        if w.get("pseudo") or not w["keep"]: continue
        c_ = (w["s"] + w["e"]) / 2
        if p_["s"] <= c_ <= p_["e"]: d_ = max(.12, min(w["e"] - w["s"], .4)); w["s"] = p_["e"] + .001; w["e"] = w["s"] + d_
ALL.sort(key=lambda w: w["s"])
print("phrases cut:", len(CUTS) - len(fail), "failed:", fail)
# ---- runs of contiguous kept words
K = [i for i, w in enumerate(ALL) if w["keep"]]
runs = []; cur = [K[0]]
for a, b in zip(K, K[1:]):
    if b == a + 1: cur.append(b)
    else: runs.append(cur); cur = [b]
runs.append(cur)
# ---- cut on the waveform, not on the transcript: Whisper word times smear, so every boundary goes into a real silence measured from the cleaned voice
def p_of(raw): return raw if raw < 40.5 else raw - 1036.0
w_ = wave.open("voice2_clean.wav"); y = np.frombuffer(w_.readframes(w_.getnframes()), dtype=np.int16).astype(np.float32) / 32768; w_.close()
H = int(0.01 * SR); E = np.sqrt(np.convolve(y ** 2, np.ones(H) / H, mode="same"))[::H]; DB = 20 * np.log10(E + 1e-7)
HI, LO = -54.0, -62.0; on = DB > LO; regs = []; i_ = 0; n_ = len(on)
while i_ < n_:
    if on[i_]:
        k_ = i_
        while k_ < n_ and on[k_]: k_ += 1
        if DB[i_:k_].max() > HI: regs.append([i_, k_])
        i_ = k_
    else: i_ += 1
mg = []
for r in regs:
    if mg and r[0] - mg[-1][1] < 9: mg[-1][1] = r[1]         # closes gaps under 90 ms (inside words)
    else: mg.append(r)
REG = [(a * H / SR, b * H / SR) for a, b in mg if b - a >= 7]; GAPS = [(REG[i][1], REG[i + 1][0]) for i in range(len(REG) - 1)]
print("speech regions", len(REG), "silences", len(GAPS))
def quiet(lo, hi):
    a, b = int(max(lo, 0) * 100), int(hi * 100) + 1
    return lo if b <= a else (a + int(np.argmin(E[a:b]))) / 100
def gap_near(T, back, fwd, minL=.06):
    best = None; bd = 9
    for gs, ge in GAPS:
        if ge - gs < minL or ge < T - back or gs > T + fwd: continue
        d = 0 if gs <= T <= ge else min(abs(gs - T), abs(ge - T))
        if d < bd: bd = d; best = (gs, ge)
    return best
# who is speaking changes here (raw seconds): these joins get a clear beat
TURNS = [1111.6, 1279.1, 1300.0, 1401.5, 1408.0, 1463.8, 1471.5, 1599.9, 1602.3, 1654.6, 1662.5, 1686.4, 1727.4, 1809.2, 1870.3, 1888.2, 1992.6, 2056.3, 2057.7]
def is_turn(ta, tb): return any(ta - .35 <= x <= tb + .35 for x in TURNS)
unsafe = []; spans = []
for r in runs:
    fw, lw = ALL[r[0]], ALL[r[-1]]
    pv = ALL[r[0] - 1] if r[0] else None; nx = ALL[r[-1] + 1] if r[-1] + 1 < len(ALL) else None
    ps, pe = p_of(fw["s"]), p_of(lw["e"])
    T = p_of(pv["e"]) if pv is not None and pv.get("pseudo") else ps; g = gap_near(T, .18 if pv is not None and pv.get("pseudo") else .35, .3)
    if g: a = max(g[1] - .025, g[0])
    else: a = quiet(T - .08, T + .03); unsafe.append(("start", round(fw["s"], 2), fw["text"]))
    T = p_of(nx["s"]) if nx is not None and nx.get("pseudo") else pe; g = gap_near(T, .55, .22)
    if g and g[0] > ps + .03: b = g[0] + min(.05, (g[1] - g[0]) * .4)
    else: b = quiet(T - .03, T + .05); unsafe.append(("end", round(lw["e"], 2), lw["text"]))
    if b - a < .2: unsafe.append(("tiny span dropped", round(fw["s"], 2), fw["text"])); continue
    # long silences inside the run: keep them natural but consistent
    cuts_in = [(gs, ge) for gs, ge in GAPS if gs > a + .05 and ge < b - .05 and ge - gs > .55]
    pts = [a]
    for gs, ge in cuts_in:
        L = ge - gs; keep = .55 if is_turn(gs + 1036, ge + 1036) and gs > 40.5 else min(.72, .4 + .3 * (L - .55)); pts += [gs + keep / 2, ge - keep / 2]
    pts.append(b)
    for q in range(0, len(pts), 2): spans.append(dict(a=pts[q], b=pts[q + 1], run0=r[0], run1=r[-1], first_in_run=q == 0))
print("boundaries with no clean silence:", unsafe)
# ---- pauses between edits
out = []; t = 0.0; words = []; kept = [w for w in ALL if w["keep"] and w["n"]]; pad_log = []
def first_kept_at(sp): return ALL[sp["run0"]]
for k, sp in enumerate(spans):
    pad = 0.0
    if k and sp["first_in_run"]:
        prev = ALL[spans[k - 1]["run1"]]; fw = ALL[sp["run0"]]; rawa = sp["a"] + (1036 if sp["a"] > 40.5 else 0)
        if is_turn(rawa - .3, rawa + .3): pad = .55
        elif re.search(r"[?]$", prev["text"]): pad = .45
        elif re.search(r"[.!]$", prev["text"]): pad = .3
        elif re.search(r"[,;:]$", prev["text"]): pad = .16
        else: pad = .3 if (fw["text"][:1].isupper() and fw["n"] != "i") else .07
    a = sp["a"] - pad; b = sp["b"]
    t1 = t + (b - a); f0 = round(t * FPS); f1 = round(t1 * FPS); af = round(a * FPS); bf = af + (f1 - f0)
    out.append(dict(a=round(a, 4), b=round(b, 4), mute=round(pad, 4), t0=round(t, 4), f0=f0, f1=f1, af=af, bf=bf)); sp["t"] = t; sp["t1"] = t1; sp["pad"] = pad; t = t1
for w in kept:
    ps, pe = p_of(w["s"]), p_of(w["e"])
    c_ = [sp for sp in spans if sp["a"] - .02 <= ps < sp["b"]]
    sp = c_[0] if c_ else min(spans, key=lambda x: min(abs(x["a"] - ps), abs(x["b"] - ps)))
    st_ = min(max(sp["t"] + sp["pad"] + (ps - sp["a"]), sp["t"] + sp["pad"]), sp["t1"] - .04); en_ = min(max(sp["t"] + sp["pad"] + (min(pe, sp["b"]) - sp["a"]), st_ + .04), sp["t1"])
    words.append(dict(text=w["text"], start=round(st_, 3), end=round(en_, 3), src=round(w["s"], 3)))
words.sort(key=lambda x: x["src"])
json.dump(dict(spans=out, words=words, dur=round(t, 4)), open("cut2.json", "w"), indent=0)
print("spans", len(out), "body", round(t, 1), "s (", round(t / 60, 2), "min ) words", len(words))
print("OPEN:", " ".join(w["text"] for w in words[:60]))
EOF_MARK = 0
