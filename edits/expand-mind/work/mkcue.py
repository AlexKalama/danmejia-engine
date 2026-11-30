"""mkcue.py sN name t0 t1 : writes gfx2/cues.json[name] = {dur, t0, words: [[w, s, e] seconds from the graphic's start]} from sN/words_out.json"""
import json, sys, os
N, name, t0, t1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
W = json.load(open(f"{N}/words_out.json")); p = "gfx2/cues.json"; C = json.load(open(p)) if os.path.exists(p) else {}
C[name] = dict(dur=round(t1 - t0, 3), t0=t0, short=N, words=[[w["w"], round(w["s"] - t0, 3), round(w["e"] - t0, 3)] for w in W if t0 - .05 <= w["s"] < t1])
json.dump(C, open(p, "w"), indent=0); print(name, C[name]["dur"], " ".join(f"{w[0]}@{w[1]}" for w in C[name]["words"]))
