"""disf.py nN [a b] : fillers, repeats and stretched words in the verbatim transcript inside [a, b] (default: the cut.json window)"""
import sys, json, re
N = sys.argv[1]; c = json.load(open(f"{N}/cut.json")); a, b = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (c["a"], c["b"])
W = [w for w in json.load(open(f"{N}/words_verb.json")) if a - .1 <= w["s"] <= b]
n = lambda x: re.sub(r"[^a-z0-9']", "", x.lower())
F = {"uh", "um", "umm", "ah", "eh", "ehh", "hmm", "mm", "er", "uhm"}
for i, w in enumerate(W):
    tag = []
    if n(w["w"]) in F: tag.append("FILLER")
    if i and n(w["w"]) == n(W[i - 1]["w"]): tag.append("REPEAT")
    if i > 2 and n(w["w"]) + n(W[i+1]["w"] if i + 1 < len(W) else "") == n(W[i - 2]["w"]) + n(W[i - 1]["w"]): tag.append("REPEAT2")
    if w["e"] - w["s"] > .75: tag.append(f"LONG {w['e'] - w['s']:.2f}")
    if tag:
        ctx = " ".join(x["w"] for x in W[max(0, i - 4):i + 4])
        print(f"{w['s']:8.2f}-{w['e']:8.2f} {w['w']:<12} {','.join(tag):<14} | {ctx}")
