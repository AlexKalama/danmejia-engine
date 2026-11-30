"""Shot plan per Short: who is full-screen, reactions, two-shot in the rounded card, B-roll cards, big-word shots. Writes shorts/<sid>_shots.json."""
import json, re, sys
import numpy as np
import shorts_slate as SL
FPS = 30
TURNS = dict(s1=[(0, "dan"), (14.4, "lp")], s2=[(0, "lp")], s3=[(0, "dan"), (11.2, "lp"), (17.2, "dan"), (21.3, "lp")], s4=[(0, "lp"), (50.7, "dan"), (56.0, "lp")], s5=[(0, "dan")], s6=[(0, "dan"), (12.0, "lp")])
HOOK = dict(s1="WHY DO YOU ONLY SEE CHAOS WHEN YOU MEDITATE?", s2="IS THINKING IN MEDITATION A BAD SIGN?", s3="WHICH LEVEL OF MEDITATION ARE YOU AT?", s4="WHY WOULD ANYONE BECOME A MONK?", s5="ARE YOU LISTENING TO THE VOICE IN YOUR HEAD?", s6="IS A 5-MINUTE MEDITATION ENOUGH?")
WORDS = dict(s1=[("CHAOS", "chaos", 6.3), ("BAGGAGE", "baggage", 59.5)], s2=[("STACK", "stack", 6.5), ("PAUSES", "pauses", 54.0)],
  s3=[("KHANIKA", "stretching", 7.0, "level one", "momentary concentration"), ("UPACARA", "upa", 22.3, "level two", "access concentration"), ("APPANA", "ap", 47.8, "level three", "absorption")],
  s4=[("COMPARE", "compare", 32.6), ("NIRVANA", "nirvana", 40.3)], s5=[("CLARITY", "clarity", 8.2), ("THOUGHTS", "thoughts", 40.0)], s6=[("RETREAT", "retreat", 22.5), ("DETOX", "detox", 64.8)])
EXTRA_CARDS = dict(s2=[(23.94, 29.28), (46.63, 50.82)], s5=[(15.72, 21.19), (46.11, 51.33)])
EXTRA_BROLL = dict(s5=[("s23_fog", 60.75, 64.83)])
HOOK_MAX = 7.0                                        # Dan: the opening question has to stay up long enough to read
EXTRA_REACT = dict(s2=[(14.4, 16.8), (40.5, 42.9)], s4=[(11.98, 14.56)], s5=[(23.13, 25.16), (56.79, 58.41)])
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
def spk(turns, t): return [s for a, s in turns if a <= t + 1e-3][-1]
def plan(sid):
    segs, N = SL.plan(sid); T = N / FPS; ph = SL.phrases(sid)
    cta = next((p["a"] for p in ph if p["plain"].startswith("so if you want to learn more")), None); turns = TURNS[sid] + ([(cta, "dan")] if cta and spk(TURNS[sid], cta) != "dan" else [])
    cands = sorted(set([round(p["a"], 3) for p in ph] + [round(c[0] / FPS, 3) for c in SL.chunks(segs)]))
    snap = lambda t, r=.7: min([c for c in cands if abs(c - t) <= r] or [t], key=lambda c: abs(c - t))
    words = []
    for w in WORDS[sid]:
        hit_ = [(abs(x - w[2]), x) for x in (SL.to_short(segs, q["start"]) for q in SL.W_ if norm(q["text"]).startswith(w[1])) if x is not None and abs(x - w[2]) < 3.5]
        at = min(hit_)[1] if hit_ else w[2]; words.append(dict(word=w[0], at=round(at, 3), kicker=w[3] if len(w) > 3 else None, sub=w[4] if len(w) > 4 else None, found=bool(hit_)))
    hook_end = min(HOOK_MAX, round(words[0]["at"] - .35, 3))
    fixed = [dict(a=0.0, b=hook_end, view=spk(turns, 0), z0=1.25, z1=1.31, kind="hook")]
    for j, w in enumerate(words): fixed.append(dict(a=round(w["at"] - .35, 3), b=round(w["at"] + 2.3, 3), view=spk(turns, w["at"]), z0=1.25, z1=1.25, kind="word", word=j))
    S2 = json.load(open("shots2.json"))["shots"]; used = []
    for s in S2:                                     # B-roll the long-form already chose for this passage, as rounded cards
        if s["type"] != "broll": continue
        a, b = SL.to_short(segs, s["f0"] / FPS), SL.to_short(segs, s["f1"] / FPS)
        if a is None or b is None or b - a < 2.5: continue
        fixed.append(dict(a=snap(a, .4), b=min(snap(b, .4), a + 6.0), view="broll", key=s["key"], z0=1, z1=1, kind="broll")); used.append(s["key"])
    for f in [x for x in fixed if x["kind"] == "broll"]:   # a big word always keeps its full slot; B-roll gives way to it
        for w_ in [x for x in fixed if x["kind"] == "word"]:
            if f["a"] < w_["a"] < f["b"]: f["b"] = w_["a"]
            elif w_["a"] <= f["a"] < w_["b"]: f["a"] = w_["b"]
        f["a"] = max(f["a"], hook_end)
    fixed = [x for x in fixed if x["kind"] != "broll" or x["b"] - x["a"] >= 2.5]
    def free(a, b, F): return all(b <= f["a"] + .01 or a >= f["b"] - .01 for f in F)
    for key_, a0, b0 in EXTRA_BROLL.get(sid, []):
        a, b = snap(a0, .3), snap(b0, .3)
        if free(a, b, fixed): fixed.append(dict(a=a, b=b, view="broll", key=key_, z0=1, z1=1, kind="broll"))
    cards = 0
    for a0, b0 in EXTRA_CARDS.get(sid, []):          # one-speaker Shorts have no speaker change to hang the two-shot on
        a, b = snap(a0, .3), snap(b0, .3)
        if free(a, b, fixed): fixed.append(dict(a=a, b=b, view="two", z0=1.03, z1=1.09, kind="card")); cards += 1
    for a0, b0 in EXTRA_REACT.get(sid, []):          # the listener still gets full-screen reactions
        a, b = snap(a0, .3), snap(b0, .3)
        if free(a, b, fixed): fixed.append(dict(a=a, b=b, view="lp" if spk(turns, a0) == "dan" else "dan", z0=1.4, z1=1.4, kind="react"))
    for t, _ in turns[1:]:                          # a change of speaker is the natural moment for the two-shot card
        if t == cta or cards >= 3: continue
        a, b = snap(t - 1.6, .5), snap(t + 2.8, .6)
        if a > hook_end and free(a, b, fixed): fixed.append(dict(a=a, b=b, view="two", z0=1.03, z1=1.09, kind="card")); cards += 1
    if cta: fixed.append(dict(a=round(cta - .02, 3), b=T, view="dan", z0=1.4, z1=1.5, kind="cta"))
    fixed.sort(key=lambda f: f["a"]); shots = []; prev_b = 0.0; gaps = []
    for f in fixed + [dict(a=T, b=T, sentinel=True)]:
        if f["a"] - prev_b > .05: gaps.append((prev_b, f["a"]))
        prev_b = max(prev_b, f["b"])
    tick = 0; last_card = -9.0; Z = [1.4, 1.55, 1.4, 1.25]; zi = 0
    def near_card(a, F): return any(f.get("view") in ("two", "broll") and min(abs(a - f["b"]), abs(f["a"] - a)) < 4.0 for f in F)
    for ga, gb in gaps:
        pts = sorted({ga, gb} | {t for t, _ in turns if ga < t < gb}); 
        for a, b in zip(pts, pts[1:]):
            sp = spk(turns, a + .01); ot = "lp" if sp == "dan" else "dan"; t = a
            while b - t > 1.45:
                kind = ["sp", "sp", "react", "sp", "card"][tick % 5]; tick += 1; rem = b - t
                if kind == "react" and rem > 6.0: L = 2.3; v = ot; z = 1.4; k = "react"
                elif kind == "card" and cards < 3 and rem > 6.0 and t - last_card > 9 and not near_card(t, fixed): L = 4.6; v = "two"; z = None; k = "card"; cards += 1; last_card = t
                else: L = 5.0 if rem > 7.5 else rem; v = sp; z = Z[zi % len(Z)]; zi += 1; k = "sp"
                e = snap(t + L) if t + L < b - 1.45 else b
                if e - t < 1.45: e = min(t + 1.6, b)
                d = dict(a=round(t, 3), b=round(e, 3), view=v, kind=k); d.update(z0=1.03, z1=1.09) if v == "two" else d.update(z0=z, z1=z)
                shots.append(d); t = e
            if b - t > .02:
                if shots and abs(shots[-1]["b"] - t) < .01: shots[-1]["b"] = round(b, 3)
                else: shots.append(dict(a=round(t, 3), b=round(b, 3), view=sp, kind="sp", z0=1.4, z1=1.4))
    shots = sorted(shots + fixed, key=lambda s: s["a"])
    fr = []
    for s in shots:
        f0, f1 = round(s["a"] * FPS), round(s["b"] * FPS)
        if f1 > f0: fr.append(dict(s, f0=f0, f1=f1))
    for x, y in zip(fr, fr[1:]):
        y["f0"] = x["f1"]
    fr[-1]["f1"] = N; fr = [x for x in fr if x["f1"] > x["f0"]]
    k_ = 0
    while k_ < len(fr):                              # no flash shots: anything under half a second joins its neighbour, never eating a big word
        x = fr[k_]
        if x["f1"] - x["f0"] < 15 and x["kind"] not in ("word", "hook"):
            if k_ + 1 < len(fr) and fr[k_ + 1]["kind"] != "word": fr[k_ + 1]["f0"] = x["f0"]
            elif k_: fr[k_ - 1]["f1"] = x["f1"]
            del fr[k_]; continue
        k_ += 1
    assert all(x["f1"] - x["f0"] >= 75 for x in fr if x["kind"] == "word"), "big word lost its slot"
    pushes = [s for s in fr if s["kind"] == "sp" and s["f1"] - s["f0"] > 110]
    if pushes: s = pushes[len(pushes) // 2]; s["z1"] = s["z0"] + .07
    json.dump(dict(sid=sid, N=N, hook=HOOK[sid], hook_end=hook_end, words=words, shots=fr, cta=cta, name=SL.SLATE[sid]["name"]), open(f"shorts/{sid}_shots.json", "w"), indent=0)
    from collections import Counter
    c = Counter(s["kind"] for s in fr); dur = sum(s["f1"] - s["f0"] for s in fr)
    print(sid, f"N {N} shots {len(fr)} cuts/10s {10*len(fr)/(N/FPS):.1f}", dict(c), "broll", round(sum(s["f1"] - s["f0"] for s in fr if s["view"] == "broll") / FPS, 1), "s", "words", [(w["word"], w["at"], w["found"]) for w in words], "check", dur == N)
    return fr
if __name__ == "__main__":
    for s in (sys.argv[1:] or list(SL.SLATE)): plan(s)
