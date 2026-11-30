import subprocess, numpy as np, glob, os, json
FF="/Users/aktorking/.local/bin/ffmpeg"; MUS="/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SOUNDTRAX"; SR=22050
res=[]
for p in sorted(glob.glob(MUS+"/*.mp3")):
    y=np.frombuffer(subprocess.run([FF,"-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32)
    n=1024;hop=512;w=np.hanning(n); F=np.lib.stride_tricks.sliding_window_view(y,n)[::hop]*w
    S=np.abs(np.fft.rfft(F,axis=1)); fr=np.fft.rfftfreq(n,1/SR)
    def fl(lo,hi): b=np.log(S[:,(fr>=lo)&(fr<hi)].sum(1)+1e-9); return np.maximum(np.diff(b),0)
    low=fl(40,150); hi=fl(5000,10000); fps=SR/hop; win=int(10*fps)
    # beat periodicity per 10 s window: autocorrelation peak of onset envelope in 0.3-1.2 s lags
    env=low+hi; per=[]
    for i in range(0,len(env)-win,win):
        e=env[i:i+win]-env[i:i+win].mean(); ac=np.correlate(e,e,'full')[win-1:]; ac/=ac[0]+1e-9
        per.append(float(ac[int(.3*fps):int(1.2*fps)].max()))
    cent=float((S*fr).sum()/S.sum())
    res.append(dict(name=os.path.basename(p),dur=round(len(y)/SR),beat_max=round(max(per),2),beat_med=round(float(np.median(per)),2),centroid=round(cent)))
    print(res[-1],flush=True)
json.dump(res,open('mscan.json','w'),indent=1)
