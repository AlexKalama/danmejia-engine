"""Temple: cue words for every graphic beat -> ../gfx/cues.json {name: {dur, words: [[word, start, end], ...]}} with times in
seconds from the beat start (the book-doc kit's Cue format). Body-timeline word times come from full/edl.json + tx2."""
import json, full_plan as F
FPS = 30.0
EDL = json.load(open("full/edl.json"))["segs"]
def body_words():
    out = []
    for sg in EDL:
        if sg["kind"] != "say": continue
        for w in F.words(sg["clip"]):
            m = (w["s"] + w["e"]) / 2
            if sg["a"] <= m < sg["b"]: out.append([w["t"], sg["t0"] + (w["s"] - sg["a"]), sg["t0"] + (w["e"] - sg["a"])])
    return out
BW = body_words()
cues = {}
for name, (t0, t1, _) in F.beats().items():
    cues[name] = dict(dur=round(t1 - t0, 3), t0=round(t0, 3), words=[[w, round(max(s - t0, 0), 3), round(e - t0, 3)] for w, s, e in BW if t0 - .05 <= s < t1])
# the title card (over B-roll after the welcome clip) has no words: a fixed 4.5 s
cues["title"] = dict(dur=4.5, t0=0, words=[])
json.dump(cues, open("../gfx/cues.json", "w"), indent=1)
json.dump(BW, open("full/body_words.json", "w"))
for k, v in cues.items(): print(k, v["dur"], " ".join(w[0] for w in v["words"])[:100])
