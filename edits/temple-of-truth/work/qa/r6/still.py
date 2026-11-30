import json,subprocess,sys,numpy as np,cv2,reframe as R
def frame(clip,t):
    st=R.OFF[clip]["start"]+t
    raw=subprocess.run([R.FF,"-v","error","-ss",f"{st:.3f}","-i",R.X,"-frames:v","1","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(R.EH,R.EW,3)
out=[]
for yaw,pitch,fov,pj in [(-42,4,98,"rect"),(-40,4,106,"stereo")]:
    row=[]
    for t in (78.8,80.5,82.0,82.8,83.1):
        im=R.remap(frame("05",t),640,360,fov,yaw,pitch,pj).copy(); cv2.putText(im,f"{yaw} {pitch} {fov} {t}",(8,24),cv2.FONT_HERSHEY_SIMPLEX,.6,(0,255,255),2); row.append(im)
    out.append(np.hstack(row))
cv2.imwrite("qa/r6/ash140.jpg",np.vstack(out))
