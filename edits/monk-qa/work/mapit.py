import json, glob, re, difflib, os
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())
raw = [w for s in json.load(open("work/clv_tx.json")) for w in s["words"]]
R = [norm(w["w"]) for w in raw]
cov = []; rows = []
for f in sorted(glob.glob("work/ex_*.json")):
    name = os.path.basename(f)[3:-5]
    sw = [w for s in json.load(open(f)) for w in s["words"]]
    S = [norm(w["w"]) for w in sw]
    sm = difflib.SequenceMatcher(None, R, S, autojunk=False)
    blocks = [b for b in sm.get_matching_blocks() if b.size >= 4]
    # also try local matches: greedy runs missed by global alignment (reordered pieces)
    used = set(j for b in blocks for j in range(b.b, b.b+b.size))
    i = 0
    while i < len(S) - 5:
        if i in used: i += 1; continue
        key = S[i:i+5]
        hits = [k for k in range(len(R)-5) if R[k:k+5] == key]
        if len(hits) == 1:
            k = hits[0]; n = 5
            while i+n < len(S) and k+n < len(R) and R[k+n] == S[i+n] and (i+n) not in used: n += 1
            blocks.append(difflib.Match(k, i, n)); used |= set(range(i, i+n)); i += n
        else: i += 1
    segs = sorted((raw[b.a]["s"], raw[b.a+b.size-1]["e"], b.size) for b in blocks)
    # merge spans closer than 8 s
    m = []
    for a, e, n in segs:
        if m and a - m[-1][1] < 8: m[-1] = [m[-1][0], max(m[-1][1], e), m[-1][2]+n]
        else: m.append([a, e, n])
    matched = sum(b.size for b in blocks)
    rows.append((name, len(S), matched, m))
    cov += [(a, e, name) for a, e, n in m if n >= 6]
fmt = lambda t: f"{int(t//60)}:{t%60:04.1f}"
for name, n, mt, m in rows:
    print(f"\n## {name}  ({mt}/{n} words matched)")
    for a, e, k in m: print(f"   {fmt(a)} - {fmt(e)}  ({k} words)")
json.dump(sorted(cov), open("work/coverage.json", "w"), indent=1)
