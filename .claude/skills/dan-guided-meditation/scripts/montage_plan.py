import json, re
c = json.load(open("cut.json")); W = c["words"]; norm = lambda s: re.sub(r"[^a-z']", "", s.lower())
def find(seq, after=0):
    for i in range(len(W) - len(seq) + 1):
        if W[i]["src"] >= after and all(norm(W[i + k]["text"]) == seq[k] for k in range(len(seq))): return i
    raise SystemExit(f"not found {seq}")
LINES = [  # (word sequence, first-line text, emphasis text, emphasis starts at word index offset, font family, in_w, in_e)
 (["one", "less", "morning", "to", "be", "here", "in", "planet", "earth"], "one less morning to be here in", "planet Earth", 7, "eh", "softrise", "blur"),
 (["the", "fastest", "we", "go", "the", "quicker", "are", "we", "aiming", "to", "die"], "the fastest we go, the quicker are we", "aiming to die", 8, "ei", "blur", "blur"),
 (["when", "your", "awareness", "is", "big", "your", "problems", "are", "small"], "when your awareness is big, your", "problems are small", 6, "eh", "rise", "blur"),
]
S = []; U = []; t = 0.0
for seq, first, emph, eoff, fam, iw, ie in LINES:
    i = find(seq, 860 if seq[0] == "when" else 0) if seq[0] == "when" else find(seq)
    if seq[0] == "when": i = [k for k in range(len(W)) if W[k]["src"] > 860 and norm(W[k]["text"]) == "when" and [norm(W[k + j]["text"]) for j in range(5)] == seq[:5]][0]
    a = W[i]["start"] - 0.15; b = W[i + len(seq) - 1]["end"] + 0.30
    prev_end = W[i - 1]["end"] if i else 0; nxt = W[i + len(seq)]["start"] if i + len(seq) < len(W) else b + 1
    a = max(a, prev_end + 0.05); b = min(b, nxt - 0.05)
    d = b - a; S.append(dict(a=round(a, 3), b=round(b, 3), t0=round(t, 3)))
    U.append(dict(first=first, emph=emph, te_src=W[i + eoff]["start"], fam=fam, in_w=iw, in_e=ie, t0=round(t + 0.12, 3), te=round(t + (W[i + eoff]["start"] - a), 3), t1=round(t + d - 0.02, 3), top=620)); t += d
json.dump(U, open("montage_units.json", "w"), indent=1); json.dump(dict(S=S, dur=round(t, 3)), open("montage_plan.json", "w"), indent=1)
print([(s["a"], s["b"]) for s in S], round(t, 2))
