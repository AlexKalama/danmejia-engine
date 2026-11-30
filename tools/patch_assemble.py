"""usage: python3 tools/patch_assemble.py edits/great-wall-N SEED  -> switches assemble_final.py to the shared SFX planner"""
import sys, re
from pathlib import Path
d = Path(sys.argv[1]); seed = int(sys.argv[2]); f = d / "assemble_final.py"; s = f.read_text()
if "sfx_plan" in s: print("already patched", d); sys.exit()
a = s.index("for t, d, n in cuts:"); b = s.index('parts = [mus, vo]')
new = ('import sys as _s, json; _s.path.insert(0, "/Users/aktorking/Downloads/danmejia-engine/tools")\nfrom sfx_plan import plan, icons_from\n'
       f'ev = plan(cuts, icons_from("make_dyn.py"), json.load(open("units.json")), BD, seed={seed})   # v2 SFX: few, varied, HUD/sci-fi/risers/soft hits\n'
       'print("sfx events:", len(ev))\n')
f.write_text(s[:a] + new + s[b:]); print("patched", d)
