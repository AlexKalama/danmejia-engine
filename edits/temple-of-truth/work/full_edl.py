"""Full long-form paper edit -> word-level EDL on the cleaned voice.
Pieces are chosen by phrase (first words .. last words) from the large-v3 transcripts, then every boundary is
moved into a real silence on the waveform. A boundary that has no clean silence is never cut mid-word: the
two neighbouring pieces are merged (the dropped words stay) and the audit says so.
Out: full/edl.json (segments with timeline t0, frames, picture hints) + full/edl_audit.txt"""
import json, re, os, numpy as np, vad
FPS = 30.0; os.makedirs("full", exist_ok=True)

WORDS = {}
def words(c):
    if c not in WORDS:
        WORDS[c] = [dict(s=w[0], e=w[1], t=w[2].strip(), n=re.sub(r"[^a-z0-9]", "", w[2].lower())) for sg in json.load(open(f"tx2/{c}.json")) for w in sg["w"]]
    return WORDS[c]
def find(c, phrase, after=-1.0):
    """(first index, last index) of a phrase, matched on letters only so 'A -Maps' == 'A-Maps'"""
    W = words(c); p = re.sub(r"[^a-z0-9]", "", phrase.lower())
    for i in range(len(W)):
        if W[i]["s"] < after - .05 or not W[i]["n"] or not p.startswith(W[i]["n"]): continue
        acc = ""; j = i
        while j < len(W) and len(acc) < len(p): acc += W[j]["n"]; j += 1
        if acc == p: return i, j - 1
    if after > 0:
        r = find(c, phrase, after - 4); print(f"  note {c} '{phrase}' found at {W[r[0]]['s']:.2f} (hint {after})"); return r
    raise ValueError(f"{c}: '{phrase}' not found")

# ---------------------------------------------------------------- the paper edit
# P(clip, first words, last words, after=time hint, **opts)  opts: sec (section start), pic (picture override), tag
# R(...) raw times (approved sample section), M(...) a wordless picture beat with music only
STARTERS = {"so", "yeah", "like", "uh", "um", "okay", "ok", "well", "right"}      # Dan 2026-11-24: cut the starter words, keep the sentence
def P(c, a, b, after=-1, **o):
    i = find(c, a, after)[0]; j = find(c, b, words(c)[i]["s"])[1]
    if not o.get("fa") and not o.get("keep_start"):
        W_ = words(c)
        while i < j - 2:
            if W_[i]["n"] in STARTERS: i += 1; continue
            if W_[i]["n"] == "you" and W_[i + 1]["n"] == "know": i += 2; continue
            break
    return dict(kind="say", clip=c, i=i, j=j, s=words(c)[i]["s"], e=words(c)[j]["e"], **o)
def R(c, a, b, pause, **o): return dict(kind="raw", clip=c, s=a, e=b, pause=pause, **o)
def M(src, dur, **o): return dict(kind="mute", src=src, dur=dur, **o)

# PROJECT: the whole paper edit. Replace every row with this video's story, in order: P(clip, "first words", "last words", time hint, sec=section
# name for a new music bed, tag=name other scripts look up, pic=picture override, fa/fb=measured start/end), R(...) raw-time pieces, M(...) wordless beats.
# Tags used by other scripts: "ride" + "timelapse" (full_audio SFX), "callback" (night->day flash, full_assemble), "final", "cta" (graphics).
ED = [
 # ---- 1. Intro at the Sanctuary of Truth (Dan, 05) + the ocean (04)
 P("05", "So today is another beautiful day to be alive", "extra special day", 0, sec="intro", tag="open", fb=22.25),     # r3 (Dan 0:41): "day" ends 21.97 on the waveform, was cut at 21.70
 P("04", "This temple is amazing", "So beautiful", 89, tag="ocean", fa=89.555),     # r3: "happiness" (previous take) ends 89.54, "This" starts 89.58
 P("05", "I just wanted to ask ash", "what would you say about this bro", 21, tag="question"),
 # ---- 2. What anxiety is (05)
 P("05", "i think anxiety is for the future people", "realities into your life", 67, sec="what"),
 P("05", "the mind is a really good storyteller", "this anxiety will actually save you", 104),
 P("05", "Yeah, but yes, the anxiety will save you", "staying alive all day", 127, tag="lion"),
 P("05", "Yeah, but what about this important thing", "maybe your life depends", 147),
 P("05", "Yeah, but again, the only thing that matters is right now", "bring it into your existence", 155, tag="energy"),
 P("05", "Yeah, so we understand that everything is energy", "heavy energy", 178),
 P("05", "sit with it", "sit with it", 192),
 P("05", "people are gonna sit there and ruminate", "around the feeling", 205, tag="excite"),
 P("05", "right yeah but honestly", "actually fear", 222),
 P("05", "but it's the unknown", "you don't understand that you don't know", 232),
 # ---- 3. What to do: breathe, don't identify (05) -> TRUTH 1 (Dan says it himself)
 P("05", "so what would you tell people", "slowing down your breathing", 249, sec="do"),
 P("05", "Like, dude, everyone wants a fucking magic pill", "not going to happen a hundred percent", 266, tag="pill"),
 P("05", "and i think that one of the other good things", "a better way to reframe this", 301, tag="arising"),
 P("05", "so it's a tough one", "why am I feeling this", 331),
 P("05", "Yeah, but I think it's better instead of like", "this will pass", 345),
 P("05", "You gotta understand impermanence", "gonna pass away", 374, tag="truth1"),
 P("05", "So the best thing, just be compassionate to yourself", "Just try to be compassion", 393),
 # ---- 4. Compassion (05) -> TRUTH 2, TRUTH 3 (Dan solo at the temple, 02/03)
 P("05", "Yeah, everything is compassion", "it's going to feel pretty horrible", 402, sec="compassion", tag="punish"),
  P("05", "and i think also like this kindness", "add suffering to the other person", 431),       # r3 (Dan 8:06): Ash's compassion talk runs through, no truth cut into it
 P("05", "kindness and compassion is something that you cultivate", "takes consistency every single day", 462, tag="bike", fb=499.12),
 # r3: truths 2 + 3 together, one Dan-solo block between the compassion talk and the breath section (Dan: "arrange them naturally")
 P("02", "The second truth is that inner wisdom", "give you the peace", 31, tag="truth2", fa=31.95, fb=56.05),     # r3 (Dan 7:31): ends on "give you the peace"
 P("03", "the third truth is that everything is connected", "truth of the temple", 0, tag="truth3", fb=10.9333),     # r5 (Dan 8:50): finish "connected" + "So this is the third truth of the temple" (silence from 10.85)
 # ---- 5. The breath is the anchor (05)
 P("05", "I was having this conversation this morning", "you'll come back to Center", 498, sec="breath", fa=499.36),
 # ---- 6. The panic attack (06) -> TRUTH 4
 P("06", "Okay, so, I'm having a panic attack", "what would you say about that", 0, sec="panic", tag="panic"),
 P("06", "if you've had anxiety for a very long time", "the longer it's going to stay there", 40, tag="storm", fb=112.75),
 P("06", "and then that's when you bring your", "surrendering to the experience", 114, tag="toolbox", fa=115.97),     # r3 (Dan 11:40): the first "a hundred percent" (the stick swing) is cut; Ash runs on (no truth cut into him)
 P("06", "yeah and honestly it's just easier than you think", "That's the beauty of it", 298),
 P("06", "The thing is, you have control over everything", "a beautiful thing from", 323, fb=328.14),
 P("06", "eleanor roosevelt says", "your internal world", 334, tag="quote", fa=335.10),
 # r4 (Dan 18:56): truths 4 + 5 back to back in the scene change (temple -> garden), so neither cuts into Ash's flow
 P("03", "the fourth uh truth of the temple", "chasing all these external desires", 16.9, tag="truth4", fa=18.12, fb=38.30),
 P("03", "The fifth truth of the museum", "which is that we are all the same", 49, tag="truth5"),
 # ---- 7. Facing anxiety (07, the garden) 
 P("07", "anxiety is just this energy moving through you", "Like, why", 3, sec="facing"),
 P("07", "Because it feels uncomfortable", "surrender to life", 16, tag="control"),
 P("07", "yeah but and if you think like on a deeper level", "no I'm good I'm good", 67, tag="heart"),
 P("07", "this is the thing is a lot of people", "very, very, very powerful", 110),
 P("07", "Like, look, dude, modern medicine", "asian countries man", 176),
 P("07", "yeah this is the problem", "without delusion", 191),
 P("07", "the body will always want to heal itself", "stress is something that's learned", 215, tag="disclaimer"),
 P("07", "the thing you have to learn is also meditation", "also meditation", 246),
 P("07", "but it's it's powerful because it's the core", "with what I do for work", 257, fa=257.40, fb=263.65),     # r4 (Dan 20:16): Ash keeps one clean "with what I do for work" (exits in the 263.71 silence) before "working with nervous system regulation"
 P("07", "Working with nervous system regulation", "slowing down to go with it", 288),
 P("07", "kind of the first thing that we have", "gonna change your fucking life", 326, tag="breathkey"),
 # ---- 8. Close (08, the boardwalk)
 P("08", "So, today is another beautiful day", "see you in the next one", 0, sec="close", tag="cta"),
]

# ---------------------------------------------------------------- waveform boundaries
from edges import onset, offset, env

def pause_after(p, q):
    if q is None: return .5
    if q.get("sec"): return .62
    if q["kind"] == "mute" or p["kind"] == "mute": return .2
    last = words(p["clip"])[p["j"]]["t"] if p["kind"] == "say" else "."
    if re.search(r"[.?!]$", last): return .36
    if last.endswith(","): return .22
    return .16

# merge pieces whose shared boundary can't be cut cleanly (same clip, adjacent in the source)
items = [dict(x) for x in ED]; audit = []
for x in items:
    if x["kind"] == "say":
        x["on"], x["prev_speech"], x["ok_on"] = onset(x["clip"], x["s"]); x["off"], x["next_speech"], x["ok_off"] = offset(x["clip"], x["e"])
    elif x["kind"] == "raw": x["on"], x["off"], x["ok_on"], x["ok_off"] = x["s"], x["e"], True, True
    if x.get("fa"): x["on"], x["prev_speech"], x["ok_on"] = x["fa"] + .01, x["fa"] - .05, True
    if x.get("fb"): x["off"], x["next_speech"], x["ok_off"] = x["fb"] - .01, x["fb"] + .05, True
k = 0
while k < len(items) - 1:
    a, b = items[k], items[k + 1]
    if a["kind"] == "say" and b["kind"] == "say" and a["clip"] == b["clip"] and b["i"] == a["j"] + 1 and not b.get("sec"):
        a["j"], a["e"], a["off"], a["next_speech"], a["ok_off"] = b["j"], b["e"], b["off"], b["next_speech"], b["ok_off"]
        if b.get("fb"): a["fb"] = b["fb"]
        items.pop(k + 1); continue
    if a["kind"] == "say" and b["kind"] == "say" and a["clip"] == b["clip"] and 0 < b["s"] - a["e"] < 6 and not b.get("sec") and not (a["ok_off"] and b["ok_on"]):
        audit.append(f"MERGE {a['clip']} {a['e']:.2f}-{b['s']:.2f}: no clean silence, kept: '{' '.join(w['t'] for w in words(a['clip'])[a['j'] + 1:b['i']])}'")
        a["j"], a["e"], a["off"], a["next_speech"], a["ok_off"] = b["j"], b["e"], b["off"], b["next_speech"], b["ok_off"]
        for kk in ("tag",):
            if b.get(kk) and not a.get(kk): a[kk] = b[kk]
        items.pop(k + 1); continue
    k += 1

SAMPLE = json.load(open("sample/edl.json"))["segs"] if os.path.exists("sample/edl.json") else []   # template: R() rows snap to an approved sample cut when one exists
segs = []; T = 0.0
for k, x in enumerate(items):
    nx = items[k + 1] if k + 1 < len(items) else None; pv = items[k - 1] if k else None
    if x["kind"] == "mute":
        n = int(round(x["dur"] * FPS)); segs.append(dict(kind="mute", src=x["src"], n=n, t0=round(T, 4), tag=x.get("tag"), sec=x.get("sec"))); T += n / FPS; continue
    if x["kind"] == "raw":       # the approved sample cut, exact
        m = next((q for q in SAMPLE if q["clip"] == x["clip"] and abs(q["a"] - x["s"]) < .35), None)
        if m is None: a, b = x["s"], x["e"]
        else:
            a, b = m["a"], m["b"]; x["on"], x["off"] = m["on"], m["off"]
            if abs(x["e"] - m["b"]) > .05: b = x["off"] = x["e"]          # end moved after review (e.g. "futuristic" finishes first)
    else:
        pa = pause_after(pv, x) if pv is not None else .3; pb = pause_after(x, nx)
        a = x["on"] - min(.18, pa / 2); b = x["off"] + pb / 2
        if x["prev_speech"] > a - .02 and x["prev_speech"] < x["on"]: a = max(a, (x["prev_speech"] + x["on"]) / 2 if x["ok_on"] else x["on"] - .01)
        a = max(a, x["prev_speech"] + .015) if x["ok_on"] else x["on"] - .008
        b = min(b, x["next_speech"] - .03) if x["ok_off"] else x["off"] + .008
        b = max(b, x["off"] + .02) if x["ok_off"] else b
    if x.get("fa"): a = x["fa"]
    if x.get("fb"): b = x["fb"]
    prev = next((q for q in reversed(segs) if q["kind"] == "say"), None)
    if prev is not None and prev["clip"] == x["clip"] and a < prev["b"] and a > prev["a"]:
        audit.append(f"OVERLAP fixed {x['clip']} {a:.3f} < {prev['b']:.3f}"); a = max(a, prev["b"] + .002)
    a = max(a, 0.0)
    n = int(round((b - a) * FPS)); b = a + n / FPS
    sg = dict(kind="say", clip=x["clip"], a=round(a, 4), b=round(b, 4), n=n, t0=round(T, 4), on=x["on"], off=x["off"], pic=x.get("pic"), tag=x.get("tag"), sec=x.get("sec"))
    if x.get("split"): sg["split"] = x["split"]
    if x["kind"] == "say":
        sg["text"] = " ".join(w["t"] for w in words(x["clip"])[x["i"]:x["j"] + 1]); sg["i"], sg["j"] = x["i"], x["j"]
        sg["clean"] = bool(x["ok_on"] and x["ok_off"])
        # word gaps inside the piece (for picture splits on long pieces)
        sg["gaps"] = [round(words(x["clip"])[q + 1]["s"], 3) for q in range(x["i"], x["j"]) if words(x["clip"])[q + 1]["s"] - words(x["clip"])[q]["e"] > .12]
    segs.append(sg); T += n / FPS
# ---------------------------------------------------------------- squeeze dead air inside pieces (Dan 2026-11-16: "people won't sit and wait")
# noisy places (the shop) hide pauses from the clip-wide threshold, so use a local floor: rolling 10th percentile + max(7 dB, 30 % of the speech range)
def squeeze(sg):
    """Strategic: busy moments (shopping, paying, queueing, getting on the ride) lose their waiting time; elsewhere only
    long hesitations shrink; reflective sections keep their breathing room. Never cuts into a word (Whisper word cores guard)."""
    if sg["kind"] != "say" or "i" not in sg or isinstance(sg.get("pic"), (list, tuple)) and len(sg["pic"]) > 3: return [sg]
    c = sg["clip"]; d, _ = env(c); i0, i1 = int(sg["a"] * 100), int(sg["b"] * 100)
    if i1 - i0 < 120: return [sg]
    w = d[max(i0 - 300, 0):i1 + 300]; fl, sp = np.percentile(w, 10), np.percentile(w, 92); thr = fl + max(7.0, .30 * (sp - fl))
    # PROJECT: busy = scenes whose waiting time is squeezed hard (shopping, queues, tickets); calm = reflective clips that keep their pauses
    busy = False                         # Temple: a conversation, no busy scenes
    calm = c in ("02", "03")             # the temple truths keep their breathing room; the talk gets the normal squeeze
    WW = words(c)
    if os.path.exists(f"tx_local/{c}.json"):          # precise local alignment for busy scenes (long-file Whisper smears words over gaps)
        cores = [(w_[0] + .05, w_[1] - .05) for w_ in json.load(open(f"tx_local/{c}.json")) if .12 < w_[1] - w_[0] < 1.2]
    else: cores = []
    cores += [(x["s"] + .07, x["e"] - .07) for x in WW[max(sg["i"] - 1, 0):sg["j"] + 2] if .16 < x["e"] - x["s"] < 1.2]   # union: either list may miss a word
    q = d < thr; cuts = []; k = i0 + 15
    while k < i1 - 15:
        if not q[k]: k += 1; continue
        j = k
        while j < i1 - 15 and q[j]: j += 1
        g0, g1 = k / 100, j / 100; k = j
        for c0, c1 in cores:                      # shrink the gap away from any word it overlaps
            if c0 < g1 and c1 > g0:
                if c0 - g0 > g1 - c1: g1 = min(g1, c0)
                else: g0 = max(g0, c1)
        if g1 <= g0: continue
        prevw = max((x for x in WW if x["e"] <= g0 + .3), key=lambda x: x["e"], default=None)
        end_sent = bool(prevw and re.search(r"[.?!]$", prevw["t"]))
        if busy: mn, keep = .40, .24
        elif calm: mn, keep = (1.4, .80) if end_sent else (1.0, .50)
        else: mn, keep = (1.0, .60) if end_sent else (.75, .36)
        if g1 - g0 >= mn: cuts.append((round(g0 + keep / 2, 3), round(g1 - keep / 2, 3)))
    if not cuts: return [sg]
    out = []; a = sg["a"]
    for c0, c1 in cuts + [(sg["b"], None)]:
        x = dict(sg); x["a"], x["b"] = round(a, 4), round(c0, 4)
        if out: x["tag"] = None; x["sec"] = None; x.pop("split", None)
        idx = [q_ for q_ in range(sg["i"], sg["j"] + 1) if a <= (WW[q_]["s"] + WW[q_]["e"]) / 2 < c0]
        x["text"] = " ".join(WW[q_]["t"] for q_ in idx) if idx else ""
        if out and c1 is not None and not x["text"] and c0 - x["a"] < .8 and busy:    # word-less noise between two cuts in a busy scene
            audit.append(f"DROP {c} {x['a']:.2f}-{c0:.2f} (no words)"); a = c1; continue
        out.append(x); a = c1 if c1 is not None else a
    audit.append(f"SQUEEZE {c} {sg['a']:.2f}-{sg['b']:.2f}: removed " + ", ".join(f"{c1 - c0:.2f}s@{c0:.2f}" for c0, c1 in cuts))
    return out
# stutters and restarts inside a piece (measured with probe.py on the waveform, Dan 2026-11-16 caption review)
# PROJECT: stutters / restarts measured on the waveform with probe.py: (clip, raw a, raw b) removed inside a piece ([] for none)
CUTS = [("03", 28.95, 32.68), ("02", 34.90, 35.26), ("02", 35.84, 36.05)]      # r3: truth 4 "attention [you know, so] personal development"; truth 2 hesitations "is that .. inner .. wisdom" tightened      # "and the fourth, [the fourth, uh,] truth of the temple"   # Temple: stutters measured with probe.py go here (clip, raw a, raw b)
def cut_out(sg):
    if sg["kind"] != "say": return [sg]
    for c_, a_, b_ in CUTS:
        if sg["clip"] == c_ and sg["a"] < a_ and b_ < sg["b"]:
            x = dict(sg); y = dict(sg); x["b"] = a_; y["a"] = b_; y["tag"] = None; y["sec"] = None; y.pop("split", None)
            audit.append(f"CUT {c_} {a_:.2f}-{b_:.2f} (stutter)"); return cut_out(x) + cut_out(y)
    return [sg]
S2 = []
for sg in segs:
    for q in cut_out(sg): S2 += squeeze(q)
T = 0.0
for sg in S2:
    if sg["kind"] == "say": sg["n"] = int(round((sg["b"] - sg["a"]) * FPS)); sg["b"] = round(sg["a"] + sg["n"] / FPS, 4)
    sg["t0"] = round(T, 4); T += sg["n"] / FPS
S2 = [x for x in S2 if not (x["kind"] == "say" and "i" in x and not x.get("text") and x["n"] < 90)]
T = 0.0
for sg in S2: sg["t0"] = round(T, 4); T += sg["n"] / FPS
segs = S2
json.dump(dict(segs=segs, dur=T), open("full/edl.json", "w"), indent=1)
d_ = {}
with open("full/edl_audit.txt", "w") as f:
    for l in audit: f.write(l + "\n")
    for s in segs:
        if s["kind"] == "say": f.write(f"{s['t0']:8.2f} {s['clip']} {s['a']:7.2f}-{s['b']:7.2f} {'  ' if s.get('clean', True) else '!!'} {s.get('text', '(sample cut)')[:110]}\n")
        else: f.write(f"{s['t0']:8.2f} -- {s['src']} {s['n']} fr\n")
print("segments", len(segs), "dur", round(T, 1), "s =", round(T / 60, 2), "min;", len(audit), "merges")
