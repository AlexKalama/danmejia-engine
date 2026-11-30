"""Fillers the first transcript skipped but three later decodes confirm: find them in the second transcript of the finished voice, map body time back to raw time, save extra_cuts.json."""
import json, re
c = json.load(open("cut2.json")); SP = c["spans"]
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower())
V = []
for s in json.load(open("vcheck2.json"))["segments"]:
    for w in s["words"]:
        n = norm(w["w"])
        if n: V.append((n, w["s"], w["e"], w["w"].strip()))
ITEMS = [(31, "you know"), (157, "say"), (167, "yeah"), (172, "like you know"), (190, "you know"), (264, "and then"), (388, "no"), (398, "yeah"), (399, "you know maybe have"), (463, "with i was"), (481, "you know it's like"), (482.5, "you know that"), (538, "you know"), (549, "not"), (558, "yeah"), (582, "i just like"), (590, "like"), (610, "you know"), (680, "or whatever"), (737, "is just")]
def raw_of(t):
    for sp in SP:
        d = sp["b"] - sp["a"]
        if sp["t0"] - 1e-3 <= t <= sp["t0"] + d + 1e-3:
            p = sp["a"] + (t - sp["t0"]); return p if p < 40.5 else p + 1036
    near = min(SP, key=lambda s: abs(s["t0"] - t)); p = near["a"]; return p if p < 40.5 else p + 1036
out = [[5.76, 6.02]]; miss = []
for t, ph in ITEMS:
    seq = ph.split(); best = None
    for i in range(len(V) - len(seq) + 1):
        if [V[i + k][0] for k in range(len(seq))] == seq and abs(V[i][1] - t) < 7 and (best is None or abs(V[i][1] - t) < abs(V[best][1] - t)): best = i
    if best is None: miss.append((t, ph)); continue
    a, b = V[best][1], V[best + len(seq) - 1][2]; ra, rb = raw_of(a), raw_of(b)
    ctx = " ".join(v[3] for v in V[max(0, best - 3):best + len(seq) + 3]); print(f"{t:6.1f} {ph:22s} body {a:7.2f}-{b:7.2f} raw {ra:8.2f}-{rb:8.2f} | {ctx}")
    if rb - ra < 2.5: out.append([round(ra, 3), round(rb, 3)])
    else: miss.append((t, ph, "spans a splice", round(ra, 1), round(rb, 1)))
json.dump(out, open("extra_cuts.json", "w")); print("kept", len(out), "missing", miss)
