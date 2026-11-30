"""syncgfx.py nN ... : every graphic in plan.GFXS takes the exact start/end of its shot in plan.SHOTS (and HIDE follows the opaque ones)"""
import sys, re, importlib.util
for N in sys.argv[1:]:
    spec = importlib.util.spec_from_file_location("p", f"{N}/plan.py"); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
    s = open(f"{N}/plan.py").read(); sh = P.SHOTS; hide = []
    for i, (t, k, a) in enumerate(sh):
        if k not in ("gfx", "gfxo"): continue
        name = re.search(r"out/([a-z0-9_]+)\.", a["f"]).group(1); t1 = sh[i + 1][0]
        s = re.sub(rf'(name="{name}", t0=)[\d.]+(, t1=)[\d.]+', rf"\g<1>{t:.2f}\g<2>{t1:.2f}", s)
        if not a.get("plain"): hide.append((round(t, 2), round(t1, 2)))
    s = re.sub(r"^HIDE = .*$", f"HIDE = {hide}", s, flags=re.M)
    open(f"{N}/plan.py", "w").write(s); print(N, "graphics synced", hide)
