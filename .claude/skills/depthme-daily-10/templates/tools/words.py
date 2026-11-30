"""words.py <audio> -> prints the word-timing JSON the DepthMe templates read ([{"w","s","e"}]).
Uses faster-whisper from the ai-editor venv (~/.ai-video-editor/venv/bin/python tools/words.py voice.wav)."""
import json, sys
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8")
segs, _ = m.transcribe(sys.argv[1], word_timestamps=True, vad_filter=False)
out = [dict(w=w.word.strip(), s=round(w.start, 2), e=round(w.end, 2)) for s in segs for w in s.words]
print(json.dumps(out, separators=(",", ":")))
