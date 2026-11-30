import json, re, sys
W = json.load(open("full/words_body.json"))
nz = lambda t: re.sub(r"[^a-z0-9']", "", t.lower())
def find(phrase, hint, end=False):
    p = [nz(x) for x in phrase.split() if nz(x)]; best = None
    for i in range(len(W) - len(p) + 1):
        if all(nz(W[i + k]["w"]) == p[k] for k in range(len(p))):
            d = abs(W[i]["s"] - hint)
            if best is None or d < best[0]: best = (d, i)
    assert best and best[0] < 25, (phrase, hint, best)
    i = best[1]; return (i + len(p) - 1) if end else i
def show(t0, t1):
    print(" ".join(f"{w['w']}@{w['s']:.2f}" for w in W if t0 <= w["s"] < t1))
if __name__ == "__main__":
    show(float(sys.argv[1]), float(sys.argv[2]))
