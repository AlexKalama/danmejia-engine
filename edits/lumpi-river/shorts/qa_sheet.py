"""One tile per shot of the final Short (mid-frame; big-word shots at punch +1 s), plus an outro tile. Writes shorts/<sid>/sheet.jpg."""
import json, subprocess, sys
import numpy as np, cv2
FF="/Users/aktorking/.local/bin/ffmpeg"
for s in sys.argv[1:]:
    P=json.load(open(f"shorts/{s}_shots.json")); T=[]
    for i,x in enumerate(P["shots"]):
        t=(x["f0"]+x["f1"])/60
        if x["kind"]=="word": t=P["words"][x["word"]]["at"]+1.0
        if x["kind"]=="hook": t=3.2
        if x["kind"]=="cta": t=x["f1"]/30-1.5
        T.append((t,f'{i} {x["view"]} {x["kind"]}'))
    T.append((P["N"]/30+2,"outro")); tiles=[]
    for t,l in T:
        b=subprocess.run([FF,"-v","error","-ss",f"{t:.3f}","-i",f"shorts/{s}/final.mp4","-frames:v","1","-vf","scale=300:534","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
        im=np.frombuffer(b,np.uint8).reshape(534,300,3).copy(); cv2.rectangle(im,(0,0),(300,24),(0,0,0),-1); cv2.putText(im,f"{t:.1f}s {l}",(4,17),cv2.FONT_HERSHEY_SIMPLEX,.45,(255,255,255),1,cv2.LINE_AA); tiles.append(im)
    while len(tiles)%6: tiles.append(np.zeros((534,300,3),np.uint8))
    rows=[np.hstack(tiles[k:k+6]) for k in range(0,len(tiles),6)]; cv2.imwrite(f"shorts/{s}/sheet.jpg",np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,84]); print(s,"sheet",len(T))
