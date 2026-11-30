"""phcheck.py N : validate shorts/sN/phrases.json against shorts/sN/capwords.json (coverage, order, line widths at the real font sizes)"""
import json, sys, os, re
from PIL import ImageFont
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = "/Users/aktorking/Downloads/danmejia-engine/library/fonts"
fYU = ImageFont.truetype(f"{F}/YUHelveticaBold.ttf", 88); fBH = ImageFont.truetype(f"{F}/BodoniHBoldItalic.ttf", 138); fB72 = ImageFont.truetype(f"{F}/Bodoni72BookItalic.ttf", 110)
ww = lambda t: .95 * (fYU.getlength(t) * .94 - 5 * (len(t) - 1)); wy = lambda t: .97 * (fBH.getlength(t) - 8 * (len(t) - 1)); wb = lambda t: .97 * (fB72.getlength(t) - 3 * (len(t) - 1))
N = sys.argv[1]; cw = json.load(open(f"shorts/s{N}/capwords.json")); P = json.load(open(f"shorts/s{N}/phrases.json"))
W = [w["w"] for w in cw]; bad = 0
if P["words"] != W: print("FAIL: 'words' differs from capwords.json"); bad += 1
cov = []
for k, u in enumerate(P["units"]):
    for key in ("l1", "l2"):
        if u.get(key): cov += list(range(u[key][0], u[key][1] + 1))
    if u.get("key") and not u.get("l2"): print(f"FAIL unit {k}: key=true needs l2"); bad += 1
    l1 = " ".join(W[i] for i in range(u["l1"][0], u["l1"][1] + 1)) if u.get("l1") else ""
    l2 = " ".join(W[i] for i in range(u["l2"][0], u["l2"][1] + 1)).strip(" ,.") if u.get("l2") else ""
    if l1 and ww(l1) > 690: print(f"FAIL unit {k}: white line too wide ({ww(l1):.0f} px > 690): '{l1}'"); bad += 1
    if l2:
        if u.get("key"):
            if wy(l2) > 690 and wb(l2) > 690: print(f"FAIL unit {k}: key phrase too wide even in Bodoni italic ({wb(l2):.0f} px): '{l2}'"); bad += 1
        elif ww(l2) > 690: print(f"FAIL unit {k}: second white line too wide ({ww(l2):.0f} px): '{l2}'"); bad += 1
    s = cw[(u.get("l1") or u["l2"])[0]]["s"]; e = cw[(u.get("l2") or u["l1"])[1]]["e"]
    if e - s < .45 and not u.get("key"): print(f"note unit {k}: only {e - s:.2f} s on screen: '{l1} / {l2}'")
if cov != list(range(len(W))):
    miss = sorted(set(range(len(W))) - set(cov)); dup = sorted({i for i in cov if cov.count(i) > 1})
    print("FAIL coverage: missing", miss[:20], "duplicated", dup[:20], "order ok" if sorted(cov) == cov else "OUT OF ORDER"); bad += 1
print(f"S{N}: {len(P['units'])} units, {sum(1 for u in P['units'] if u.get('key'))} key phrases ->", "OK" if not bad else f"{bad} problem(s)")
