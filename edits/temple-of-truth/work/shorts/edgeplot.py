"""edgeplot.py t0 t1 : 10 ms energy (dB) of the body voice + large-v3 word times on that stretch (body time)"""
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
FF = "/Users/aktorking/.local/bin/ffmpeg"; a, b = float(sys.argv[1]), float(sys.argv[2])
y = np.frombuffer(subprocess.run([FF, "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", "full/voice_final.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
h = 160; e = 20 * np.log10(np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-9)
print(" ".join(f"{a + k / 100:.2f}:{v:.0f}" for k, v in enumerate(e) if k % 2 == 0))
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=6)
ss, _ = m.transcribe(y, language="en", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
print(" ".join(f"{w.word.strip()}@{a + w.start:.2f}-{a + w.end:.2f}" for s in ss for w in s.words))
