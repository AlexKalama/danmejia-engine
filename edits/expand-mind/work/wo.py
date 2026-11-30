"""wo.py sN : the Short's caption words (output time) with the speaker, one line per speaker turn"""
import json, sys; sys.path.insert(0, "."); import mq
N = sys.argv[1]; W = json.load(open(f"{N}/words_out.json")); S = mq.spans(N); T = json.load(open("work/spk.json"))
def src(t):
    base = 0.0
    for a, b in S:
        if t <= base + (b - a) + 1e-6: return a + t - base
        base += b - a
    return S[-1][1]
who = lambda t: next((x[2] for x in T if x[0] - .15 <= t <= x[1] + .15), "?")
line = []; last = None
for w in W:
    k = who(src(w["s"]))
    if k != last: line.append(f"\n[{k}]"); last = k
    line.append(f"{w['w']}@{w['s']:.2f}")
print(" ".join(line)); print("END", round(sum(b - a for a, b in S), 2))
