"""Rank DAN SOUNDTRAX tracks for a calm, drum-free bed: percussiveness (sharp low/high-band onsets), loudness stability, brightness."""
import subprocess, numpy as np, glob, os, json
FF="/Users/aktorking/.local/bin/ffmpeg"; MUS="/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SOUNDTRAX"
res=[]
for p in sorted(glob.glob(MUS+"/*.mp3")):
    raw=subprocess.run([FF,"-v","error","-ss","20","-t","90","-i",p,"-ac","1","-ar","22050","-f","f32le","-"],capture_output=True).stdout
    y=np.frombuffer(raw,dtype=np.float32)
    if len(y)<22050*30: continue
    n=1024; hop=512; w=np.hanning(n); frames=[y[i:i+n]*w for i in range(0,len(y)-n,hop)]
    S=np.abs(np.fft.rfft(np.array(frames),axis=1)); fr=np.fft.rfftfreq(n,1/22050)
    def band(lo,hi): return S[:,(fr>=lo)&(fr<hi)].sum(1)+1e-9
    low=band(40,150); mid=band(150,2000); hi=band(5000,10000)
    # onset strength = positive log-spectral flux in low and high band; percussiveness = peakiness of the flux
    def flux(b): l=np.log(b); d=np.maximum(np.diff(l),0); return d
    fl=flux(low); fh=flux(hi); fm=flux(mid)
    def peak(f): return float(np.percentile(f,99)/(np.mean(f)+1e-6))
    # spectral flatness-ish brightness
    cent=float((S*fr).sum()/S.sum())
    rms=np.sqrt((y.reshape(-1,22050)[:len(y)//22050]**2).mean(1)); stab=float(rms.std()/rms.mean())
    res.append(dict(name=os.path.basename(p),perc_low=round(peak(fl),1),perc_hi=round(peak(fh),1),perc_mid=round(peak(fm),1),centroid=round(cent),stab=round(stab,2)))
res.sort(key=lambda r:r["perc_low"]+r["perc_hi"])
for r in res: print(f'{r["name"]:28s} low={r["perc_low"]:5} hi={r["perc_hi"]:5} mid={r["perc_mid"]:5} centroid={r["centroid"]:5} stab={r["stab"]}')
json.dump(res,open("music_scan.json","w"))
