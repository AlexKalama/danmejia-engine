"""svtx.py N a:b ... : transcribe windows of Short N's own voice.wav (Short times)"""
import sys, subprocess, numpy as np, os
from faster_whisper import WhisperModel
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
y = np.frombuffer(subprocess.run(["/Users/aktorking/.local/bin/ffmpeg", "-v", "error", "-i", f"shorts/s{sys.argv[1]}/voice.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
for arg in sys.argv[2:]:
    a, b = map(float, arg.split(":")); s = y[int(a * 16000):int(b * 16000)]
    ss, _ = m.transcribe(s, language="en", beam_size=5, condition_on_previous_text=False, word_timestamps=True)
    print(f"S{sys.argv[1]} {arg}:", " ".join(f"{w.word.strip()}@{a + w.start:.2f}" for x in ss for w in x.words), flush=True)
