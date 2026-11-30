"""v2 hook plan + spec for hook/title graphics."""
import json, re
d = json.load(open("raw_transcript.json")); W = [w for s in d["segments"] for w in s["words"]]
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower())
def t_of(seq, after):
    seq = seq.split()
    for i in range(len(W) - len(seq)):
        if W[i]["s"] >= after and [norm(W[i + k]["w"]) for k in range(len(seq))] == seq: return W[i]["s"], W[i + len(seq) - 1]["e"]
    raise SystemExit(seq)
H = [("h1", *t_of("i close my eyes the only thing i see is chaos", 1284), t_of("chaos", 1289)[0], "the only thing I see is", "CHAOS", "c13_hook_monk", 1400),
     ("h2", *t_of("the mind or meditation first reveals chaos in order to dissolve it", 1290), t_of("dissolve", 1296)[0] - .55, "meditation first reveals chaos", "TO DISSOLVE IT", "talk", 1560),
     ("h3", *t_of("whatever drug out there whatever other experience out there it does not compare", 1758), t_of("does", 1762)[0], "whatever drug out there", "DOES NOT COMPARE", "c01_murmuration", 1700)]
S = []; spec = []; t = 0.0
for hid, a, b, em, small, big, base, w in H:
    a -= .08; b += .22; d_ = round((b - a) * 30) / 30
    S.append(dict(id=hid, a=round(a - 1036, 3), b=round(a - 1036 + d_, 3), t0=round(t, 3), base=base)); spec.append(dict(id=hid, type="q", dur=d_, small=small, big=big, at=round(max(.05, em - a - .08), 2), w=w, h=240, ks=86)); t += d_
spec.append(dict(id="title", type="title", dur=3.6))
json.dump(dict(S=S, dur=round(t, 3)), open("hook_plan.json", "w"), indent=0); json.dump(spec, open("mg/spec_hook.json", "w"), indent=0)
print(round(t, 2), [(s["id"], s["t0"], round(s["b"] - s["a"], 2)) for s in S])
