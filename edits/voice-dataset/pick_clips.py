"""List candidate 45-60 s clips (sentence-aligned) from words_<key>.json with cleanliness flags."""
import json, re, sys
FILL = {"um", "uh", "uhm", "erm", "hmm", "mm"}
def norm(w): return re.sub(r"[^a-z0-9']", "", w.lower())
def sentences(W):
    S, cur = [], []
    for i, w in enumerate(W):
        cur.append(i)
        if re.search(r"[.?!]$", w["w"]) or (i + 1 < len(W) and W[i + 1]["s"] - w["e"] > 0.5):
            S.append(cur); cur = []
    if cur: S.append(cur)
    return S
def flags(W, idx):
    t = [norm(W[i]["w"]) for i in idx]; f = []
    if any(x in FILL for x in t): f.append("filler")
    for k in range(len(t) - 1):
        if t[k] and t[k] == t[k + 1]: f.append(f"rep:{t[k]}")
    for k in range(len(t) - 3):
        if t[k:k + 2] == t[k + 2:k + 4]: f.append(f"rep2:{' '.join(t[k:k+2])}")
    lp = [W[i]["p"] for i in idx]
    if min(lp) < 0.25: f.append(f"lowp:{min(lp):.2f}")
    return f
if __name__ == "__main__":
    key = sys.argv[1]; W = json.load(open(f"words_{key}.json")); S = sentences(W)
    for n, s in enumerate(S):
        f = flags(W, s)
        print(f"{n:3d} {W[s[0]]['s']:7.2f}-{W[s[-1]]['e']:7.2f} {'X' if f else ' '} {' '.join(W[i]['w'] for i in s)}  {' '.join(f)}")
