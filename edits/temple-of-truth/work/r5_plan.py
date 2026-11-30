"""r5: compare new chunks with r4's; every chunk before the change must match, every one after must be shifted by the insert. Prints the changed chunk index."""
import json
O = json.load(open("full/bak_round4_out/chunks.json")); N = json.load(open("full/asm/chunks.json"))
d = sum(s["n"] for s in json.load(open("full/shots.json"))) - sum(s["n"] for s in json.load(open("full/bak_r5_in/shots.json")))
assert len(O) == len(N), (O, N)
ch = [i for i, (o, n) in enumerate(zip(O, N)) if not (o == n or (o[0] + d == n[0] and o[1] + d == n[1]))]
assert len(ch) == 1, (ch, O, N, d); k = ch[0]
assert N[k][0] == O[k][0] and N[k][1] == O[k][1] + d, (O[k], N[k], d)
assert all(o == n for o, n in zip(O[:k], N[:k])) and all(o[0] + d == n[0] for o, n in zip(O[k + 1:], N[k + 1:]))
import sys; print(k); print("insert", d, "frames; chunk", k, O[k], "->", N[k], file=sys.stderr)
