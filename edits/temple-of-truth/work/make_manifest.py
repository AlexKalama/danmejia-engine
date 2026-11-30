"""Temple: every graphic beat -> full/mg2/manifest.json [{file, t0, dur}] (+ symlinks to ../gfx/out). Opaque explainers are .mp4
(they cover the picture), overlays are alpha .mov; the assembler lays each one full-frame at its start."""
import json, os, full_plan as F
G = os.path.abspath("../gfx/out"); man = []
for name, (t0, t1, opaque) in sorted(F.beats().items(), key=lambda x: x[1][0]):
    f = f"{name}.mp4" if opaque else f"{name}.mov"
    src = os.path.join(G, f)
    if not os.path.exists(src): print("MISSING", f); continue
    dst = os.path.join("full/mg2", f)
    if os.path.islink(dst) or os.path.exists(dst): os.remove(dst)
    os.symlink(src, dst); man.append(dict(file=f, t0=round(t0, 3), dur=round(t1 - t0, 3), opaque=opaque))
json.dump(man, open("full/mg2/manifest.json", "w"), indent=1); print(len(man), "graphics,", round(sum(m["dur"] for m in man if m["opaque"]), 1), "s full-frame")
