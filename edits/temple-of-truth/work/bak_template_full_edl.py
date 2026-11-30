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
def P(c, a, b, after=-1, **o):
    i = find(c, a, after)[0]; j = find(c, b, words(c)[i]["s"])[1]
    return dict(kind="say", clip=c, i=i, j=j, s=words(c)[i]["s"], e=words(c)[j]["e"], **o)
def R(c, a, b, pause, **o): return dict(kind="raw", clip=c, s=a, e=b, pause=pause, **o)
def M(src, dur, **o): return dict(kind="mute", src=src, dur=dur, **o)

# PROJECT: the whole paper edit. Replace every row with this video's story, in order: P(clip, "first words", "last words", time hint, sec=section
# name for a new music bed, tag=name other scripts look up, pic=picture override, fa/fb=measured start/end), R(...) raw-time pieces, M(...) wordless beats.
# Tags used by other scripts: "ride" + "timelapse" (full_audio SFX), "callback" (night->day flash, full_assemble), "final", "cta" (graphics).
ED = [
 # ---- 1. Last morning on the Bund (05) - the approved sample cut, unchanged
 R("05", 0.62, 3.82, .30, sec="bund", pic=("dan", "WIDE", "WIDE", {"lag": 3.0}), tag="open"),   # v2i: centred on Dan from the first frame (was a 88 deg reveal pan)
 R("05", 4.85, 8.45, .40, pic=("dan", "MEDIUM", "MEDIUM")),
 R("05", 9.34, 16.12, .40, pic=("broll", "bund_morning_aerial_a", 2.0), tag="opening_mind"),
 R("05", 16.98, 25.85, .26, pic=("dan", "CLOSE+", "CLOSE"), tag="checkout"),
 R("05", 26.79, 28.33, .36, pic=("dan", "MEDIUM", "MEDIUM")),
 R("05", 29.26, 48.18, .30, pic=("dan", "WIDE", "MEDIUM+"), split=(38.80, ("dan", "CLOSE", "CLOSE")), tag="days"),
 R("05", 51.84, 55.76, .20),                                  # restored: "if you will take the same approach as when I'm traveling into life"
 R("05", 56.90, 58.70, .22, pic=("dan", "MEDIUM", "MEDIUM")),
 R("05", 59.655, 63.10, .22, pic=("dan", "FULL", "FULL")),
 R("05", 64.50, 68.04, .34, pic=("dan", "MEDIUM", "MEDIUM+")),
 R("05", 68.94, 74.66, .40, pic=("dan", "WIDE", "MEDIUM"), split=(73.29, ("dan", "CLOSE", "CLOSE"))),
 P("05", "if you all realize", "rather than here you", 74, fb=83.52),
 P("05", "you're just wasting the present moment", "this is going to change", 83, fa=85.74),
 P("05", "this is going to go away", "what just happened", 88),
 # ---- 2. Across the Bund (06) - sample cut, then the tunnel plan
 R("06", 1.60, 9.78, .20, sec="walk", pic=("dan", "WIDE", "WIDE"), tag="walk"),
 R("06", 10.78, 14.88, .14, pic=("dan", "MEDIUM", "MEDIUM", dict(look_yaw=-40, look_pitch=3, keys=[[0, 0, 0], [1.9, 0, 0], [4.45, 0, 1]]))),
 R("06", 15.56, 19.43, .30, pic=("dan", "MEDIUM", "MEDIUM", dict(look_yaw=-40, look_pitch=3, keys=[[0, 0, 1], [0.95, 0, 1], [2.05, 0, 0]]))),
 M(("look", "07", 225.6, -166.0, -160.0, 3.0, 72), 2.8),       # the real Pudong skyline (same morning, a moment with Dan out of the view)             # the real Pudong skyline across the river (was stock)
 P("06", "so right now I'm walking to a tunnel", "show you in a minute", 19, fa=19.43, tag="route"),
 P("06", "so let's get it", "let's get it", 37, fa=37.88),
 # ---- 3. The bridge: Amap, freedom, ancestors (07)
 P("07", "So, regular maps don't really work here.", "work here.", 0, sec="bridge", tag="maps"),
 P("07", "I usually use Google Maps", "they don't work.", 3),
 P("07", "So there is another application", "order Uber from A-Maps", 13, tag="amap"),
 P("07", "A-Maps have been my savior", "everywhere.", 30),
 P("07", "it's just another beautiful day", "Beautiful weather,", 42, fb=46.62, pic=("dan", "FULL", "FULL")),
 R("07", 48.16, 48.76, .18, tag="free"),                      # "I can walk,"
 R("07", 48.78, 49.00, .05),                                  # "I" + "can breathe," (hesitation removed)
 R("07", 50.26, 51.18, .26),
 P("07", "I can just be free", "to be alive", 52, fa=52.84),
 M(("pov", 0, 4, 100), 2.4),
 P("07", "I always think about this", "way more convenient", 60),
 P("07", "I was speaking with one", "kind of complaining.", 106, tag="friend"),
 P("07", "it's 12 hours in a plane.", "in a plane.", 115, fa=116.21),
 P("07", "Just complaining,", "a totally different city", 118, tag="dallas"),
 P("07", "imagine if a hundred years", "this is witchcraft", 145, tag="witchcraft"),
 P("07", "this is not real", "something superstitious in", 157, fb=166.70),   # v2d: "superstitious in order to" whole (was cut mid "-tious")
 P("07", "order to just make sense", "make sense of", 167.3, fa=168.74),     # v2d: straight to "just make sense" (skips the repeated "to, in order to")
 P("07", "what's happening that you're", "to be somewhere else", 170),
 P("07", "so for me every time", "the root of things", 178),
 P("07", "complaining about the weather", "do these things", 186, tag="rain"),
 P("07", "because that's one of the things", "you get to do things", 200, tag="getto"),
 P("07", "and that's the amazing part", "you get to see", 204),
 P("07", "so you got to reframe this", "a positive thing", 224),
 P("07", "I get to see", "Shanghai", 229),
 # ---- 4. How to pay in China (08), then the walk to the tunnel (07 tail)
 P("08", "So, this is the situation here.", "the payment.", 0, sec="pay", tag="pay"),
 P("08", "I'm just going to get me", "really thirsty.", 4),
 P("08", "Electrolyte? Do you have electrolyte?", "Do you have electrolyte?", 13),
 P("08", "It's too hot.", "too hot.", 16),
 P("08", "salt soda water", "thank you", 31, fa=31.98, tag="buy"),
 P("08", "so that's it and the only thing", "two-step verification", 56, tag="alipay"),
 P("08", "so they send you a code", "send you a code", 70),
 P("08", "and I think you also", "put your ID", 74),
 R("08", 81.22, 84.02, .16),                                  # restored: "send a copy of your ID or like a picture of your ID"
 P("08", "and then that's it you can use your", "here in china", 83, fa=84.03),
 P("08", "they usually try charge", "you're somewhere else", 91, tag="fee3"),
 P("08", "so yeah you can just use", "illusions of the mind", 100),
 P("08", "the only tip that i can give you is that", "can give you is that", 117, tag="tip"),
 P("08", "anything below 200 yuan", "wisdom of the day", 129, fa=129.08),
 P("08", "this is amazing you see all these", "and you're in China", 142, tag="arch"),
 P("07", "so I'm walking to this tunnel", "to this tunnel", 238),
 P("07", "let's see how it goes", "how it goes", 245),
 # ---- 5. Into the tunnel (09, 10, 11, 12)
 P("09", "So, we finally arrived.", "this tunnel.", 0, sec="tunnel", tag="arrive"),
 P("09", "This is how it looks.", "how it looks.", 18, tag="looks"),
 P("09", "Let's see what is the deal to go", "go to the tower.", 24),
 R("09", 30.62, 31.88, .18),                                  # restored: "I'm going to the tower today,"
 R("09", 35.66, 37.64, .36),                                  # "a radio station or something like this."
 P("10", "So, we got it.", "only 50 yuan to go.", 0, tag="price"),
 P("10", "Seven dollars to go in one way.", "one way.", 6),
 P("10", "Let's go!", "Let's go!", 27),
 R("11", 0.0, 6.04, .30),                                     # restored: "So, pretty crazy. We're gonna cross the ocean through this thing."
 P("11", "This is like an underwater tunnel", "to Pudong.", 10),
 P("11", "So you don't have to use a ferry,", "use this tunnel.", 20),
 P("12", "So right now we're crossing underwater", "of the city.", 22),
 M(("tunnel", 36.0), 4.0, tag="ride"),
 M(("tunnel", 46.0), 3.3),
 M(("tunnel", 63.0), 3.5),
 P("12", "a lot of people keep asking me", "alone.", 70, tag="alone"),
 P("12", "And I don't really get bored", "for mental stimulation", 77, tag="bestfriend"),
 P("12", "because you know I have positive", "illusions of the mind", 91, tag="illusions"),
 P("12", "this is not", "this is not", 110),
 P("12", "happening nobody's paying attention", "this rumination always", 111.4, fb=117.60),
 P("12", "always telling you things", "based on reality", 118.4, fa=118.79),
 P("12", "you know these things are just mental objects", "want to be alone", 122),
 P("12", "you're doing your own thing", "the present moment", 138),
 P("12", "and being somewhere", "for the next", 145),
 P("12", "moment and the way it does this", "longer periods of time you", 161, fb=172.91),
 P("12", "these thoughts start losing power", "these thoughts are not you", 173, fa=173.33, tag="notyou"),
 P("12", "and then you just come back", "and then you just come back", 181),
 P("12", "to the present moment", "beautiful things", 183.3),
 P("12", "so this is the situation it is me", "so amazing", 187),
 # ---- 6. Pudong and the tower (13)
 P("13", "So, we just crossed the tunnel,", "to the tower.", 0, sec="pudong", tag="tower", fb=7.40),
 P("13", "I think 24 hours", "here in Shanghai.", 19.5, fa=20.02),
 P("13", "to go to the Yuyuan Garden", "traditional architecture.", 26, tag="yuyuan_plan"),
 P("13", "just coming here to the tower,", "in one day.", 37, tag="list24"),
 P("13", "if you have 24 hours in Shanghai,", "doing this.", 50),
 M(("broll", "day_to_night_timelapse", 12.3), 4.5, tag="timelapse"),
 # ---- 7. Yuyuan Garden at night (01, 03, 02, 01)
 P("01", "So, today is another beautiful day", "a beautiful night", 2, sec="night", tag="night"),
 P("01", "It's been an amazing month", "here in China.", 13),
 P("03", "Just look at these little streets.", "being pretty easy.", 0, tag="streets"),
 P("03", "they don't have Uber or Grab,", "everything in Alipay.", 6),
 P("03", "and from alipay you can get uber", "like uber eats", 32, tag="apps"),
 P("03", "look at this", "you cannot see it wow", 43.5, fa=44.06, tag="moon"),
 P("03", "dd or uber is being so easy", "the premium ones you", 53),
 P("03", "usually get like some kick-ass", "some kick-ass", 59, tag="cars"),
 P("03", "ubers", "ubers", 61.5),
 P("03", "like really brand new cars", "really luxury chinese cars", 62.8),
 P("03", "yuan garden i don't know if you say", "so beautiful man", 70, tag="yuyuan"),
 P("02", "Just look at this.", "on point here in China.", 5, tag="lights"),
 P("02", "Last week I was in Chongqing and,", "Chongqing and,", 17),
 P("02", "the lights are always great.", "everything works great.", 19),
 P("02", "I took the the subway", "these people with killer", 25, tag="subway"),
 P("02", "public transportation", "So crazy bro.", 49),     # v2j (Dan: "did you cut off some words at 12:39"): his reaction "So crazy, bro." restored (the repeat "So crazy." stays out)
 P("01", "It is just amazing that you just go", "society.", 14, tag="future"),
 # ---- 8. Honest take, short and balanced (04)
 P("04", "So yeah, everything has been pretty cool", "what's been the negatives?", 0, sec="honest", tag="honest"),
 P("04", "the negatives is, like, these people smoke", "it's just a little bit", 12, fb=27.03, tag="neg"),
 P("04", "for some reason these people", "splitting in the street", 30, fa=30.95),
 P("04", "they burp right next to you", "burp right next to you", 46, fb=47.81),
 P("04", "and they don't care they don't say excuse me", "excuse me", 49, fa=49.91),
 P("04", "they love like crowded places", "push their way in", 52),
 P("04", "I'm not saying that all Chinese", "that's what I've seen", 66, tag="balance"),
 P("04", "so that's for me pretty much the negatives", "everything should be okay", 80, fa=82.15),
 P("04", "I didn't feel like the police", "right next to me", 101, fb=104.77),
 P("04", "there is a lot of cameras everywhere", "no issue with that", 109, fa=110.41, tag="cams"),
 P("04", "about prices has been okay", "pretty cheap", 133, fa=134.32, tag="prices"),
 P("04", "cheap food in the street", "a lot of Western restaurants", 143),
 P("04", "I mainly eat steak", "should be okay as well", 151),
 P("04", "so yeah it's been an amazing experience", "work too much you know", 175, tag="eyeopener"),
 R("04", 215.20, 218.70, .40),                                # restored: "this is the garden, look at this mall, it's just so beautiful"
 # ---- 9. Close
 P("04", "if you guys have any questions about China", "experience in China", 221, fa=221.945, fb=228.05, sec="close", tag="cta"),
 P("05", "so as i always said", "has a checkout day", 96, tag="callback"),
 M(("broll", "bund_night_skyline", 4.0), 3.6, tag="final"),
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
    busy = (c == "08" and sg["a"] < 62) or (c == "09" and sg["a"] < 30) or c in ("10", "11")
    calm = c in ("05", "12", "13")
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
CUTS = [("07", 124.02, 124.49),      # "from my," -> "I'm going from Shanghai to Dallas"
        ("04", 51.83, 54.96),        # "they ... also, they're just like," -> "they don't say excuse me. They love crowded places"
        ("02", 26.62, 27.50),        # "I took the... the subway" -> "I took the subway" (drawn-out "the" + pause, measured on the waveform)
        ("04", 204.05, 205.10),
        ("04", 217.61, 217.92)]      # "so beautiful [so] ..." - drop the restart "so", keep the breath after "beautiful"      # "it is insane, the... the amount" -> "it is insane. The amount" (drawn-out "the" + pause, measured)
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
segs = S2
json.dump(dict(segs=segs, dur=T), open("full/edl.json", "w"), indent=1)
d_ = {}
with open("full/edl_audit.txt", "w") as f:
    for l in audit: f.write(l + "\n")
    for s in segs:
        if s["kind"] == "say": f.write(f"{s['t0']:8.2f} {s['clip']} {s['a']:7.2f}-{s['b']:7.2f} {'  ' if s.get('clean', True) else '!!'} {s.get('text', '(sample cut)')[:110]}\n")
        else: f.write(f"{s['t0']:8.2f} -- {s['src']} {s['n']} fr\n")
print("segments", len(segs), "dur", round(T, 1), "s =", round(T / 60, 2), "min;", len(audit), "merges")
