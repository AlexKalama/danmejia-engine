"""find_mentions.py: when does Dan say a brand? -> callout cues.

  find_mentions.py <words.json> <cues.json> [--max 4] [--gap 25] [--busy busy.json] [--dur <piece seconds>]

<words.json>: word timings in the piece's own time, any of: [{"w","s","e"}], [[s, e, word], ...],
transcript segments {"w": [[s, e, word, p], ...]}, a teardown/ElevenLabs {"words": [{"text","start","end"}]},
or sb.py units.json ([{"line": [...], "em": [...]}]).
Rules (references/design.md):
- a brand gets a callout on its first mention; again only when said again >= --gap s later (a brand family,
  Google / Google Maps or Uber / Uber Eats, counts as one);
- brands said within 1.5 s of each other share ONE chip ("Uber · DiDi");
- the chip lands on the brand's first spoken word (-0.08 s) and holds to the end of that sentence
  (min 1.8 s, max 3.2 s), never into the next chip, never inside a busy window (a full-screen card, the giant word);
- at most --max chips per piece (Shorts: 4), the earliest mentions win.
Writes [{"t", "end", "brands": [names], "said": "the words of the line"}]."""
import argparse, json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
norm = lambda w: re.sub(r"[^a-z0-9.'\-]", "", w.lower()).strip(".'-")


def load_words(p):
    j = json.load(open(p)); out = []
    if isinstance(j, dict) and "words" in j:
        j = [w for w in j["words"] if w.get("type", "word") == "word"]
    if isinstance(j, list) and j and isinstance(j[0], dict) and "line" in j[0]:
        j = [w for u in j for w in u["line"] + u["em"]]
    if isinstance(j, list) and j and isinstance(j[0], dict) and "w" in j[0] and isinstance(j[0]["w"], list):
        j = [x for s in j for x in s["w"]]
    for w in j:
        if isinstance(w, dict):
            t = w.get("w", w.get("text", w.get("word"))); s = w.get("s", w.get("start")); e = w.get("e", w.get("end"))
        else:
            s, e, t = w[0], w[1], w[2]
        if t is not None and s is not None: out.append(dict(w=str(t).strip(), s=float(s), e=float(e)))
    return sorted(out, key=lambda x: x["s"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("words"); ap.add_argument("out"); ap.add_argument("--max", type=int, default=4); ap.add_argument("--gap", type=float, default=25.0)
    ap.add_argument("--busy"); ap.add_argument("--dur", type=float); a = ap.parse_args()
    W = load_words(a.words); B = json.load(open(HERE / "brands.json"))["brands"]
    alias = sorted(((tuple(x.split()), b["name"]) for b in B for x in b["aliases"]), key=lambda t: -len(t[0]))
    busy = [tuple(x) for x in json.load(open(a.busy))] if a.busy else []
    toks = [norm(w["w"]) for w in W]; hits = []; i = 0
    while i < len(W):
        hit = next(((n, len(al)) for al, n in alias if tuple(toks[i:i + len(al)]) == al), None)
        if hit: hits.append((i, hit[0])); i += hit[1]
        else: i += 1
    last = {}; groups = []
    for i, name in hits:
        t = W[i]["s"]
        fam = name.split()[0].lower()           # Google / Google Maps, Uber / Uber Eats, Apple / Apple Maps: one family
        if fam in last and t - last[fam] < a.gap: continue
        last[fam] = t
        if groups and t - groups[-1]["t"] <= 1.5 and name not in groups[-1]["brands"]:
            groups[-1]["brands"].append(name); groups[-1]["i_last"] = i; continue
        groups.append(dict(t=t, i=i, i_last=i, brands=[name]))
    cues = []
    for g in groups:
        j = g["i_last"]
        while j < len(W) - 1 and not re.search(r"[.?!]$", W[j]["w"]): j += 1
        t0 = max(0.0, g["t"] - .08); end = min(max(W[j]["e"] + .25, t0 + 1.8), t0 + 3.2)
        if a.dur: end = min(end, a.dur - .1)
        if any(b0 < end and t0 < b1 for b0, b1 in busy): continue
        if cues and t0 < cues[-1]["end"] + .3: cues[-1]["end"] = max(cues[-1]["t"] + 1.2, t0 - .3)
        k = g["i"]
        while k > 0 and not re.search(r"[.?!]$", W[k - 1]["w"]): k -= 1
        cues.append(dict(t=round(t0, 3), end=round(end, 3), brands=g["brands"], said=" ".join(w["w"] for w in W[k:j + 1])))
        if len(cues) >= a.max: break
    json.dump(cues, open(a.out, "w"), indent=1)
    print(f"{len(cues)} callouts:", "; ".join(f"{c['t']:.2f}-{c['end']:.2f} {' · '.join(c['brands'])}" for c in cues))


if __name__ == "__main__":
    main()
