"""render_some.py <w> <W> <t0> <t1> [<t0> <t1> ...]: render the shots of full/shots.json that overlap the given body windows (atomic)"""
import json, os, sys, reframe as R
w, Wn = int(sys.argv[1]), int(sys.argv[2]); win = [(float(a), float(b)) for a, b in zip(sys.argv[3::2], sys.argv[4::2])]
S = json.load(open("full/shots.json")); F = 30.0
sel = [s for s in S if any(s["t0"] < b and s["t0"] + s["n"] / F > a for a, b in win)]
todo = [s for s in sel[w::Wn] if not os.path.exists(s["file_out"])]
for k, sh in enumerate(todo):
    out = sh["file_out"]; tmp = out.replace(".mp4", f".part{w}.mp4")
    if sh["mode"] == "broll": R.render_broll(sh, tmp)
    elif sh["mode"] == "card": R.render_card(sh, tmp)
    else: R.render_shot(sh, tmp)
    os.replace(tmp, out); print(w, k + 1, "/", len(todo), sh["mode"], sh.get("size", ""), out, sh["n"], flush=True)
print("SOME-DONE", w, flush=True)
