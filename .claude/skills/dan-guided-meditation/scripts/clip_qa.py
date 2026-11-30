import cv2, numpy as np, json, sys
from concurrent.futures import ProcessPoolExecutor
M=json.load(open("broll/manifest.json"))
def qa(m):
    p=m.get("realpath") or m["path"]; cap=cv2.VideoCapture(p); fps=cap.get(5) or 30; prev=None; d=[]; sh=[]; n=0; win=(np.hanning(240)[None,:]*np.hanning(135)[:,None]).astype(np.float32)
    nmax=int(min(m["dur"],14)*fps)
    while n<nmax:
        ok,f=cap.read()
        if not ok: break
        g=cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(240,135)).astype(np.float32)
        if prev is not None:
            d.append(float(np.abs(g-prev).mean()))
            (dx,dy),_=cv2.phaseCorrelate(prev,g,win); sh.append((dx,dy))
        prev=g; n+=1
    d=np.array(d); sh=np.array(sh)
    if len(d)<12: return dict(id=m["id"],err="short")
    med=float(np.median(d)); cut=int(((d>25)&(d>8*max(med,0.5))).sum())
    # jitter: high-frequency component of the camera translation (second difference), in px at 240 wide
    j=np.diff(sh,axis=0); jit=float(np.sqrt((j**2).sum(1)).mean()-np.sqrt((np.diff(sh.mean(1)))**2).mean()*0)
    sd=float(np.sqrt((np.diff(sh,2,axis=0)**2).sum(1)).mean())
    return dict(id=m["id"],cat=m["category"],fps=round(fps,2),med=round(med,2),cuts=cut,jit=round(sd,2),desc=m["desc"][:45])
if __name__=="__main__":
    with ProcessPoolExecutor(3) as ex: R=list(ex.map(qa,M))
    json.dump(R,open("clip_qa.json","w"),indent=1)
    for r in sorted([r for r in R if "jit" in r],key=lambda r:-r["jit"])[:30]: print(r)
    print("CUTS:",[(r["id"],r["cuts"]) for r in R if r.get("cuts")])
