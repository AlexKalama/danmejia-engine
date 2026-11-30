"""paired.py <run_dir>: within-creator comparison from videos.csv: for each measure, how many creators' winners
(>=2x median) sit above their own controls (median vs median). A sign count, so a big account can't dominate."""
import csv, statistics as st, sys, collections, json
rows = list(csv.DictReader(open(sys.argv[1] + "/videos.csv")))
by = collections.defaultdict(lambda: {"W": [], "C": []})
for r in rows: by[r["handle"]]["W" if r["winner"] == "True" else "C"].append(r)
F = ["duration_s", "wpm", "sent_len_median", "pauses_per_min", "you_per_100w", "first_cut_s", "cuts_per_10s", "median_shot_s", "sfx_per_min", "transitions_per_min", "caption_size_pct", "words_per_caption", "bpm"]
def num(x):
    try: return float(x)
    except: return None
out = {}
for f in F:
    up = dn = eq = 0; d = []
    for h, g in by.items():
        w = [num(r[f]) for r in g["W"] if num(r[f]) is not None]; c = [num(r[f]) for r in g["C"] if num(r[f]) is not None]
        if not w or not c: continue
        mw, mc = st.median(w), st.median(c)
        if mw > mc * 1.05: up += 1
        elif mw < mc * 0.95: dn += 1
        else: eq += 1
        d.append(round(mw - mc, 2))
    out[f] = dict(higher=up, lower=dn, same=eq, n=up + dn + eq)
    print(f"{f:20s} winners higher in {up:2d}, lower in {dn:2d}, same {eq:2d} creators (n={up+dn+eq})")
for f in ["title_on_screen", "caption_present", "has_music"]:
    up = dn = eq = 0
    for h, g in by.items():
        w = [r[f] == "True" for r in g["W"]]; c = [r[f] == "True" for r in g["C"]]
        if not w or not c: continue
        a, b = sum(w) / len(w), sum(c) / len(c)
        up += a > b; dn += a < b; eq += a == b
    out[f] = dict(higher=up, lower=dn, same=eq); print(f"{f:20s} share higher in {up}, lower in {dn}, same {eq}")
json.dump(out, open(sys.argv[1] + "/paired.json", "w"), indent=1)
print({h: (len(g["W"]), len(g["C"])) for h, g in by.items()})
