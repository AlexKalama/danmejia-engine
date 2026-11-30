import sys, json
from faster_whisper import WhisperModel
wav, out, model = sys.argv[1], sys.argv[2], sys.argv[3]
m = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=8)
segs, info = m.transcribe(wav, language="en", word_timestamps=True, vad_filter=True, beam_size=5)
res = []
for s in segs:
    res.append({"s": s.start, "e": s.end, "text": s.text.strip(), "words": [{"w": w.word.strip(), "s": w.start, "e": w.end, "p": w.probability} for w in s.words]})
    print(f"{s.start:8.2f} {s.text.strip()}", flush=True)
json.dump(res, open(out, "w"), indent=1)
print("TX-DONE", out)
