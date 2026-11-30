import sys, numpy as np, wave
from faster_whisper import WhisperModel
PRE=19.4333
w_=wave.open("full/voice_final.wav"); sr=w_.getframerate(); ch=w_.getnchannels(); sw=w_.getsampwidth(); b=w_.readframes(w_.getnframes()); v=(np.frombuffer(b,np.int16).astype(np.float32)/32768 if sw==2 else (np.frombuffer(b,np.int32).astype(np.float32)/2**31 if sw==4 else None)).reshape(-1,ch).mean(1)

v=np.convolve(v,np.ones(3)/3,"same")[::3].astype(np.float32); sr=16000
M=WhisperModel('large-v3',device='cpu',compute_type='int8')
P="Dan and Ash talk about anxiety, breath, breathing, breathwork, Nellie and Steph, anicca, impermanence, the Temple of Truth."
for a in sys.argv[1:]:
    m,s=a.split(':'); T=int(m)*60+float(s)-PRE
    x=v[int((T-1.5)*sr):int((T+5)*sr)].astype(np.float32)
    r=[]
    for pr in (None,P):
        seg,_=M.transcribe(x,language='en',initial_prompt=pr,beam_size=5,condition_on_previous_text=False)
        r.append(' '.join(s_.text.strip() for s_ in seg))
    print(a,'| NP:',r[0],'| P:',r[1],flush=True)
