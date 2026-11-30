"""wl.py a b : raw large-v3 words with times (and speaker) in [a, b]"""
import json, sys
a, b = float(sys.argv[1]), float(sys.argv[2]); W = [w for s in json.load(open("work/tx_vc.json")) for w in s["w"]]
T = json.load(open("work/spk.json")); who = lambda t: next((x[2] for x in T if x[0] - .05 <= t <= x[1] + .05), "?")
line = []; last = None
for w in W:
    if a <= w[0] <= b:
        k = who(w[0])
        if k != last: line.append(f"\n[{k}]"); last = k
        line.append(f"{w[2]}@{w[0]:.2f}")
print(" ".join(line))
