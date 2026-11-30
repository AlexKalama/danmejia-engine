import subprocess, numpy as np, os
FF="/Users/aktorking/.local/bin/ffmpeg"; FP="/Users/aktorking/.local/bin/ffprobe"; MUS="/Users/aktorking/Documents/DAN FREE MIND HUB/DAN SOUNDTRAX"
for n in ["DARKEST HOUR","COUSIN","SWAYZE","KISS OF HEALTH","SULTAN OF ABABUA","MOONLIGHT","GAZE OF GAZA","STEREOGRAPH","CHERUBIM","Glass Current","Organlight Silences","SKY DADDY"]:
    p=f"{MUS}/{n}.mp3"; d=float(subprocess.run([FP,"-v","error","-show_entries","format=duration","-of","csv=p=0",p],capture_output=True,text=True).stdout)
    raw=subprocess.run([FF,"-v","error","-ss","30","-t","100","-i",p,"-ac","1","-ar","11025","-f","f32le","-"],capture_output=True).stdout
    y=np.frombuffer(raw,dtype=np.float32); h=256
    e=np.array([np.sqrt((y[i:i+h]**2).mean()) for i in range(0,len(y)-h,h)]); f=np.maximum(np.diff(np.log(e+1e-6)),0)
    f=f-f.mean(); ac=np.correlate(f,f,"full")[len(f)-1:]; ac/=ac[0]
    lo,hi=int(0.25*11025/h),int(1.0*11025/h)   # beat periods 0.25-1.0 s (60-240 bpm)
    peak=float(ac[lo:hi].max())
    print(f"{n:22s} dur={d/60:4.1f} min  beat-periodicity={peak:.2f}")
