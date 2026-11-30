import json, sys
from faster_whisper import WhisperModel
m=WhisperModel("large-v3",device="cpu",compute_type="int8",cpu_threads=8)
# PROJECT: prompt
P=("Dan Mejia talks on the Bund in Shanghai, China, about travel and life: everything has a checkout date. Pudong, Shanghai skyline, Huangpu River.")
segs,_=m.transcribe(sys.argv[1],word_timestamps=True,vad_filter=False,language="en",beam_size=5,condition_on_previous_text=False,initial_prompt=P)
W=[[w.start,w.end,w.word,round(w.probability,3)] for s in segs for w in s.words]
json.dump(W,open(sys.argv[2],'w')); print(' '.join(w[2].strip() for w in W))
