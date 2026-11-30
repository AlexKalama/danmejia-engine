import json, numpy as np
F=json.load(open('idfeat.json')); OFF=json.load(open('export_offsets.json'))
def cd(a,b): return ((a-b+180)%360)-180
def clip(t):
    for c,o in OFF.items():
        if o['start']<=t<o['start']+o['dur']: return c
def pick(fl):
    ded=[]
    for f in sorted(fl,key=lambda f:-f[3]):
        if all(abs(cd(f[0],g[0]))>3 or abs(f[1]-g[1])>3 for g in ded): ded.append(f)
    big=max([f[2] for f in ded],default=0)
    return sorted([f for f in ded if f[2]>max(6,.45*big) and -30<f[1]<28],key=lambda f:-f[2])[:2]
for c in ['05','06','07','08']:
    d=[]
    for t,fl in F:
        if clip(t)!=c: continue
        fl=pick(fl)
        if len(fl)==2: d.append((abs(fl[0][4]-fl[1][4]),abs(fl[0][5]-fl[1][5])))
    d=np.array(d); print(c,len(d),'beard diff med',np.median(d[:,0]).round(3),'hat diff med',np.median(d[:,1]).round(3))
print('---- known frames (yaw of Dan / Ash from the verified idcheck rows)')
TD={n:json.load(open(f'track_{n}.json')) for n in ('dan','ash')}
def near(L,t): return min((x for x in L if x[1] is not None),key=lambda x:abs(x[0]-t))
for c,t in (('06',150),('06',340),('05',380),('05',520),('07',300)):
    te=OFF[c]['start']+t; r=min(F,key=lambda x:abs(x[0]-te)); fl=pick(r[1])
    d=near(TD['dan'],te)[1]; a=near(TD['ash'],te)[1]
    for f in fl:
        who='DAN' if abs(cd(f[0],d))<abs(cd(f[0],a)) else 'ASH'
        print(c,t,who,'yaw',f[0],'beard',f[4],'hat',f[5])
