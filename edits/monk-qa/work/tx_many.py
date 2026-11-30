import sys, json, glob, os
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
for wav in sorted(glob.glob("work/ex_*.wav")):
    out = wav[:-4] + ".json"
    if os.path.exists(out): continue
    segs, _ = m.transcribe(wav, language="en", word_timestamps=True, vad_filter=True)
    res = [{"s": s.start, "e": s.end, "text": s.text.strip(), "words": [{"w": w.word.strip(), "s": w.start, "e": w.end} for w in s.words]} for s in segs]
    json.dump(res, open(out, "w"), indent=1); print("done", wav, flush=True)
print("ALL-DONE")
