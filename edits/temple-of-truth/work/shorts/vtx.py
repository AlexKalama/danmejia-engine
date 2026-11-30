"""vtx.py a:b [a:b ...] : large-v3 words of the long-form BODY voice in each window (body times), no prompt + verbatim prompt"""
import sys, subprocess, numpy as np, os
from faster_whisper import WhisperModel
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
for arg in sys.argv[1:]:
    a, b = map(float, arg.split(":"))
    r = subprocess.run(["/Users/aktorking/.local/bin/ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", "full/voice_final.wav", "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout
    y = np.frombuffer(r, np.float32)
    for tag, pr in (("plain", None), ("verb", "Umm, uh, mhm, I- I mean, like, you know, so, yeah.")):
        segs, _ = m.transcribe(y, language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False, initial_prompt=pr)
        print(f"{arg} {tag}:", " ".join(f"{w.word.strip()}@{a + w.start:.2f}-{a + w.end:.2f}" for s in segs for w in s.words), flush=True)
