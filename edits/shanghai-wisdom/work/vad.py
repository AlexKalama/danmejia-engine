import wave, numpy as np
def load(n):
    w=wave.open(f'/Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/clean/{n}.wav'); b=w.readframes(w.getnframes())
    a=np.frombuffer(b,np.uint8).reshape(-1,3); x=(a[:,0].astype(np.int32)|(a[:,1].astype(np.int32)<<8)|(a[:,2].astype(np.int32)<<16)); x=np.where(x>=1<<23,x-(1<<24),x)/float(1<<23)
    return x.astype(np.float32)
def db10(x, sr=48000):
    h=480; n=len(x)//h; e=np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-7; return 20*np.log10(e)
def silences(n, t0, t1, minlen=0.5):
    x=load(n); d=db10(x); fl=np.percentile(d,10); thr=fl+12
    seg=d[int(t0*100):int(t1*100)]; q=seg<thr; out=[]; i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            if (j-i)/100>=minlen: out.append((round(t0+i/100,2),round(t0+j/100,2)))
            i=j
        else: i+=1
    return fl, out
if __name__=='__main__':
    import sys
    print(silences(sys.argv[1], float(sys.argv[2]), float(sys.argv[3])))

def load2(n):
    """the voice the edit uses: dereverbed copy when it exists (clean2/), else the analysis copy"""
    import os
    p = f'/Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work/clean2/{n}.wav'
    if not os.path.exists(p): return load(n)
    w=wave.open(p); b=w.readframes(w.getnframes())
    a=np.frombuffer(b,np.uint8).reshape(-1,3); x=(a[:,0].astype(np.int32)|(a[:,1].astype(np.int32)<<8)|(a[:,2].astype(np.int32)<<16)); x=np.where(x>=1<<23,x-(1<<24),x)/float(1<<23)
    return x.astype(np.float32)
