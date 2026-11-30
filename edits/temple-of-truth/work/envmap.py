import sys, numpy as np, edges
for arg in sys.argv[1:]:
    c, a, b = arg.split(":"); a, b = float(a), float(b); d, thr = edges.env(c)
    i0, i1 = int(a*100), int(b*100)
    print(f"== {c} {a}-{b} thr {thr:.1f}")
    for r in range(i0, i1, 100):
        s = "".join("#" if d[i] >= thr + 6 else ("+" if d[i] >= thr else ".") for i in range(r, min(r+100, i1)))
        print(f"{r/100:7.2f} {s}")
