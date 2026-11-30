"""wl.py N t0 t1 : words of Short N between Short times t0-t1, as word@shortTime(bodyTime) from its edl; speaker from the long-form shot"""
import json, sys, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = json.load(open("full/words_body.json")); E = json.load(open(f"shorts/s{sys.argv[1]}/edl.json"))["segs"]
t0, t1 = float(sys.argv[2]), float(sys.argv[3])
out = []
for s in E:
    for w in W:
        if s["a"] <= (w["s"] + w["e"]) / 2 < s["b"]:
            ts = s["t0"] + w["s"] - s["a"]
            if t0 <= ts < t1: out.append(f"{w['w']}@{ts:.2f}({w['s']:.2f})")
    print(f"[seg t0={s['t0']} body {s['a']}-{s['b']}]") if t0 <= s["t0"] < t1 else None
print(" ".join(out))
