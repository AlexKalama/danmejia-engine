"""plan.py: script words <- voice-over word times (vo/words.json after the VO edit; estimated if missing) -> timeline.json + gfx/cues.json
timeline.json: {"dur", "words":[{w,s,e}], "beats":[{at,kind,key,t0,t1}], "texts":[{style,text,t0,t1}]}"""
import json, re, os, difflib, sys
import beats as BT
HERE = os.path.dirname(os.path.abspath(__file__))
raw = open(f"{HERE}/script.md").read().replace("**", "").replace("*", "").replace("’", "'").replace("“", '"').replace("”", '"')
SW = raw.split()                                   # script words with punctuation, in order
norm = lambda w: re.sub(r"[^a-z0-9$]", "", w.lower().replace("#", "u"))
def load_times():
    if os.path.exists(f"{HERE}/vo/words.json"): return json.load(open(f"{HERE}/vo/words.json"))
    t = 1.0; out = []                                # estimate: 2.45 words/s, pauses after . … ?
    for w in SW:
        d = .41 if len(w) < 7 else .55; out.append(dict(w=w, s=round(t, 3), e=round(t + d * .9, 3))); t += d + (.55 if w[-1] in ".?…:" else .12 if w[-1] == "," else 0)
    return out
W = load_times(); assert len(W) == len(SW), (len(W), len(SW))
DUR = W[-1]["e"] + 4.0
def find(phrase, after):
    p = [norm(x) for x in phrase.replace("’", "'").split()]; p = [x for x in p if x]
    for i in range(after, len(SW) - len(p) + 1):
        if all(norm(SW[i + k]) == p[k] for k in range(len(p))): return i
    raise SystemExit(f"phrase not found after word {after}: {phrase}")
beats = []; i = 0
for at, kind, key in BT.B:
    i = find(at, i); beats.append(dict(at=at, kind=kind, key=key, wi=i, t0=round(W[i]["s"] - .12, 3)))
beats[0]["t0"] = 0.0
for a, b in zip(beats, beats[1:]): a["t1"] = b["t0"]
beats[-1]["t1"] = round(DUR, 3)
# Dan 2026-11-19: graphics run longer (chapter cards >= 4 s, explainers >= 7 s) by holding into the next B-roll beat when it can spare it
MINDUR = {"ch": 4.0, "g": 7.0, "dv": 4.0}
for k, b in enumerate(beats[:-1]):
    need = MINDUR.get(b["kind"], 0) - (b["t1"] - b["t0"]); n = beats[k + 1]
    if need > 0 and n["kind"] in ("b", "dan"):
        give = max(0.0, min(need, (n["t1"] - n["t0"]) - 2.2))
        b["t1"] = n["t0"] = round(b["t1"] + give, 3)
    need = MINDUR.get(b["kind"], 0) - (b["t1"] - b["t0"])
    if need > 0 and b["kind"] in ("ch",) and k > 0 and beats[k - 1]["kind"] == "g" and beats[k - 1]["t1"] - beats[k - 1]["t0"] > 10:
        b["t0"] = beats[k - 1]["t1"] = round(b["t0"] - min(need, 1.0), 3)
# ... and B-roll arrives ~1 s before its words (primes the viewer), taken from the previous B-roll shot, never from a graphic
# section dividers (Dan 2026-11-20: no "chapters", only words he is saying): hold >= 2.3 s after their last synced phrase is spoken
import gfx.dividers as DVS
for k, b in enumerate(beats[:-1]):
    if b["kind"] != "dv": continue
    ph = DVS.DV[b["key"]][-1][2]; n = beats[k + 1]
    q = find(ph, b["wi"]); e = W[q + len(ph.split()) - 1]["e"]
    need = e + 2.3 - b["t1"]
    if need > 0 and n["kind"] in ("b", "dan"):
        give = max(0.0, min(need, (n["t1"] - n["t0"]) - 2.0)); b["t1"] = n["t0"] = round(b["t1"] + give, 3)
orig = [b["t1"] - b["t0"] for b in beats]          # quick lists ("The car. The relationship.") lead ~0.3 s, sentences ~1 s
for k in range(1, len(beats)):
    b, p = beats[k], beats[k - 1]
    if b["kind"] in ("b", "dan") and p["kind"] in ("b", "dan"):
        lead = min(1.0, .22 * orig[k - 1], max(0.0, (p["t1"] - p["t0"]) - 1.0))
        p["t1"] = b["t0"] = round(b["t0"] - lead, 3)
texts = []; i = 0
for at, style, txt in BT.T:
    i = find(at, i); j = i + len(at.split()) - 1
    # the text holds until its LAST word is spoken (stacks span several sentences), then to the end of that sentence (or 3.2 s minimum)
    last = norm(txt.split("|")[-1].split()[-1])
    j2 = next((q for q in range(i, min(i + 60, len(SW))) if norm(SW[q]) == last), j)
    k = max(j, j2)
    while k < len(SW) - 1 and SW[k][-1] not in ".?…!": k += 1
    texts.append(dict(at=at, style=style, text=txt, t0=round(W[i]["s"] - .05, 3), t1=round(max(W[k]["e"] + .5, W[i]["s"] + 3.2), 3)))
json.dump(dict(dur=round(DUR, 3), words=W, beats=beats, texts=texts), open(f"{HERE}/timeline.json", "w"), indent=0)
cues = {}
for b in beats:
    if b["kind"] in ("g", "ch", "dv"):
        nm = b["key"] if b["kind"] in ("g", "dv") else "ch" + b["key"].split("|")[0]
        ws = [[x["w"], round(x["s"] - b["t0"], 3), round(x["e"] - b["t0"], 3)] for x in W if b["t0"] - .2 <= x["s"] < b["t1"]]
        cues[nm] = dict(dur=round(b["t1"] - b["t0"], 3), title=b["key"], words=ws)
for t in texts:
    nm = "tx_" + re.sub(r"[^a-z]+", "_", t["text"].lower())[:28].strip("_")
    t["name"] = nm
    cues[nm] = dict(dur=round(t["t1"] - t["t0"] + .4, 3), style=t["style"], text=t["text"],
                    words=[[x["w"], round(x["s"] - t["t0"], 3), round(x["e"] - t["t0"], 3)] for x in W if t["t0"] - .1 <= x["s"] < t["t1"]])
json.dump(dict(dur=round(DUR, 3), words=W, beats=beats, texts=texts), open(f"{HERE}/timeline.json", "w"), indent=0)
json.dump(cues, open(f"{HERE}/gfx/cues.json", "w"), indent=1)
print("dur", round(DUR, 1), "beats", len(beats), "texts", len(texts), "graphics", len(cues), "(estimated)" if not os.path.exists(f"{HERE}/vo/words.json") else "")
