"""Where each clip starts inside the FlowState export: cross-correlate 8 s of each clip (head and tail) against the export audio (8 kHz mono).
In: export_8k.wav, <ref8k_dir>/rNN.wav (prep_audio.sh). Out: export_offsets.json {NN: {start, dur, head, tail}} (corr ~1.0 = locked)."""
import wave, numpy as np, json, os, proj
S = proj.ref8k_dir + '/'      # Shanghai: these 8 kHz refs lived in a scratch folder
def rd(p):
    w=wave.open(p); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; return x
E=rd('export_8k.wav'); SR=8000
def xc(a,b):
    n=1<<int(np.ceil(np.log2(len(a)+len(b))))
    return np.fft.irfft(np.fft.rfft(a,n)*np.conj(np.fft.rfft(b,n)),n)
res={}; guess=0.0
CLIPS = sorted(f[1:3] for f in os.listdir(S) if f.startswith('r') and f.endswith('.wav'))   # Shanghai: 01..13
for n in CLIPS:
    r=rd(S+f'r{n}.wav'); dur=len(r)/SR
    out={}
    for tag,t0 in (('head',2.0),('tail',dur-12.0)):
        seg=r[int(t0*SR):int((t0+8)*SR)]
        lo=max(0,int((guess+t0-20)*SR)); hi=min(len(E),int((guess+t0+40)*SR))
        win=E[lo:hi]; c=xc(win,seg); k=int(np.argmax(c[:len(win)-len(seg)]))
        # subsample
        y0,y1,y2=c[k-1],c[k],c[k+1]; d=0.5*(y0-y2)/(y0-2*y1+y2) if (y0-2*y1+y2)!=0 else 0
        pos=(lo+k+d)/SR; off=pos-t0
        seg2=E[lo+k:lo+k+len(seg)]; corr=float(np.dot(seg,seg2)/(np.linalg.norm(seg)*np.linalg.norm(seg2)+1e-9))
        out[tag]=(round(float(off),4),round(corr,3))
    res[n]={'start':out['head'][0],'dur':dur,'head':out['head'],'tail':out['tail']}
    print(n,round(dur,3),out,flush=True)
    guess=out['head'][0]+dur
json.dump(res,open('export_offsets.json','w'),indent=1)
