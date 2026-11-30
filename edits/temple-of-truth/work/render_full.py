"""worker: render_full.py <w> <W> renders shots[w::W] that are not on disk yet (atomic writes)"""
import json, os, sys, reframe as R
w, Wn = int(sys.argv[1]), int(sys.argv[2]); shots = json.load(open("full/shots.json"))
todo = [s for s in shots[w::Wn] if not os.path.exists(s["file_out"])]
# longest first spreads the load
for k, sh in enumerate(todo):
    out = sh["file_out"]; tmp = out.replace(".mp4", f".part{w}.mp4")
    if sh["mode"] == "broll": R.render_broll(sh, tmp)
    elif sh["mode"] == "card": R.render_card(sh, tmp)
    else: R.render_shot(sh, tmp)
    os.replace(tmp, out); print(w, k + 1, "/", len(todo), out, sh["n"], flush=True)
print("WORKER-DONE", w, flush=True)
