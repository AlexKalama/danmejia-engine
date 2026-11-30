"""edge audit: large-v3 on the first 3 s, the last 3 s and 2 s either side of every internal join of each Short's voice; plus the 10 ms energy at each edge"""
import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
FF = "/Users/aktorking/.local/bin/ffmpeg"; m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
for N in sys.argv[1:]:
    O = f"shorts/s{N}/"; E = json.load(open(O + "edl.json")); dur = E["dur"]
    y = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", O + "voice.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    def tx(a, b):
        seg = y[int(a * 16000):int(b * 16000)]; ss, _ = m.transcribe(seg, language="en", beam_size=5, condition_on_previous_text=False, word_timestamps=True)
        return " ".join(f"{w.word.strip()}" for s in ss for w in s.words)
    def db(t): k = int(t * 16000); s = y[max(k - 160, 0):k + 160]; return round(20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9), 1)
    out = [f"S{N} HEAD [{db(0.02)} dB]: {tx(0, 3.0)}", f"S{N} TAIL [{db(dur - .02)} dB]: {tx(dur - 3.0, dur)}"]
    for s in E["segs"][1:]: out.append(f"S{N} JOIN {s['t0']:.2f} [{db(s['t0'])} dB]: {tx(s['t0'] - 2.2, s['t0'] + 2.2)}")
    print("\n".join(out), flush=True)
