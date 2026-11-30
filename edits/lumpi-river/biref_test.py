import cv2, numpy as np, onnxruntime as ort, time, subprocess, json
FF="/Users/aktorking/.local/bin/ffmpeg"
print(ort.get_available_providers())
t=time.time(); S=ort.InferenceSession("models/birefnet-portrait.onnx",providers=["CPUExecutionProvider"]); print("load",round(time.time()-t,1),S.get_providers()); inp=S.get_inputs()[0].name
raw=subprocess.run([FF,"-v","error","-ss","4.8","-i","pieces7/base/b064.mp4","-frames:v","1","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
f=np.frombuffer(raw,np.uint8).reshape(1080,1920,3).copy()
x0,y0,x1,y1=340,360,1560,1080; crop=f[y0:y1,x0:x1]
def mat(c):
    im=cv2.resize(c[...,::-1],(1024,1024),interpolation=cv2.INTER_AREA).astype(np.float32)/255; im=(im-[.485,.456,.406])/[.229,.224,.225]; im=im.transpose(2,0,1)[None].astype(np.float32)
    o=S.run(None,{inp:im})[0]; p=1/(1+np.exp(-o[0,0])) ; return cv2.resize(p,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_CUBIC)
for i in range(2):
    t=time.time(); a=mat(crop); print("inference",round(time.time()-t,2),"s")
A=np.zeros((1080,1920),np.float32); A[y0:y1,x0:x1]=a; np.save("/tmp/lp_a.npy",A)
bg=np.full_like(f,(0,227,255)); out=(f*A[...,None]+bg*(1-A[...,None])).astype(np.uint8); cv2.imwrite("qa/biref_test.png",out[360:980,340:1540])
