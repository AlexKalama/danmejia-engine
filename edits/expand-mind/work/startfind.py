"""startfind.py t0 t1 [t0 t1 ...] : transcribe the cleaned voice from each t0 to t1 (verbatim-ish, no prompt) -> first words"""
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
a_ = sys.argv[1:]
for a, b in zip(map(float, a_[::2]), map(float, a_[1::2])):
    y = np.frombuffer(subprocess.run(["/Users/aktorking/.local/bin/ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", "work/voice_clean.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    s, _ = m.transcribe(y, language="en", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
    print(f"{a:.2f}-{b:.2f}:", " ".join(f"{w.word.strip()}@{a + w.start:.2f}" for x in s for w in x.words), flush=True)
