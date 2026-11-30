"""Frame-exact cut plan of raw 1079.9 -> 'Thank you, Lumpy River.' : keep the natural rhythm, trim only long pauses (> 0.85 s -> 0.55 s + 30 % of the excess).
Times in cut.json: 'p' = proxy seconds (raw - 1076, whole frames at 30 fps), body time 't'."""
import json, re
T0 = 1076.0; FPS = 30
d = json.load(open("raw_transcript.json"))
W = [dict(text=w["w"].strip(), s=w["s"], e=w["e"]) for s in d["segments"] for w in s["words"] if w["s"] >= 1079.5]
norm = lambda s: re.sub(r"[^a-z']", "", s.lower())
# end: after the last word of "Thank you, Lumpy River." (~2058.5)
iend = max(i for i, w in enumerate(W) if w["s"] < 2058.4)
END = W[iend]["e"] + 0.35
W = W[:iend + 1]
START = 1079.85
fr = lambda t: round((t - T0) * FPS) / FPS          # raw seconds -> proxy seconds on the frame grid
cuts = []                                           # (proxy a, proxy b) removed
for i in range(len(W) - 1):
    g = W[i + 1]["s"] - W[i]["e"]
    if g > 0.85:
        keep = 0.55 + 0.30 * (g - 0.85)
        ca = fr(W[i]["e"] + 0.28); cb = fr(W[i + 1]["s"] - (keep - 0.28))
        if cb - ca >= 0.2: cuts.append((ca, cb))
spans = []; cur = fr(START)
for ca, cb in cuts: spans.append((cur, ca)); cur = cb
spans.append((cur, fr(END)))
out = []; t = 0.0
for a, b in spans:
    af, bf = round(a * FPS), round(b * FPS); out.append(dict(a=af / FPS, b=bf / FPS, t0=round(t, 4), af=af, bf=bf)); t += (bf - af) / FPS
words = []
for w in W:
    ps, pe = w["s"] - T0, w["e"] - T0
    for s in out:
        if s["a"] - 1e-6 <= ps < s["b"]:
            words.append(dict(text=w["text"], start=round(s["t0"] + ps - s["a"], 3), end=round(s["t0"] + min(pe, s["b"]) - s["a"], 3), src=round(w["s"], 3))); break
json.dump(dict(spans=out, words=words, dur=round(t, 4), cuts=cuts, T0=T0), open("cut.json", "w"), indent=1)
print("spans", len(out), "body", round(t, 1), "s (", round(t / 60, 2), "min ); removed", round(sum(b - a for a, b in cuts), 1), "s in", len(cuts), "pauses; words", len(words), "end raw", round(END, 2))
