"""txcheck.py <wav16k> ... : large-v3 transcript of a cut voice, sentence per line (QA of every join)"""
import sys
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
for p in sys.argv[1:]:
    segs, _ = m.transcribe(p, language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    print("===", p.split("/")[-1])
    for s in segs: print(f"{s.start:6.1f}", s.text.strip(), flush=True)
