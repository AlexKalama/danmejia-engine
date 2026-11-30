import wave, numpy as np, json, sys
def rd(p):
    w=wave.open(p); n=w.getnframes(); sw=w.getsampwidth(); ch=w.getnchannels(); b=w.readframes(n)
    if sw==3:
        a=np.frombuffer(b,np.uint8).reshape(-1,3); x=(a[:,0].astype(np.int32)|(a[:,1].astype(np.int32)<<8)|(a[:,2].astype(np.int32)<<16)); x=np.where(x>=1<<23,x-(1<<24),x)/float(1<<23)
    else: x=np.frombuffer(b,np.int16)/32768.
    return x.reshape(-1,ch).T, w.getframerate()
P=sys.argv[1]
for n in sys.argv[2:]:
    X,sr=rd((sys.argv[0] and P)+f'{n}.wav'); tr=json.load(open(f'tx2/{n}.json'))
    sp=np.zeros(X.shape[1],bool)
    for r in tr:
        for w in r['w']: sp[int(w[0]*sr):int(w[1]*sr)]=True
    res=[]
    for c in range(X.shape[0]):
        x=X[c]; 
        # band 300-4000 Hz via FFT frames
        h=2048; F=np.fft.rfftfreq(h,1/sr); band=(F>250)&(F<4000); low=F<150
        e=[];l=[];m=[]
        for i in range(0,len(x)-h,h):
            S=np.abs(np.fft.rfft(x[i:i+h]*np.hanning(h)))**2; e.append(S[band].sum()); l.append(S[low].sum()); m.append(sp[i+h//2])
        e=np.array(e);l=np.array(l);m=np.array(m)
        snr=10*np.log10(np.median(e[m])/np.median(e[~m])) if (~m).sum()>5 else None
        res.append((round(snr,1) if snr else None, round(10*np.log10(np.median(e[m])+1e-12),1), round(10*np.log10(np.median(l)+1e-12),1)))
    print(n,res)
