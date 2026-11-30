"""Map edited-video words back to raw time using word n-gram matching; print covered raw ranges."""
import json, re, sys, collections
def words(p):
    d=json.load(open(p)); out=[]
    for s in d["segments"]:
        for w in s["words"]:
            t=re.sub(r"[^a-z0-9']","",w["w"].lower())
            if t: out.append((t,w["s"],w["e"]))
    return out
raw=words("raw_transcript.json"); N=4
idx=collections.defaultdict(list)
for i in range(len(raw)-N+1): idx[tuple(r[0] for r in raw[i:i+N])].append(i)
def cover(path):
    ed=words(path); hits=[]  # (edited_i, raw_i)
    last=0
    for i in range(len(ed)-N+1):
        key=tuple(e[0] for e in ed[i:i+N]); c=idx.get(key)
        if not c: continue
        # prefer the candidate nearest after the previous match (edits keep order mostly)
        j=min(c,key=lambda x: abs(x-last) if x>=last-5 else 10**6+abs(x-last)); hits.append((i,j)); last=j
    # raw word coverage
    cov=[False]*len(raw)
    for i,j in hits:
        for k in range(N): cov[j+k]=True
    return ed,hits,cov
def ranges(cov,gap=6):
    r=[];start=None;lastT=None
    for i,c in enumerate(cov):
        if c:
            if start is None: start=i
            lastT=i
        elif start is not None and i-lastT>gap:
            r.append((start,lastT)); start=None
    if start is not None: r.append((start,lastT))
    return r
if __name__=="__main__":
    tot=[False]*len(raw)
    for p in sys.argv[1:]:
        ed,hits,cov=cover(p)
        print(p,"edited words",len(ed),"matched n-grams",len(hits),"| raw words covered",sum(cov),"of",len(raw))
        for a,b in ranges(cov): print(f"   raw {raw[a][1]:7.1f}-{raw[b][2]:7.1f}  ({raw[b][2]-raw[a][1]:5.1f}s)")
        tot=[x or y for x,y in zip(tot,cov)]
    json.dump(tot,open("cover_all.json","w"))
