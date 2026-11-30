"""words_v3.json (block-wise Whisper, src time) -> words_final.json: drop prompt-echo hallucinations, apply the sense corrections (checked against the first transcript and Dan's notes)."""
import json, re
W = json.load(open("words_v3.json"))
norm = lambda s: re.sub(r"[^a-z']", "", s.lower())
# 1. drop hallucinated phrases
HALL = [["guided", "meditation", "by", "dan"], ["www", "mooji", "org"], ["thank", "you", "for", "watching"], ["oh", "shit", "i'm", "so", "sweaty"]]
i = 0; out = []
while i < len(W):
    hit = None
    for h in HALL:
        toks = [norm(x["text"]) for x in W[i:i + 6]]
        toks = [t for t in toks if t]
        if toks[:len(h)] == h or (h[0] == "www" and norm(W[i]["text"]) in ("www", "www.") and i + 2 < len(W)):
            hit = len(h) + (1 if h[0] == "www" and False else 0); break
    if hit:
        # consume exactly the tokens (words may split "www .mooji .org" into 3-4 pieces with punctuation-only tokens)
        n = 0; got = 0
        while got < hit and i + n < len(W):
            if norm(W[i + n]["text"]): got += 1
            n += 1
        i += n; continue
    out.append(W[i]); i += 1
W = out
def seq(i, toks): return all(i + k < len(W) and norm(W[i + k]["text"]) == t for k, t in enumerate(toks))
def setw(i, text): W[i]["text"] = text
res = []; i = 0
while i < len(W):
    w = W[i]; t = norm(w["text"])
    if t == "that" and seq(i + 1, ["will", "come"]): setw(i, "death"); 
    elif t == "wonder": setw(i, re.sub("wonder", "wander", w["text"]))
    elif t == "striving": setw(i, w["text"].replace("striving", "thriving"))
    elif t == "not" and seq(i + 1, ["going", "down", "to", "your", "hips"]): setw(i, "now")
    elif t == "up" and i > 3 and seq(i - 3, ["here", "or", "in", "the"]) is False and norm(W[i - 1]["text"]) == "the" and norm(W[i - 2]["text"]) == "in": setw(i, "lap" + re.sub(r"[a-z]", "", w["text"].lower()))
    elif t == "scatter": setw(i, "scattered")
    elif t == "is" and seq(i + 1, ["sounds", "outside"]) and norm(W[i - 1]["text"]) == "there": setw(i, "are")
    if t == "how" and norm(W[i - 1]["text"]) == "thinking" and seq(i + 1, ["about", "the", "sun"]):
        W[i - 1]["text"] = W[i - 1]["text"].rstrip(".,?"); W[i + 3]["text"] = W[i + 3]["text"].rstrip("?."); i += 1; continue                      # "let's start thinking about the sun"
    if t == "through" and i > 0 and norm(W[i - 1]["text"]) == "down" and seq(i + 1, ["your", "chest"]): setw(i, "to")
    if t == "through" and i > 1 and norm(W[i - 1]["text"]) == "down" and seq(i + 1, ["your", "arms"]): setw(i, "to")
    if t == "through" and seq(i + 1, ["your", "stomach"]) and norm(W[i - 1]["text"]) == "moving": setw(i, "to")
    if t == "of" and seq(i - 1, ["attitude", "of", "that"]): i += 1; continue
    if t == "like" and norm(W[i - 1]["text"]) == "just" and norm(W[i - 2]["text"]) == "is" and seq(i + 1, ["illuminating"]): i += 1; continue
    if t == "and" and seq(i + 1, ["mind", "is", "running"]) and norm(W[i - 1]["text"]) == "mind": i += 2; continue     # "your mind and mind is running away"
    res.append(W[i]); i += 1
W = res
# phrase-level edits that change the word count
fixed = []; i = 0
while i < len(W):
    t = norm(W[i]["text"])
    if t == "just" and seq(i + 1, ["see", "how", "the", "rays"]):             # "Do you see how the rays of the sun is just illuminating"
        a, b = W[i]["start"], W[i]["end"]; m = a + (b - a) * 0.45
        fixed += [dict(W[i], text="Do", end=round(m, 3)), dict(W[i], text="you", start=round(m, 3), end=b)]; i += 1; continue
    if t == "you" and seq(i + 1, ["start", "thinking"]) and norm(W[i - 1]["text"]) != "if":   # "If you start thinking"
        fixed.append(dict(W[i], text="If", start=round(max(W[i]["start"] - 0.22, W[i - 1]["end"] + 0.02), 3), end=round(W[i]["start"] - 0.02, 3)))
        fixed.append(dict(W[i], text="you")); i += 1; continue
    if t == "let's" and seq(i + 1, ["keep", "breathing", "through"]):
        fixed.append(dict(W[i], text="just")); i += 1; continue
    fixed.append(W[i]); i += 1
W = fixed
# drop 'Oh shit' tail etc. beyond the goodbye: keep nothing after 'See you in the next one'
for k in range(len(W) - 1, -1, -1):
    if norm(W[k]["text"]) == "one" and k >= 4 and norm(W[k - 1]["text"]) == "next" and norm(W[k - 4]["text"]) == "see": W = W[:k + 1]; break
json.dump(W, open("words_final.json", "w"), indent=0)
open("transcript_final.txt", "w").write(" ".join(x["text"] for x in W)); print(len(W))

# ---- timing refinement against the cleaned voice energy: the first word of each Whisper block is placed too early (block start); snap such words onto the real speech onset
import numpy as np, wave
wv = wave.open("voice_src16k.wav"); y = np.frombuffer(wv.readframes(wv.getnframes()), dtype=np.int16).astype(np.float32) / 32768
H = int(0.05 * 16000); n = len(y) // H
db = np.array([20 * np.log10(np.sqrt((y[i * H:(i + 1) * H] ** 2).mean()) + 1e-9) for i in range(n)]); act = db > -70
def silent_frac(a, b):
    ia, ib = int(a / 0.05), max(int(b / 0.05), int(a / 0.05) + 1); return float((~act[ia:ib]).mean())
def onset_after(t, lim=1.2):
    i = int(t / 0.05)
    for k in range(i, min(i + int(lim / 0.05), n)):
        if act[k]: return k * 0.05
    return None
shifted = 0
for k, wd in enumerate(W):
    s, e = wd["start"], wd["end"]
    if e - s < 0.12: e = s + 0.12
    if silent_frac(s, e) > 0.6:
        o = onset_after(s)
        if o is not None and o > s:
            d = e - s; s2 = o; e2 = max(s2 + 0.12, min(s2 + d, (W[k + 1]["start"] - 0.02) if k + 1 < len(W) else s2 + d))
            wd["start"], wd["end"] = round(s2, 3), round(e2, 3); shifted += 1; continue
    wd["start"], wd["end"] = round(s, 3), round(e, 3)
# monotonic: no word may start before the previous one starts + 0.05 (shift forward), and ends are clipped to the next start
for k in range(1, len(W)):
    if W[k]["start"] < W[k - 1]["start"] + 0.05: W[k]["start"] = round(W[k - 1]["start"] + 0.05, 3)
    if W[k - 1]["end"] > W[k]["start"]: W[k - 1]["end"] = round(max(W[k]["start"], W[k - 1]["start"] + 0.08), 3)
    if W[k]["end"] < W[k]["start"] + 0.08: W[k]["end"] = round(W[k]["start"] + 0.08, 3)
json.dump(W, open("words_final.json", "w"), indent=0); print("shifted", shifted)
sil = [wd for wd in W if silent_frac(wd["start"], wd["end"]) > 0.7]; print("still mostly-silent words:", len(sil), [(x["text"], x["start"]) for x in sil[:15]])
