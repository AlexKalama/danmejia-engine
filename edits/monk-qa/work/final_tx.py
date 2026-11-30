"""final_tx.py file.mp4 ... : verbatim transcript of each finished Short (stutter prompt) and every filler / doubled word it hears"""
import sys, re, subprocess
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
P = "Umm, so, so I, I was, uh, like, the the, you know, I mean, ehh, hmm. Yeah, um, it's, it's like..."
n = lambda x: re.sub(r"[^a-z0-9']", "", x.lower())
for f in sys.argv[1:]:
    p = "/tmp/claude-501/ftx.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-ac", "1", "-ar", "16000", p])
    segs, _ = m.transcribe(p, language="en", word_timestamps=True, vad_filter=False, initial_prompt=P, condition_on_previous_text=False)
    W = [(w.word.strip(), w.start) for s in segs for w in s.words]
    flags = [f"{t:6.2f} {w!r} after {W[i - 1][0]!r}" if i else "" for i, (w, t) in enumerate(W)
             if n(w) in ("uh", "um", "umm", "ah", "eh", "ehh", "hmm") or (i and n(w) == n(W[i - 1][0]) and n(w) not in ("no", "bam", "pam"))]
    print("=====", f.split("/")[-1]); print(" ".join(w for w, _ in W)); print("FLAGS:", [x for x in flags if x] or "none", flush=True)
