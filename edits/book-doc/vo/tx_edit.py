import json
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=6)
segs, _ = m.transcribe("vo/edit16.wav", word_timestamps=True, beam_size=5, condition_on_previous_text=False, vad_filter=False)
out = []
for s in segs:
    out.append(dict(s=s.start, e=s.end, t=s.text.strip(), w=[[w.start, w.end, w.word, w.probability] for w in s.words]))
    print(f"{s.start:7.1f} {s.text.strip()}", flush=True)
json.dump(out, open("vo/tx_edit.json", "w"))
print("TX-DONE")
