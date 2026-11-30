import json, re, wave, numpy as np
from faster_whisper import WhisperModel
V=[(w["w"].strip(),w["s"],w["e"]) for s in json.load(open("vcheck3.json"))["segments"] for w in s["words"]]
SR=48000; w=wave.open("voice2_cut.wav"); y=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
M=WhisperModel("medium",device="cpu",compute_type="int8",cpu_threads=4); S=WhisperModel("small.en",device="cpu",compute_type="int8",cpu_threads=4)
T=[(166,"Yeah"),(171,"you know"),(229,"Yeah"),(234,"you know"),(236,"yeah"),(542,"not"),(563,"Yeah"),(607,"Well"),(629.5,"It takes")]
for t,ph in T:
    near=[v for v in V if abs(v[1]-t)<3.2]; hit=[v for v in near if v[0].lower().strip(",.").startswith(ph.split()[0].lower())]
    h=hit[0] if hit else None; a=max(0,(h[1] if h else t)-1.4); b=(h[2] if h else t)+1.6; x=y[int(a*SR):int(b*SR)]; x=(x/(np.abs(x).max()+1e-6)*.9)[::3].astype(np.float32)
    tm=" ".join(s.text.strip() for s in M.transcribe(x,language="en",beam_size=8,condition_on_previous_text=False)[0]); ts=" ".join(s.text.strip() for s in S.transcribe(x,language="en",beam_size=8,condition_on_previous_text=False)[0])
    print(f"t={t} {ph}: {h} | M: {tm} | S: {ts}")
