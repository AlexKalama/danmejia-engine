import json,sys
S=json.load(open('full/edl.json'))['segs']; PRE=19.4333; FPS=30
TX={}
def raw(c):
    if c not in TX: TX[c]=[w for sg in json.load(open(f'tx2/{c}.json')) for w in sg['w']]
    return TX[c]
for a in sys.argv[1:]:
    m,s=a.split(':'); T=int(m)*60+float(s)-PRE
    sg=next((x for x in S if x['kind']=='say' and x['t0']<=T<x['t0']+x['n']/FPS),None)
    if not sg: print(a,'no seg'); continue
    r=sg['a']+T-sg['t0']
    print(a, sg['clip'], round(r,2), ' '.join(w[2].strip() for w in raw(sg['clip']) if r-1<=w[0]<=r+4.5))
