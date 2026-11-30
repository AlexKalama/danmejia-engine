"""phl.py sN : lines per caption phrase at the caption size (flags 3+ lines and dangling single words)"""
import sys, importlib.util, re; sys.path.insert(0, "."); import build as B
N = sys.argv[1]; sp = importlib.util.spec_from_file_location("p", f"{N}/plan.py"); P = importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
for ph in P.PHRASES:
    if ph.startswith("#"): continue
    t = " ".join(re.sub(r"[\*]", "", x).strip("[]") for x in ph.split() if not (x.startswith("{") and x.endswith("}"))).replace("_", " ")
    L = B.wrap(t, "fonts/PublicSans-Italic.otf", B.CS)
    if len(L) > 2 or (len(L) == 2 and len(L[1].split()) == 1): print("FIX", len(L), L)
print("checked", N)
