"""Body transcript of the approved long-form with speaker labels, for planning the Shorts (body time = long-form body t)."""
import json, bisect
E = json.load(open("full/edl.json"))["segs"]; W = json.load(open("full/words_body.json"))
TX = {}; SP = {}
def raw(c):
    if c not in TX:
        TX[c] = [w for sg in json.load(open(f"tx2/{c}.json")) for w in sg["w"]]; SP[c] = json.load(open(f"spk/{c}.json"))
    return TX[c], SP[c]
def seg_at(t):
    for s in E:
        if s["t0"] <= t < s["t0"] + s["n"] / 30: return s
out = []; cur = None
for w in W:
    s = seg_at((w["s"] + w["e"]) / 2)
    if s is None or s["kind"] != "say": who = "?"; tag = ""
    else:
        rt = s["a"] + (w["s"] + w["e"]) / 2 - s["t0"]; tx, sp = raw(s["clip"])
        i = min(range(len(tx)), key=lambda k: abs((tx[k][0] + tx[k][1]) / 2 - rt)); who = sp[i]; tag = s["clip"]
    key = (who, tag)
    if cur is None or key != cur[0] or w["s"] - cur[2] > 1.2:
        if cur: out.append(cur)
        cur = [key, w["s"], w["e"], [w["w"]]]
    else: cur[2] = w["e"]; cur[3].append(w["w"])
out.append(cur)
for (who, c), a, b, ws in out:
    print(f"{a:7.2f}-{b:7.2f} {c} {who.upper():3s}: {' '.join(ws)}")
