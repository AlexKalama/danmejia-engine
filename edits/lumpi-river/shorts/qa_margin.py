"""Measure how far each big word's letters sit from the frame edge, on the overlay at the hold (bright white/yellow ink only)."""
import json, subprocess, sys
import numpy as np
FF="/Users/aktorking/.local/bin/ffmpeg"
def frame(path,t):
    b=subprocess.run([FF,"-v","error","-ss",f"{t:.3f}","-i",path,"-frames:v","1","-f","rawvideo","-pix_fmt","bgra","-"],capture_output=True).stdout
    return np.frombuffer(b,np.uint8).reshape(1920,1080,4)
for s in sys.argv[1:]:
    P=json.load(open(f"shorts/{s}_shots.json"))
    for x in P["shots"]:
        if x["kind"]!="word": continue
        w=P["words"][x["word"]]; at=w["at"]-x["f0"]/30; im=frame(f"mg/v{s}w{x['word']}.mov",at+1.0)
        a=im[...,3]>200; br=(im[...,2]>190)&(im[...,1]>170); m=a&br; m[:230]=False; m[:,:0]=False
        band=m[230:700]; cols=np.where(band.sum(0)>2)[0]; rows=np.where(band.sum(1)>2)[0]
        print(s,w["word"],"left",int(cols.min()),"right",int(1079-cols.max()),"top",int(rows.min()+230),"bottom",int(rows.max()+230),"inkwidth",int(cols.max()-cols.min()+1))
