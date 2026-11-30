import cv2, numpy as np, sys, json
def stats(path, max_frames=400):
    cap=cv2.VideoCapture(path); prev=None; d=[]; n=0
    while n<max_frames:
        ok,f=cap.read()
        if not ok: break
        g=cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(240,135)).astype(np.float32)
        if prev is not None: d.append(float(np.abs(g-prev).mean()))
        prev=g; n+=1
    d=np.array(d); 
    if len(d)<10: return None
    med=np.median(d); dup=float((d<0.15*max(med,0.3)).mean()); 
    # judder: 5-frame periodicity => ratio of mean of top 20% diffs to median
    jump=float((d>4*max(med,0.3)).mean())
    return dict(med=round(float(med),2), dup=round(dup,3), jump=round(jump,3), n=len(d))
if __name__=="__main__":
    S=json.load(open("shots.json")); out=[]
    for i,s in enumerate(S):
        if s["type"]!="broll": continue
        st=stats(f"pieces/p{i:03d}.mp4"); fp=json.load(open("broll_probe.json")).get(s["id"],["","","",""])[3]
        out.append((i,s["id"],fp,s["speed"],st)); 
        print(i,s["id"],fp,"sp",s["speed"],st)
