import sys, subprocess, numpy as np, cv2, json
sys.path.insert(0, "/Users/aktorking/Downloads/danmejia-engine/vendor/ai-video-editor/plugins/ai-editor/skills/style-edit/scripts")
import face as FACE
FF="/Users/aktorking/.local/bin/ffmpeg"
X="/Users/aktorking/Documents/DAN FREE MIND HUB/CLAUDE EDIT RAW FILES/Shanghai Wisdom - Yuyuan Garden and The Bund/FLOWSTATE 360 MP4/SHANGHAI WISDOM 360.mp4"
for t in sys.argv[1:]:
    eq=f"ftest/eq_{t}.png"
    subprocess.run([FF,"-v","error","-y","-ss",t,"-i",X,"-frames:v","1",eq],check=True)
    img=cv2.imread(eq); H,W=img.shape[:2]; s=cv2.resize(img,(1440,720)); P=360
    pad=np.concatenate([s[:,-P:],s,s[:,:P]],1); det=FACE.detector(pad.shape[1],720); _,fs=det.detect(pad)
    f=max([q for q in (fs if fs is not None else []) if 0.15*720<q[1]+q[3]/2<0.7*720],key=lambda q:q[2])
    yaw=((f[0]+f[2]/2-P)%1440)/1440*360-180; pitch=90-(f[1]+f[3]/2)/720*180; fw=f[2]/1440*360
    print(t,'yaw',round(yaw,1),'pitch',round(pitch,1),'facew',round(fw,1))
    # name, projection, hfov, head height target (fraction from top)
    for nm,proj,hf,head in (("WIDE","flat",104,0.36),("MEDIUM","flat",88,0.38),("CLOSE","flat",74,0.40)):
        vf=2*np.degrees(np.arctan(np.tan(np.radians(hf/2))*9/16))
        pt=pitch-(0.5-head)*vf
        o=f"v360=input=e:output={proj}:yaw={yaw:.2f}:pitch={pt:.2f}:h_fov={hf}:v_fov={vf:.2f}:w=1920:h=1080:interp=lanc"
        if proj=="pannini": o=f"v360=input=e:output=pannini:yaw={yaw:.2f}:pitch={pt:.2f}:h_fov={hf}:w=1920:h=1080:interp=lanc"
        subprocess.run([FF,"-v","error","-y","-i",eq,"-vf",o+f",drawtext=fontfile=/System/Library/Fonts/Helvetica.ttc:text='{nm} {hf}':x=20:y=20:fontsize=40:fontcolor=yellow:box=1:boxcolor=black","-frames:v","1",f"ftest/{t}_{nm}.jpg"],check=True)
