"""Every-word captions for the body (Public Sans Italic, pure white #FFFFFF with yellow #FFE300 keywords (Dan 2026-11-24), soft entrance).
Words: the large-v3 word list of each raw clip, keeping exactly the words whose middle lies inside a kept segment,
mapped onto the body timeline. Spelling follows what Dan means. Out: full/subs_body.json (events) for the assembler."""
import json, re
FPS = 30.0
S = json.load(open("full/edl.json"))["segs"]
TX = {}
def raw(c):
    if c not in TX: TX[c] = [w for sg in json.load(open(f"tx2/{c}.json")) for w in sg["w"]]
    return TX[c]
# words = a large-v3 pass over the finished cut voice, so captions match exactly what is heard
words = [dict(w=w[2].strip(), s=max(w[0], 0.0), e=w[1]) for w in json.load(open("full/words_cut.json")) if w[2].strip()]
# the transcript was made on an earlier cut (edl_tx.json): carry each word to the current cut through its raw source time
OLD = json.load(open("full/edl_tx.json"))["segs"]
def remap(t):
    o = next((x for x in OLD if x["kind"] == "say" and x["t0"] <= t < x["t0"] + x["n"] / FPS), None)
    if o is None: return None
    r = o["a"] + (t - o["t0"])
    nw = next((x for x in S if x["kind"] == "say" and x["clip"] == o["clip"] and x["a"] - .02 <= r <= x["b"] + .02), None)
    return None if nw is None else nw["t0"] + (r - nw["a"])
W2 = []
for w in words:
    m = remap((w["s"] + w["e"]) / 2)
    if m is None: continue
    h = (w["e"] - w["s"]) / 2; W2.append(dict(w=w["w"], s=max(m - h, 0), e=m + h))
words = W2
# where the long-file pass dropped words (it collapsed "U.S. credit card in here in China or your foreigner credit card in China"),
# use the precise local alignment of that piece (tx_local, busy scenes) mapped onto the timeline
import os
for sg in S:
    if sg["kind"] != "say" or not os.path.exists(f"tx_local/{sg['clip']}.json"): continue
    loc = [w for w in json.load(open(f"tx_local/{sg['clip']}.json")) if sg["a"] <= (w[0] + w[1]) / 2 < sg["b"]]
    T0 = sg["t0"]; T1 = T0 + sg["n"] / FPS; x = T0
    while x < T1:                      # 4 s windows inside the piece
        t0, t1 = x, min(x + 4.0, T1); x += 4.0
        lw = [w for w in loc if t0 <= T0 + (w[0] + w[1]) / 2 - sg["a"] < t1]; have = [w for w in words if t0 <= (w["s"] + w["e"]) / 2 < t1]
        if len(lw) >= 4 and len(have) < .6 * len(lw):
            words = [w for w in words if not (t0 <= (w["s"] + w["e"]) / 2 < t1)] + [dict(w=w[2].strip(), s=T0 + w[0] - sg["a"], e=T0 + w[1] - sg["a"]) for w in lw]
            print("  local words", sg["clip"], round(t0, 1), len(have), "->", len(lw))
# forced: raw ranges where the long-file pass collapsed the words (checked by ear-equivalent: local alignment of the same audio)
# PROJECT: raw ranges where the long pass dropped words and tx_local words are forced in ([] for none)
for c_, r0, r1 in []:   # Temple: none yet
    sg = next(x for x in S if x["kind"] == "say" and x["clip"] == c_ and x["a"] <= r0 < x["b"]); T0 = sg["t0"] - sg["a"]
    lw = [w for w in json.load(open(f"tx_local/{c_}.json")) if r0 <= (w[0] + w[1]) / 2 < r1]
    words = [w for w in words if not (T0 + r0 <= (w["s"] + w["e"]) / 2 < T0 + r1)] + [dict(w=w[2].strip(), s=T0 + w[0], e=T0 + w[1]) for w in lw]
# words whose audio came back after the transcription was made (measured with probe.py): (clip, raw s, raw e, word)
for c_, r0, r1, wd in []:      # v2d: the "in" patch is gone with the re-cut
    sg = next((x for x in S if x["kind"] == "say" and x["clip"] == c_ and x["a"] <= r0 < x["b"]), None)
    if sg: words.append(dict(w=wd, s=sg["t0"] + r0 - sg["a"], e=sg["t0"] + r1 - sg["a"]))
words.sort(key=lambda w: w["s"])
MUTE = [(x["t0"], x["t0"] + x["n"] / FPS) for x in S if x["kind"] == "mute"]
words = [w for w in words if not any(a_ <= (w["s"] + w["e"]) / 2 <= b_ for a_, b_ in MUTE)]
# merge Whisper's split tokens ("A" "-Maps", "u" ".s", "self" "-talk")
out = []
for w in words:
    if out and (w["w"].startswith("-") or w["w"].startswith(".") or w["w"].startswith(",")) and len(w["w"]) > 1 and w["s"] - out[-1]["e"] < .3:
        out[-1]["w"] += w["w"]; out[-1]["e"] = w["e"]; continue
    out.append(w)
words = [w for w in out if re.sub(r"[^a-z]", "", w["w"].lower()) not in {"uh", "um", "uhm"}]
# meaning-level fixes on the running text (pattern over lowercase letters-only tokens -> replacement tokens)
# PROJECT: meaning-level caption fixes (mis-heard phrase -> correct text), WORD = proper-noun casing, YELLOW = keywords coloured yellow
PH = [   # r6 (Dan: "the captions misspell a word or two, like bread instead of breath, because of my accent") - each checked by a no-prompt + prompted large-v3 re-listen (qa/r6/vt.txt)
      ("been a bread facilitator", "been a breathwork facilitator"), ("are the anxieties for the future", "I think anxiety is for the future."),
      ("shallow and and your mind", "shallow, and your mind"), ("what do do you you sit with it", "What do you do? You sit with it."),
      ("like oh i'm answers", "like, oh shit, I'm anxious,"), ("with melly and steph", "with Nellie and Steph"), ("the breath work", "the breathwork."),
      ("now put yourself a second", "I'll put this up in a second."), ("you bring yours", "you bring your,"), ("the breeding", "the breathing"),
      ("it is a day-to-day that i'm dying", "is today the day that I'm dying?"), ("energy your people wonder", "energy. People wonder,"),
      ("accountability as surrendering", "accountability, it's surrendering"), ("is that we all the same", "is that we are all the same."),
      ("true up one cup", "true."), ("clear we be without delusion", "clear. We'll be without delusion."), ("to go go with it kind of", "to go with it. Kind of"),
      ("and you guys are complicated", "and you overcomplicate it."),
      ("lion we're running from a tiger", "lion, we're not running from a tiger,"), ("but again again the only", "but again, the only"),
      ("you're feeling in anxiety anxiety is", "you're feeling anxiety, anxiety is"), ("when try to force it", "when you try to force it."),
      ("we are all connected so this is the third truth of the temple", "we are all connected. So this is the third truth of the temple."), ("this is the five the truth the temple of truth", "this is the Temple of Truth"), ("beautiful full and you know", "beautiful. And you know"), ("bread work", "breathwork"), ("breadwork", "breathwork"), ("come back to the bread", "come back to the breath"), ("museum of truth", "Museum of Truth"),
      ("temple of truth", "Temple of Truth"), ("five truths", "five truths"), ("eleanor roosevelt", "Eleanor Roosevelt"), ("fight and flight", "fight or flight"),
      ("you live with here", "you live with you"), ("lives with here", "lives with you"), ("ladies like", "like"), ("anitya", "anicca"), ("anicha", "anicca"), ("its fucking holdovers", "its fucking hold over us."), ("it's fucking holdovers", "its fucking hold over us."), ("heart are are you in", "heart? Are you in"), ("past three years three years yeah he he was", "past three years. Three years. Yeah, he was"), ("monk so so yes", "monk. So yes,"), ("rain cloud it loses its fucking hold over us we do", "rain cloud. It loses its fucking hold over us. We do."), ("rain cloud it loses it's fucking hold over us we do", "rain cloud. It loses its fucking hold over us. We do."), ("think about this are you in", "think about this. Are you in")]   # r3 (Dan 16:48)
WORD = {"i": "I", "i'm": "I'm", "i've": "I've", "i'll": "I'll", "i'd": "I'd", "ash": "Ash", "buddhist": "Buddhist", "buddha": "Buddha", "buddhism": "Buddhism",
        "taoism": "Taoism", "hinduism": "Hinduism", "thailand": "Thailand", "pattaya": "Pattaya", "allah": "Allah", "god": "God", "chinese": "Chinese", "asian": "Asian",
        "eastern": "Eastern", "nellie": "Nellie", "steph": "Steph", "eleanor": "Eleanor", "roosevelt": "Roosevelt", "pt": "PT", "us": None}
def core(t): return re.sub(r"[^a-z0-9'.\-]", "", t.lower())
for w in words:
    c = core(w["w"]).strip(".")
    if c in WORD and WORD[c]:
        tail_ = re.search(r"[.,?!]*$", w["w"]).group(0)      # Temple: keep the sentence mark ("Thailand." stays a sentence end)
        w["w"] = re.sub(r"[A-Za-z][A-Za-z'.\-]*", WORD[c], w["w"], count=1).rstrip(".,?!") + tail_
i = 0; res = []
while i < len(words):
    hit = None
    for pat, rep in PH:
        n = len(pat.split()); seq = " ".join(core(x["w"]).strip(".,") for x in words[i:i + n])
        if seq == pat: hit = (n, rep); break
    if hit:
        n, rep = hit; tail = re.sub(r"^[A-Za-z'\-.]+", "", words[i + n - 1]["w"]) if not rep.endswith(".") else ""
        toks = (rep + tail).split(" "); s0, e0 = words[i]["s"], words[i + n - 1]["e"]; L_ = sum(len(t) for t in toks) or 1; c_ = s0   # v2c: keep phrase fixes splittable
        for t_ in toks:
            d_ = (e0 - s0) * len(t_) / L_; res.append(dict(w=t_, s=round(c_, 3), e=round(c_ + d_, 3))); c_ += d_
        i += n
    else: res.append(words[i]); i += 1
words = res
for w in words:
    if core(w["w"]) == "us" and w["w"].strip(".,?") == "US": w["w"] = w["w"]
json.dump(words, open("full/words_body.json", "w"))
YELLOW = {"future", "breath", "breathe", "breathing", "compassion", "compassionate", "kindness", "impermanence", "impermanent", "anicca", "surrender",
          "storm", "cloud", "consistency", "truth", "connected", "wisdom", "peace", "calm", "arising", "control", "excitement", "observer", "present", "now", "kid"}
# r5 (Dan 8:50): never let a caption line run across a switch between the conversation and a solo piece (flare cut)
_SG = [x for x in S if x.get("kind") == "say"]; _SOLO = {"01", "02", "03", "04"}
CUTSW = [x["t0"] for p_, x in zip(_SG, _SG[1:]) if (p_["clip"] in _SOLO) != (x["clip"] in _SOLO) or (x["clip"] in _SOLO and p_["clip"] != x["clip"])]
NEWSENT = set()
def _side(w): return sum(1 for t_ in CUTSW if (w['s'] + w['e']) / 2 + .2 >= t_)     # which side of each switch a word's middle sits on (whisper times run early)
sent = []; cur = []
for w in words:
    if cur and _side(cur[-1]) != _side(w): sent.append(cur); cur = []; NEWSENT.add(id(w))
    if len(cur) >= 2 and (w["s"] - cur[-1]["e"] > .35): sent.append(cur); cur = []
    cur.append(w)
    if re.search(r"[.?!]$", w["w"]) and not w["w"].endswith("U.S."): sent.append(cur); cur = []
if cur: sent.append(cur)
def L(ws): return len(" ".join(x["w"] for x in ws))
def split(ws):
    if L(ws) <= 38 or len(ws) < 4: return [ws]
    best = None
    for i in range(2, len(ws) - 1):
        a, b = ws[:i], ws[i:]
        cost = abs(L(a) - L(b)) - (12 if a[-1]["w"].endswith(",") else 0) + (40 if L(a) > 40 or L(b) > 40 else 0) + (25 if len(a) < 2 or len(b) < 2 else 0)
        if best is None or cost < best[0]: best = (cost, i)
    i = best[1]; return split(ws[:i]) + split(ws[i:])
ph = [p for s_ in sent for p in split(s_)]
ev = []
for k, p in enumerate(ph):
    s = p[0]["s"]; e = p[-1]["e"] + .12
    if k + 1 < len(ph): e = min(e, ph[k + 1][0]["s"] - .02)
    e = max(e, s + .3)
    toks = []
    for w in p:
        t = w["w"].rstrip(",.?!") if w is p[-1] else w["w"]
        c = re.sub(r"[^a-z\-]", "", t.lower())
        toks.append("{\\c&H00E3FF&}" + t + "{\\c&HFFFFFF&}" if c in YELLOW else t)
    line = " ".join(toks)
    if (k == 0 or id(p[0]) in NEWSENT or (re.search(r"[.?!]$", ph[k - 1][-1]["w"]) and not ph[k - 1][-1]["w"].endswith("U.S."))) and line[:1].isalpha(): line = line[0].upper() + line[1:]
    ev.append(dict(s=round(s, 3), e=round(e, 3), text=line))
json.dump(ev, open("full/subs_body.json", "w"), indent=0)
print("caption lines", len(ev), "words", len(words))
