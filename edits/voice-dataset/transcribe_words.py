"""Word-level transcript of the two de-paused voice WAVs -> words_<key>.json"""
import json, sys, numpy as np, make_voice_dataset as D
from faster_whisper import WhisperModel
model = sys.argv[1] if len(sys.argv) > 1 else "small"
m = WhisperModel(model, device="cpu", compute_type="int8")
for key, fn in (("gw", "DAN VOICE - GREAT WALL (clean, no pauses).wav"), ("aw", "DAN VOICE - COME TO AWARENESS (clean, no pauses).wav")):
    y = D.load(D.OUT / fn, "anull")[::3].astype(np.float32).copy()
    seg, _ = m.transcribe(y, language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False, vad_filter=False)
    W = [dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3), p=round(w.probability, 3)) for s in seg for w in s.words]
    json.dump(W, open(f"words_{key}.json", "w"))
    print(key, len(W), flush=True)
