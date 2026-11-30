"""hes.py nN : on the CURRENT cut (voice.npy + work/tx_cut.json) list repeats, fillers and voiced gaps (hesitations), in output and source time"""
import sys, json, re, numpy as np
sys.path.insert(0, "."); import mq
N = sys.argv[1]; S = mq.spans(N); v = np.load(f"{N}/voice.npy"); T = json.load(open(f"{N}/work/tx_cut.json"))
k = 480; en = 20 * np.log10(np.sqrt((v[:len(v) // k * k].reshape(-1, k) ** 2).mean(1)) + 1e-9); thr = max(float(np.percentile(en, 85)) - 26, -50.0)
def src(t):
    base = 0.0
    for a, b in S:
        if t <= base + (b - a): return a + t - base
        base += b - a
    return S[-1][1]
n = lambda x: re.sub(r"[^a-z0-9']", "", x.lower())
F = {"uh", "um", "umm", "ah", "eh", "ehh", "hmm", "mm", "er"}
for i, w in enumerate(T):
    tags = []
    if n(w["w"]) in F: tags.append("FILLER")
    if i and n(w["w"]) == n(T[i - 1]["w"]): tags.append("REPEAT")
    if i > 1 and i + 1 < len(T) and n(w["w"]) + n(T[i + 1]["w"]) == n(T[i - 2]["w"]) + n(T[i - 1]["w"]): tags.append("REPEAT2")
    if i:
        g0, g1 = T[i - 1]["e"], w["s"]
        if g1 - g0 > .3:
            fr = (en[int(g0 * 100):int(g1 * 100)] > thr).mean(); tags.append(f"GAP {g1 - g0:.2f}s voiced {fr:.0%}")
    if w["e"] - w["s"] > .8: tags.append(f"LONG {w['e'] - w['s']:.2f}")
    if tags:
        ctx = " ".join(x["w"] for x in T[max(0, i - 4):i + 3])
        print(f"out {w['s']:6.2f} src {src(w['s']):8.2f} {w['w']:<12} {'; '.join(tags):<34} | {ctx}")
