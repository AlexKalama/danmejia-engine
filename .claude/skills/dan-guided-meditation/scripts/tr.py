import json
from faster_whisper import WhisperModel
m=WhisperModel("medium",compute_type="int8")
seg,_=m.transcribe("audio16k.wav",word_timestamps=True,vad_filter=False,initial_prompt="Guided meditation by Dan, come to awareness, breath, body, mind, relax.",language="en")
out=[]
for s in seg: out.append(dict(start=s.start,end=s.end,text=s.text.strip(),words=[dict(text=w.word.strip(),start=w.start,end=w.end) for w in s.words]))
json.dump(out,open("transcript.json","w"),indent=1)
open("transcript.txt","w").write("\n".join(f"[{s['start']:.1f}-{s['end']:.1f}] {s['text']}" for s in out))
print(len(out))
