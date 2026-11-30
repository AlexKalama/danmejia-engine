import json,subprocess,sys,numpy as np,cv2,reframe as R
S=json.load(open('full/shots.json'))
def eq(sh,k):
    st=R.OFF[sh["clip"]]["start"]+sh["a"]+(sh.get("k0",0)+k)/R.FPS
    raw=subprocess.run([R.FF,"-v","error","-ss",f"{st:.3f}","-i",R.X,"-frames:v","1","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(R.EH,R.EW,3)
rows=[]
for spec in sys.argv[1:]:
    i,dy,hu=spec.split(','); i=int(i); sh=dict(S[i]); sh['lock']=[sh['lock'][0]+float(dy),sh['lock'][1]]; (sh.update(hu0=float(hu),hu1=float(hu)-.05) if hu!='x' else None)
    t=[]
    for k in (0,sh['n']//3,2*sh['n']//3,sh['n']-2):
        y,p,f=R.params(sh,k); im=R.remap(eq(sh,k),480,270,f,y,p).copy(); cv2.putText(im,f'{i} {dy} {hu} k{k}',(6,20),0,.55,(0,255,255),2); t.append(im)
    rows.append(np.hstack(t))
cv2.imwrite('qa/r6/lockt.jpg',np.vstack(rows))
