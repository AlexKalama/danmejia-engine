"""txw.py in.wav out.json : large-v3 word-timed transcript, no prompt, no VAD -> [{s, e, text, w: [[s, e, word, p], ...]}]"""
import sys, json
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
segs, _ = m.transcribe(sys.argv[1], language="en", beam_size=5, word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
out = []
for s in segs:
    out.append(dict(s=round(s.start, 2), e=round(s.end, 2), text=s.text.strip(), w=[[round(w.start, 2), round(w.end, 2), w.word.strip(), round(w.probability, 2)] for w in s.words]))
    print(f"{s.start:7.2f} {s.text.strip()}", flush=True)
json.dump(out, open(sys.argv[2], "w"), indent=0)
print("TX-DONE", flush=True)
