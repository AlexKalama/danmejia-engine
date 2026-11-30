"""mkshort.py sN a b : sN/words_src.json (raw large-v3 words in [a-3, b+3], source time)"""
import json, sys, os
N, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); os.makedirs(f"{N}/work", exist_ok=True)
W = [dict(w=w[2], s=w[0], e=w[1], p=w[3]) for s in json.load(open("work/tx_vc.json")) for w in s["w"] if a - 3 <= w[0] <= b + 3]
json.dump(W, open(f"{N}/words_src.json", "w"), indent=0); print(N, len(W), "words")
