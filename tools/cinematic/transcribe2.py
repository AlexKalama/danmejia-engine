"""Independent second transcript of the finished cut voice (domain terms primed), word timestamps. usage: transcribe2.py in.wav out.json"""
import json, sys
from faster_whisper import WhisperModel
m = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
segs, info = m.transcribe(sys.argv[1], word_timestamps=True, vad_filter=True, language="en", beam_size=5, condition_on_previous_text=False,
    initial_prompt="A conversation between two Buddhist monks, Dan and Luang Pi River, about meditation, Samadhi, Khanika Samadhi, Upacara Samadhi, Appana Samadhi, Pali, nirvana, an in-tray of papers.")
res = []
for s in segs:
    res.append(dict(start=round(s.start, 2), end=round(s.end, 2), text=s.text.strip(), words=[dict(w=w.word, s=round(w.start, 2), e=round(w.end, 2)) for w in (s.words or [])])); print(round(s.end), flush=True)
json.dump(dict(segments=res), open(sys.argv[2], "w")); print("VC2-DONE", flush=True)
