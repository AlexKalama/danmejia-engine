"""judge.py jobs.json : each job {name, spans:[[a,b],...]} = candidate source spans (with >= 5 s context either side);
spliced exactly like the build (mq.voice) and transcribed with final_tx's settings, so repeats are judged in context."""
import sys, json, subprocess, numpy as np
sys.path.insert(0, "."); import mq
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
P = "Umm, so, so I, I was, uh, like, the the, you know, I mean, ehh, hmm. Yeah, um, it's, it's like..."
for J in json.load(open(sys.argv[1])):
    v = mq.voice(J["spans"]); p = "/tmp/claude-501/jd.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "-", "-ar", "16000", p], input=v.astype(np.float32).tobytes())
    segs, _ = m.transcribe(p, language="en", word_timestamps=True, vad_filter=False, initial_prompt=(None if __import__("os").environ.get("NOP") else P), condition_on_previous_text=False)
    print(f"{J['name']:>10}: " + " ".join(w.word.strip() for s in segs for w in s.words), flush=True)
