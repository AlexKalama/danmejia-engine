"""Compare what the captions say (subs2.ass word sequence via cut2.json + fixes) with an independent transcript of the finished voice. Prints every disagreement with its time."""
import json, re, difflib, statistics as st
import importlib.util, io, contextlib
spec = importlib.util.spec_from_file_location("cap", "captions2.py"); cap = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(cap)
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower().replace("-", ""))
C = []
for p in cap.phr:
    words = cap.text(p).split(" "); a = p[0]["a"]; b = p[-1]["b"]
    for i, w in enumerate(words): C.append((norm(w), w, a + (b - a) * i / max(len(words), 1)))
# exact word times where the phrase fixes did not change the count
exact = [(norm(cap.clean(w["text"])), w["start"]) for w in cap.W if cap.clean(w["text"])]
V = []
for s in json.load(open("vcheck6.json"))["segments"]:
    for w in s["words"]:
        for part in w["w"].strip().split():
            n = norm(part)
            if n: V.append((n, part, w["s"], w["e"]))
A = [c[0] for c in C]; B = [v[0] for v in V]
sm = difflib.SequenceMatcher(None, A, B, autojunk=False); diffs = 0; deltas = []; DL = []
def mmss(t): t = int(t); return f"{t//60}:{t%60:02d}"
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        deltas += [C[i1 + k][2] - V[j1 + k][2] for k in range(i2 - i1)]; continue
    DL.append(dict(t0=C[min(i1, len(C)-1)][2], t1=C[min(max(i2-1,i1), len(C)-1)][2], cap=[c[0] for c in C[i1:i2]], heard=[v[0] for v in V[j1:j2]], capt=" ".join(c[1] for c in C[i1:i2]), heardt=" ".join(v[1] for v in V[j1:j2]), before=[c[0] for c in C[max(0,i1-3):i1]], after=[c[0] for c in C[i2:i2+3]]))
    diffs += 1; ctx = " ".join(c[1] for c in C[max(0, i1 - 4):i1])
    print(f"[{mmss(C[min(i1, len(C)-1)][2])}] ...{ctx} | CAPTION: {' '.join(c[1] for c in C[i1:i2]) or '(none)'} | HEARD: {' '.join(v[1] for v in V[j1:j2]) or '(none)'}")
json.dump(DL, open("cap_diffs.json", "w"))
print("caption words", len(A), "heard", len(B), "disagreements", diffs, "match %.1f %%" % (100 * sm.ratio()))
# timing on exact word times
sm2 = difflib.SequenceMatcher(None, [e[0] for e in exact], B, autojunk=False); dd = []
for tag, i1, i2, j1, j2 in sm2.get_opcodes():
    if tag == "equal": dd += [(exact[i1 + k][1] - V[j1 + k][2], exact[i1 + k][1]) for k in range(i2 - i1)]
d = [x[0] for x in dd]; print("word start offset caption-vs-heard: median %.3f s, p5 %.3f, p95 %.3f; words off by >0.35 s: %d" % (st.median(d), sorted(d)[int(len(d) * .05)], sorted(d)[int(len(d) * .95)], sum(1 for x in d if abs(x) > .35)))
print("worst:", [(mmss(t), round(x, 2)) for x, t in sorted(dd, key=lambda q: -abs(q[0]))[:12]])
