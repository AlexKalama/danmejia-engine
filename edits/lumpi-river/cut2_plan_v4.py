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
 (1089.8, "the first is like you're there you're thinking but you have a little bit of concentration i mean"), (1095.3, "a bit like how these"),
 (1103.9, "they want to really go deep how these levels of samadhi concentration work"), (1115.5, "right"), (1118.9, "you'll be lucky to get even a moment of stillness"),
 (1124.0, "you know"), (1125.0, "right"), (1126.2, "you know the ocean"), (1139.0, "like|one topic"), (1145.8, "this is zero right yeah"), (1147.9, "you know"),
 (1178.1, "you know"), (1185.2, "right"), (1188.8, "you know"), (1248.0, "you see"), (1249.0, "obviously"), (1257.5, "at least not so many"), (1277.9, "little pauses"),
 (1282.1, "i think this is really interesting because"), (1300.4, "actually what i'm saying is"), (1307.8, "it has to unwind"), (1366.6, "we start to get little pauses"), (1376.4, "yeah"),
 (1389.3, "but that is still level zero it's still level one now"), (1405.2, "what's the name upakara samadhi"), (1410.7, "kanika samadhi"),
 (1422.5, "so already even just this just these brief moments of stillness you're already having some inner experiences at this point"), (1432.9, "so little with these little levels of stillness"),
 (1449.9, "some of you felt heavy yesterday like weird"), (1462.6, "you get all sorts of weird effects"), (1463.8, "yeah"), (1481.3, "but then you start to gain"),
 (1548.4, "i don't know how this is coming towards level three i said level two would be three to five minutes of stillness"), (1570.6, "or something like that"),
 (1604.2, "^upachara samadhi"), (1605.3, "you're getting close to it basically is what he's saying"), (1614.6, "i said"), (1635.2, "the third one"), (1642.3, "it's really that"), (1649.0, "but yeah"),
 (1659.9, "is that what it means"), (1680.4, "for a long period of time"), (1686.4, "yeah"), (1690.6, "now i have a guide"), (1700.1, "so for me understanding these is like okay i know i have to see"),
 (1711.5, "that i'm just"), (1546.9, "is it still level one"), (1716.4, "then they're just like wow"), (1724.0, "because i'm just like"),
 (1743.6, "like"), (1757.7, "it just cannot compare"), (1783.0, "normally only for the monks or"), (1878.7, "why would you tell them what they can do to keep going deeper"), (1886.8, "what would you tell them"),
 (1893.9, "from a nap"), (1926.5, "honestly"),
 (1976.0, "is find a deep"), (1992.6, "okay amazing i hope you guys helped"), (2012.5, "like"), (2029.9, "is like they"),
]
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
# energy on the concatenated timeline (voice_raw2 = raw 0-41 + raw 1076-2070)
def p_of(raw): return raw if raw < 40.5 else raw - 1036.0
w_ = wave.open("voice_raw2.wav"); y = np.frombuffer(w_.readframes(w_.getnframes()), dtype=np.int16).astype(np.float32) / 32768; w_.close()
H = int(0.005 * SR); E = np.sqrt(np.convolve(y ** 2, np.ones(H) / H, mode="same"))[::H]
def quiet(lo, hi):
    a, b = int(max(lo, 0) * SR / H), int(hi * SR / H) + 1
    if b <= a: return lo
    return float(np.argmin(E[a:b]) * H / SR + lo) if False else float((a + int(np.argmin(E[a:b]))) * H / SR)
# split runs further where a long natural pause sits inside them
PA = []    # (a, b, pad) in proxy seconds
for r in runs:
    seg = [r[0]]
    for a, b in zip(r, r[1:]):
        g = ALL[b]["s"] - ALL[a]["e"]
        if g > 0.5: PA.append(seg); seg = [b]
        else: seg.append(b)
    PA.append(seg)
spans = []
for k, seg in enumerate(PA):
    fw, lw = ALL[seg[0]], ALL[seg[-1]]
    pv = ALL[seg[0] - 1] if seg[0] else None; nx = ALL[seg[-1] + 1] if seg[-1] + 1 < len(ALL) else None
    ps, pe = p_of(fw["s"]), p_of(lw["e"])
    a = quiet(ps - min(0.10, max(0.04, (fw["s"] - pv["e"]) if pv else 0.10)), ps + 0.015)
    room = (nx["s"] - lw["e"]) if nx else 0.2
    b = quiet(pe + min(0.03, max(room, 0) * .5), pe + max(0.05, min(0.17, room))) if room > 0.02 else quiet(pe - 0.02, pe + 0.05)     # keep the natural tail of the word
    if pv and pv.get("pseudo"): q = p_of(pv["e"]); a = max(a, quiet(q - 0.02, q + 0.05))
    if nx and nx.get("pseudo"): q = p_of(nx["s"]); b = min(b, quiet(q - 0.05, q + 0.02))
    if b <= a + 0.02: b = a + 0.02
    spans.append(dict(a=a, b=b, first=seg[0], last=seg[-1]))
# ---- pauses between spans: natural but tight. pad = muted lead-in taken from the source just before the span
out = []; t = 0.0; words = []
for k, sp in enumerate(spans):
    pad = 0.0
    if k:
        prev = ALL[spans[k - 1]["last"]]; orig_gap = ALL[sp["first"]]["s"] - prev["e"]
        contiguous = sp["first"] == spans[k - 1]["last"] + 1
        if contiguous: pad = min(0.8, 0.32 + 0.25 * max(0.0, orig_gap - 0.5))            # a natural pause that was only shortened
        elif re.search(r"[?]$", prev["text"]): pad = 0.42
        elif re.search(r"[.!]$", prev["text"]): pad = 0.30
        elif re.search(r"[,;:]$", prev["text"]): pad = 0.14
        else: pad = 0.28 if (ALL[sp["first"]]["text"][:1].isupper() and ALL[sp["first"]]["n"] != "i") else 0.05
    a = sp["a"] - pad; b = sp["b"]
    t1 = t + (b - a); f0 = round(t * FPS); f1 = round(t1 * FPS); af = round(a * FPS); bf = af + (f1 - f0)
    out.append(dict(a=round(a, 4), b=round(b, 4), mute=round(pad, 4), t0=round(t, 4), f0=f0, f1=f1, af=af, bf=bf))
    for i in range(sp["first"], sp["last"] + 1):
        w = ALL[i]
        if w["keep"] and w["n"]:
            ps, pe = p_of(w["s"]), p_of(w["e"])
            st_ = min(max(t + ps - a, t + pad), t1 - 0.04); en_ = min(max(t + min(pe, b) - a, st_ + 0.04), t1)
            words.append(dict(text=w["text"], start=round(st_, 3), end=round(en_, 3), src=round(w["s"], 3)))
    t = t1
json.dump(dict(spans=out, words=words, dur=round(t, 4)), open("cut2.json", "w"), indent=0)
print("spans", len(out), "body", round(t, 1), "s (", round(t / 60, 2), "min ) words", len(words))
print("OPEN:", " ".join(w["text"] for w in words[:60]))
EOF_MARK = 0
