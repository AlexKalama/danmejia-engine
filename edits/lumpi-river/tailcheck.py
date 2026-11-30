import wave, sys, numpy as np
SR=48000
def read(p):
    w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
def curve(y):
    h=int(.01*SR); e=np.array([np.sqrt((y[i:i+h]**2).mean())+1e-7 for i in range(0,len(y)-h,h)]); d=20*np.log10(e)
    # falling edges: speech level for 200 ms, then 400 ms that end up >18 dB lower
    idx=[]
    i=30
    while i<len(d)-45:
        pre=np.median(d[i-20:i])
        if pre>np.percentile(d,60) and d[i+40:i+45].mean()<pre-18 and d[i]>pre-6 and d[i+6]<pre-6:
            idx.append(i); i+=60
        else: i+=1
    C=np.array([d[k:k+40]-d[k] for k in idx]); return np.median(C,axis=0),len(idx),idx
a,n,idx=curve(read("voice_raw2.wav")); 
for name in sys.argv[1:]:
    y=read(name); h=int(.01*SR); e=np.array([np.sqrt((y[i:i+h]**2).mean())+1e-7 for i in range(0,len(y)-h,h)]); d=20*np.log10(e)
    C=np.array([d[k:k+40]-d[k] for k in idx]); b=np.median(C,axis=0)
    print(name,"drop dB at +60/+100/+150/+200/+300 ms:",[round(float(b[j]),1) for j in (6,10,15,20,30)])
print("raw edges",n,[round(float(a[j]),1) for j in (6,10,15,20,30)])
