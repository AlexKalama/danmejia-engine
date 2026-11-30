"""timeline.json -> shots.json (v2, Dan 2026-11-19): every B-roll beat is ONE shot from its OWN 4K clip (broll4k/manifest_*.json, slot = beat key).
No clip is used twice. The shot sits in the clip's usable window, centred on it when the window is longer than the shot."""
import json, os, glob, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
T = json.load(open("timeline.json")); FPS = 30
M = {}
for f in sorted(glob.glob("broll4k/manifest_*.json")):
    for m in json.load(open(f)):
        if not os.path.exists(m["file"]): m["file"] = os.path.join(HERE, "broll4k", os.path.basename(m["file"]))
        if os.path.exists(m["file"]): M[m["slot"]] = m
        else: print("no file", m["file"])
DAN = "/Users/aktorking/Documents/DAN FREE MIND HUB/DAN BROLL (Drive)/"
DANS = {"intro": [(DAN + "DAY 1 B-ROLL/E0010017.MP4", 9.3, 13.8), (DAN + "DAY 1 B-ROLL/E0010005.MP4", 2.0, 12.0), (DAN + "DAY 2 B-ROLL/A0010046.MP4", 4.9, 9.0)],
        "monk": [(DAN + "DAY 1 B-ROLL/E0010057.MP4", 3.0, 14.0)], "walk": [(DAN + "DAY 2 B-ROLL/A0010065.MP4", 2.0, 14.0)]}
MOVES = ["in", "out", "left", "right", "in", "up"]
shots = []; missing = []; used = set()
for k, b in enumerate(T["beats"]):
    f0 = round(b["t0"] * FPS); f1 = round(b["t1"] * FPS); d = (f1 - f0) / FPS
    if b["kind"] == "b":
        m = M.get(b["key"])
        if not m: missing.append(b["key"]); continue
        assert m["file"] not in used, f"clip used twice: {m['file']}"; used.add(m["file"])
        a, e = m["usable_window_s"]; e = min(e, m.get("duration", e))
        ss = a + max(0.0, (e - a - d) / 2) if e - a > d else a
        shots.append(dict(kind="b", src=m["file"], ss=round(ss, 3), wend=e, fps=m.get("fps", 30), sx=m.get("subject_x", .5),
                          move=MOVES[k % len(MOVES)], key=b["key"], f0=f0, f1=f1, beat=b["at"], short=max(0.0, round(d - (e - ss), 2))))
    elif b["kind"] == "dan":
        parts = DANS[b["key"]]; n = 1 if d < 6 or len(parts) == 1 else min(len(parts), round(d / 4.2))
        cuts = [f0 + round((f1 - f0) * i / n) for i in range(n + 1)]
        for i in range(n):
            p = parts[i]; shots.append(dict(kind="b", src=p[0], ss=p[1], fps=50, sx=.5, move="in", key="dan_" + b["key"], f0=cuts[i], f1=cuts[i + 1], beat=b["at"]))
    else:
        nm = b["key"] if b["kind"] in ("g", "dv") else "ch" + b["key"].split("|")[0]
        shots.append(dict(kind="g", src=f"gfx/out/{nm}.mp4", ss=0, f0=f0, f1=f1, key=nm, beat=b["at"]))
if missing: print("MISSING clips for", len(missing), "slots:", missing)
assert all(a["f1"] == b["f0"] for a, b in zip(shots, shots[1:])) or missing, "gap between shots"
for s in shots: s["id"] = hashlib.md5(json.dumps({k: s.get(k) for k in ("kind", "src", "ss", "f0", "f1", "move", "res")} | {"v": 2}, sort_keys=True).encode()).hexdigest()[:10]
short = [(s["key"], s["short"]) for s in shots if s.get("short", 0) > .2]
if short: print("shots longer than their clip window (s over):", short)
json.dump(shots, open("shots.json", "w"), indent=0)
print("shots", len(shots), "broll", sum(s["kind"] == "b" for s in shots), "gfx", sum(s["kind"] == "g" for s in shots), "frames", shots[-1]["f1"] if shots else 0)
