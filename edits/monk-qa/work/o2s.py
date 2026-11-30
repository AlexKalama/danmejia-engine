"""o2s.py nN t ... : output time on the current cut -> source time"""
import sys; sys.path.insert(0, "."); import mq
S = mq.spans(sys.argv[1])
def src(t):
    base = 0.0
    for a, b in S:
        if t <= base + (b - a): return a + t - base
        base += b - a
    return S[-1][1]
print(" ".join(f"{src(float(x)):.2f}" for x in sys.argv[2:]))
