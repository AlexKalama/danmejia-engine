import json, subprocess, numpy as np
from faster_whisper import WhisperModel
y = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','raw_stereo.wav','-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout, np.float32).copy()
m = WhisperModel("medium", device="cpu", compute_type="int8")
seg, _ = m.transcribe(y, language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False, vad_filter=True)
S = []
for s in seg:
    S.append(dict(s=round(s.start,3), e=round(s.end,3), t=s.text.strip(), w=[dict(w=w.word.strip(), s=round(w.start,3), e=round(w.end,3), p=round(w.probability,3)) for w in s.words]))
    print(f"{s.start:7.1f} {s.text.strip()}", flush=True)
json.dump(S, open("segments.json", "w"))
