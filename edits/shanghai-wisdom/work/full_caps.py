"""Every-word captions for the body (approved sample style: Public Sans Italic, cream, yellow keywords, soft entrance).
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
for c_, r0, r1 in [("08", 85.90, 93.20)]:
    sg = next(x for x in S if x["kind"] == "say" and x["clip"] == c_ and x["a"] <= r0 < x["b"]); T0 = sg["t0"] - sg["a"]
    lw = [w for w in json.load(open(f"tx_local/{c_}.json")) if r0 <= (w[0] + w[1]) / 2 < r1]
    words = [w for w in words if not (T0 + r0 <= (w["s"] + w["e"]) / 2 < T0 + r1)] + [dict(w=w[2].strip(), s=T0 + w[0], e=T0 + w[1]) for w in lw]
# words whose audio came back after the transcription was made (measured with probe.py): (clip, raw s, raw e, word)
_sg = next(x for x in S if x["kind"] == "say" and x["clip"] == "02" and x["a"] <= 56.6 < x["b"]); _a, _b = _sg["t0"] + 56.40 - _sg["a"], _sg["t0"] + _sg["n"] / FPS
words = [w for w in words if not (_a <= (w["s"] + w["e"]) / 2 < _b)]        # v2j: the old transcript's stray "it" landed in the restored stretch
for c_, r0, r1, wd in [("02", 56.55, 57.15, "So"), ("02", 57.15, 57.78, "crazy,"), ("02", 57.80, 58.30, "bro."), ("01", 14.34, 14.84, "It")]:      # v2j: "So crazy, bro." restored after the transcription was made (energy-measured); "It" re-placed
    sg = next((x for x in S if x["kind"] == "say" and x["clip"] == c_ and x["a"] <= r0 < x["b"]), None)
    if sg: words.append(dict(w=wd, s=sg["t0"] + r0 - sg["a"], e=sg["t0"] + r1 - sg["a"]))
words.sort(key=lambda w: w["s"])
MUTE = [(x["t0"], x["t0"] + x["n"] / FPS) for x in S if x["kind"] == "mute"]
words = [w for w in words if not any(a_ <= (w["s"] + w["e"]) / 2 <= b_ for a_, b_ in MUTE)]
# merge Whisper's split tokens ("A" "-Maps", "u" ".s", "self" "-talk")
out = []
for w in words:
    if out and (w["w"].startswith("-") or w["w"].startswith(".")) and len(w["w"]) > 1 and w["s"] - out[-1]["e"] < .3:
        out[-1]["w"] += w["w"]; out[-1]["e"] = w["e"]; continue
    out.append(w)
words = [w for w in out if re.sub(r"[^a-z]", "", w["w"].lower()) not in {"uh", "um", "uhm"}]
# meaning-level fixes on the running text (pattern over lowercase letters-only tokens -> replacement tokens)
PH = [("chiang hai", "Shanghai"), ("ferry scary", "ferry"), ("side of the sea", "side of the city"), ("and if somebody works", "and the subway works"),
      ("last resource", "last resort"), ("just see it and do nothing", "just sit and do nothing"), ("google maps", "Google Maps"), ("minute other", "minute"),
      ("relationship relationship the", "relationship the"), ("crossing crossing", "crossing"), ("around around", "around"), ("they they just push", "they just push"),
      ("you want garden", "Yuyuan Garden"), ("if no anything", "anything"), ("prices um about prices", "about prices"), ("prices about prices", "about prices"), ("check how date", "checkout date"), ("check update", "checkout date"), ("bonsai scene tunnel", "Bund Sightseeing Tunnel"), ("bund sightseeing tunnel", "Bund Sightseeing Tunnel"),
      ("over eats", "Uber Eats"), ("over each", "Uber Eats"), ("uber eats", "Uber Eats"), ("get over", "get Uber"), ("in japan", "in China"), ("it's pitting", "spitting"), ("aren't on you", "are not you"),
      ("yujuan garden", "Yuyuan Garden"), ("yuyun garden", "Yuyuan Garden"), ("yuyuan garden", "Yuyuan Garden"), ("pudong sightseeing tunnel", "Pudong Sightseeing Tunnel"), ("checkout day", "checkout date"), ("a maps", "Amap"), ("amaps", "Amap"), ("a-maps", "Amap"), ("mate one", "Meituan"),
      ("last research", "last resort"), ("haven't feel", "haven't felt"), ("splitting", "spitting"), ("yuan garden", "Yuyuan Garden"), ("dd or uber", "DiDi or Uber"),
      ("u.s", "U.S."), ("you see it and do nothing", "you sit and do nothing"),
      # v2 restorations and re-transcription quirks
      ("northbound", "North Bund"), ("put send a copy", "send a copy"), ("north bound", "North Bund"), ("salt salt soda", "salt soda"), ("credit credit", "credit"), ("or view", "of you"),
      ("tower to take a", "tower today, a"), ("underwater but the other side is", "underwater to the other side of the city."),
      ("but the other side of the sea", "to the other side of the city"), ("xie xie", "xièxie"),
      ("bond sightseeing tunnel", "Bund Sightseeing Tunnel"), ("these these thoughts", "these thoughts"), ("this this is the entrance", "this is the entrance"),
      ("said hey there", "said, there"), ("in order in order", "in order"), ("from my from", "from"), ("going from from", "going from"), ("they they also", "they also"), ("it is only 51 to go", "it's only 51 to go"),
      # v2c: doubled words the long transcription invented (local large-v3 hears them once) / real ones punctuated
      ("i i think", "I think"), ("so so he's", "So he's"), ("to to do", "to do"), ("code security security code", "code, security code"), ("security security code", "security code"),
      ("or or you", "or you"), ("stuff stuff", "stuff"), ("you you usually", "you usually"), ("and and the", "and the"), ("smoke smoke", "smoke"), ("but but", "but"),
      ("my my", "my"), ("the the subway", "the subway"), ("is is that", "is, is that"), ("you you should", "you, you should"), ("amap amap", "Amap. Amap"), ("order just make sense", "order to just make sense"), ("it is insane amount of love", "it is insane, the amount of love")]
WORD = {"check-out": "checkout", "pudong": "Pudong", "budong": "Pudong", "budu": "Pudong", "chenghai": "Shanghai", "changhai": "Shanghai", "amaps": "Amap", "shanghai": "Shanghai", "china": "China", "chinese": "Chinese", "alipay": "Alipay", "didi": "DiDi", "uber": "Uber",
        "wechat": "WeChat", "kfc": "KFC", "miami": "Miami", "dallas": "Dallas", "chongqing": "Chongqing", "grab": "Grab", "yuyuan": "Yuyuan", "google": "Google",
        "mcdonald's": "McDonald's", "i": "I", "i'm": "I'm", "i've": "I've", "i'll": "I'll", "i'd": "I'd", "led": "LED", "us": None, "id": "ID", "amap": "Amap", "amaps": "Amap",
        "ubers": "Ubers", "mickey": "Mickey", "american": "American", "british": "British", "french": "French", "gatorade": "Gatorade", "qr": "QR", "bund": "Bund"}
def core(t): return re.sub(r"[^a-z0-9'.\-]", "", t.lower())
for w in words:
    c = core(w["w"]).strip(".")
    if c in WORD and WORD[c]:
        w["w"] = re.sub(r"[A-Za-z][A-Za-z'.\-]*", WORD[c], w["w"], count=1)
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
def _dedupe(ws):
    """drop a token that starts on the same instant as the word before it and repeats one of the two previous words
    (a phrase fix like 'this this is the entrance' once left 'this is This the entrance')"""
    import re as _re
    c = lambda t: _re.sub(r"[^a-z]", "", t.lower()); out = []
    for w in ws:
        if out and abs(w["s"] - out[-1]["s"]) < .03 and c(w["w"]) in [c(x["w"]) for x in out[-2:]]: continue
        out.append(w)
    return out
words = _dedupe(words)
json.dump(words, open("full/words_body.json", "w"))
YELLOW = {"checkout", "date", "present", "moment", "futuristic", "skyline", "free", "alive", "witchcraft", "reframe", "amap", "alipay", "tip", "split", "underwater",
          "friend", "illusions", "meditate", "yuyuan", "future", "negatives", "safe", "eye-opener", "tunnel", "ancestors", "planet", "magical", "infrastructure"}
sent = []; cur = []
for w in words:
    if cur and (w["s"] - cur[-1]["e"] > .35): sent.append(cur); cur = []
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
        toks.append("{\\c&H00E3FF&}" + t + "{\\c&HE6FBFF&}" if c in YELLOW else t)
    line = " ".join(toks)
    if (k == 0 or (re.search(r"[.?!]$", ph[k - 1][-1]["w"]) and not ph[k - 1][-1]["w"].endswith("U.S."))) and line[:1].isalpha(): line = line[0].upper() + line[1:]
    ev.append(dict(s=round(s, 3), e=round(e, 3), text=line))
json.dump(ev, open("full/subs_body.json", "w"), indent=0)
print("caption lines", len(ev), "words", len(words))
