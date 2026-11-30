"""phremap.py N [ref.json] : carry Short N's phrases.json onto a changed capwords.json (deleted words leave their phrase,
inserted words join the phrase of the word before them). Run phcheck.py after."""
import json, sys, difflib
n = sys.argv[1]; ref = sys.argv[2] if len(sys.argv) > 2 else f"s{n}/phrases.json"
P = json.load(open(ref)); A = P["words"]; B = [x["w"] for x in json.load(open(f"s{n}/capwords.json"))]
mp = {}; ins = {}
for op, a0, a1, b0, b1 in difflib.SequenceMatcher(a=A, b=B, autojunk=False).get_opcodes():
    if op == "equal":
        for k in range(a1 - a0): mp[a0 + k] = b0 + k
    elif op == "replace" and a1 - a0 == b1 - b0:
        for k in range(a1 - a0): mp[a0 + k] = b0 + k
    else:
        if b1 > b0: ins[b0] = list(range(b0, b1))
        if op == "replace":
            for k in range(min(a1 - a0, b1 - b0)): mp[a0 + k] = b0 + k
owner = {}                                   # new index -> (unit, line)
out = []
for u in P["units"]:
    v = dict(u)
    for ln in ("l1", "l2"):
        if not u.get(ln): continue
        idx = [mp[i] for i in range(u[ln][0], u[ln][1] + 1) if i in mp]
        v[ln] = [min(idx), max(idx)] if idx else None
    out.append(v)
for b0, lst in ins.items():                  # attach inserted words to the line that holds the word before them
    for v in out:
        for ln in ("l2", "l1"):
            if v.get(ln) and v[ln][1] == b0 - 1: v[ln][1] = lst[-1]; break
        else: continue
        break
out = [v for v in out if v.get("l1") or v.get("l2")]
for v in out:
    if not v.get("l1") and v.get("l2") and not v.get("key"): v["l1"], v["l2"] = v["l2"], None
json.dump(dict(words=B, units=out), open(f"s{n}/phrases.json", "w"), indent=0)
print("remapped", len(P["units"]), "->", len(out), "units; inserted", ins)
