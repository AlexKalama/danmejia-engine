"""Shot plan from the measured reference framing (framing_spec): centred bottom-anchored two-shot crop ladder with jump cuts every ~4-14 s,
slow push-ins on about 1 shot in 9 (+ the key lines), and ~22 B-roll cutaways (~20 %) placed by passage meaning at phrase gaps."""
import json, random, re
random.seed(11)
c = json.load(open("cut.json")); W = c["words"]; DUR = c["dur"]; FPS = 30; NF = round(DUR * FPS)
norm = lambda s: re.sub(r"[^a-z']", "", s.lower())
# cut-point candidates: gaps between words (body time) with a score (sentence end > comma/gap)
cand = []
for i in range(len(W) - 1):
    g = W[i + 1]["start"] - W[i]["end"]; t = (W[i]["end"] + W[i + 1]["start"]) / 2
    end_s = W[i]["text"].rstrip().endswith((".", "?", "!"))
    if g >= 0.12 or end_s: cand.append(dict(t=t, g=g, sent=end_s, i=i, src=W[i + 1]["src"]))
def snap(t, tol=1.6, want_sent=True):
    c_ = [x for x in cand if abs(x["t"] - t) <= tol]
    if not c_: return round(t * FPS) / FPS
    best = min(c_, key=lambda x: abs(x["t"] - t) - (0.8 if x["sent"] and want_sent else 0) - min(x["g"], 0.6))
    return round(best["t"] * FPS) / FPS
def body_of_src(src):
    for k, w in enumerate(W):
        if w["src"] >= src - 1e-6: return w["start"]
    return DUR
# ---- B-roll slots: (key, raw start second of the passage, length s)
SLOTS = [("s01_steps", 1086, 8.5), ("s02_bigwaves", 1126, 9.5), ("s03_smallwaves", 1186, 8.5), ("s05_papers", 1218, 9.0), ("s06_eyesclosed", 1285, 9.0),
 ("s07_unravel", 1311, 8.5), ("s08_stress", 1326, 9.0), ("s10_droplet", 1400, 8.5), ("s12_mirrorlake", 1494, 9.0), ("s14_joy", 1521, 9.0), ("s15_hall", 1572, 9.5),
 ("s17_candle", 1640, 8.0), ("s18_trail", 1702, 8.5), ("s19_bliss", 1738, 9.0), ("s20_buddha", 1771, 9.5), ("s21_alms", 1791, 9.0), ("s23_fog", 1839, 9.0),
 ("s25_retreat", 1901, 9.0), ("s26_stream", 1947, 8.5), ("s27_phone", 1973, 8.5), ("s28_dawnsit", 2013, 9.0), ("s29_sunset", 2040.3, 7.2)]
shots = []; broll = []
for key, src, ln in SLOTS:
    a = snap(body_of_src(src) - 0.1, tol=2.5); b = snap(a + ln, tol=1.6)
    if b - a < 6.5: b = a + ln
    broll.append(dict(type="broll", key=key, t0=a, t1=b))
broll.sort(key=lambda s: s["t0"])
# ---- talk shots in the gaps between B-roll
LEVELS = [1.08, 1.12, 1.25, 1.35, 1.5]
KEY_PUSH = [["taste", "of", "meditation", "isn't"], ["embrace", "the", "chaos"], ["nirvana", "is", "the", "most", "supreme"], ["attitude", "of", "gratitude"], ["whatever", "drug", "out", "there"]]
def key_times():
    out = []
    for seq in KEY_PUSH:
        for i in range(len(W) - len(seq)):
            if [norm(W[i + k]["text"]) for k in range(len(seq))] == seq: out.append(W[i]["start"]); break
    return out
KT = key_times()
def talk_run(t0, t1):
    """cut [t0,t1) into talking shots"""
    out = []; t = t0; last = None
    while t1 - t > 0.4:
        L = random.choice([3.5, 4.5, 5.5, 6.5, 7.5, 8.5, 10, 12, 15]) if t1 - t > 20 else (t1 - t)
        te = t1 if t1 - (t + L) < 4.0 else snap(t + L, tol=1.6)
        if te <= t + 2.0: te = t1
        z = random.choice([x for x in LEVELS if last is None or abs(x - last) >= 0.12]); z0 = z1 = z
        out.append(dict(type="talk", t0=t, t1=te, z0=z0, z1=z1)); last = z; t = te
    return out
t = 0.0
for b in broll:
    if b["t0"] - t > 0.4: shots += talk_run(t, b["t0"])
    shots.append(b); t = b["t1"]
if DUR - t > 0.4: shots += talk_run(t, DUR)
# the first and last shot: wide-ish open and a settled close
shots[0]["z0"] = shots[0]["z1"] = 1.08
# slow moves: key lines + about 1 in 9 other talk shots (push-in mostly, a few pull-outs)
talks = [s for s in shots if s["type"] == "talk"]
for s in talks:
    if any(s["t0"] - 0.3 <= kt <= s["t1"] and s["t1"] - s["t0"] >= 5 for kt in KT): s["z0"], s["z1"], s["move"] = 1.25, 1.52, "key-push"
n_move = 0
for k, s in enumerate(talks):
    if s.get("move") or s["t1"] - s["t0"] < 6.0 or k % 9 != 4: continue
    if random.random() < 0.8: s["z0"], s["z1"] = random.choice([(1.08, 1.21), (1.25, 1.45), (1.12, 1.28), (1.32, 1.5)]); s["move"] = "push"
    else: s["z0"], s["z1"] = random.choice([(1.5, 1.32), (1.35, 1.12)]); s["move"] = "pull"
# text-card windows need the wide framing (empty wall at the top): static 1.08 / 1.12 there
TC = json.load(open("text_cards.json"))["cards"]
for cd in TC:
    ta = body_of_src(cd["raw"]); tb = ta + cd["dur"]
    for s_ in shots:
        if s_["type"] == "talk" and s_["t0"] < tb and s_["t1"] > ta:
            z = random.choice([1.08, 1.12]); s_["z0"] = s_["z1"] = z; s_.pop("move", None)
# whole frames, contiguous
t = 0.0
for i, s in enumerate(shots):
    s["f0"] = round(s["t0"] * FPS); s["f1"] = round(s["t1"] * FPS) if i < len(shots) - 1 else NF; s["i"] = i
for a, b in zip(shots, shots[1:]): b["f0"] = a["f1"]
json.dump(dict(shots=shots, nf=NF), open("shots.json", "w"), indent=0)
tk = [s for s in shots if s["type"] == "talk"]; br = [s for s in shots if s["type"] == "broll"]
print("shots", len(shots), "talk", len(tk), "broll", len(br), "| broll share %.1f %%" % (100 * sum(s["f1"] - s["f0"] for s in br) / NF),
      "| mean talk shot %.1f s" % (sum(s["f1"] - s["f0"] for s in tk) / FPS / len(tk)), "| slow moves", sum(1 for s in tk if s.get("move")), "| key pushes", [round(k, 1) for k in KT])
