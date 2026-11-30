"""sprobe.py a b [a b ...] : verbatim transcript of SOURCE audio windows with source word times"""
import sys, subprocess
sys.path.insert(0, "."); import mq
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
P = "Umm, so, so I, I was, uh, like, the the, you know, I mean, ehh, hmm. Yeah, um, it's, it's like..."
a_ = sys.argv[1:]
for a, b in zip(map(float, a_[::2]), map(float, a_[1::2])):
    p = "/tmp/claude-501/sp.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", mq.CLV, "-map", "0:a:0", "-ac", "1", "-ar", "16000", p])
    segs, _ = m.transcribe(p, language="en", word_timestamps=True, vad_filter=False, initial_prompt=P, condition_on_previous_text=False)
    print(f"{a}-{b}:", " ".join(f"{w.word.strip()}@{a + w.start:.2f}-{a + w.end:.2f}" for s in segs for w in s.words), flush=True)
