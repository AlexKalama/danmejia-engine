"""sp.py "a:b+c:d" ... : splice body-voice ranges (30 ms crossfades), transcribe each splice (plain + verbatim prompt)"""
import sys, subprocess, numpy as np, os
from faster_whisper import WhisperModel
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8); R = 16000
y = np.frombuffer(subprocess.run(["/Users/aktorking/.local/bin/ffmpeg", "-v", "error", "-i", "full/voice_final.wav", "-ac", "1", "-ar", str(R), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
F = int(.03 * R)
for arg in sys.argv[1:]:
    out = None; joins = []
    for part in arg.split("+"):
        a, b = map(float, part.split(":")); s = y[int(a * R):int(b * R)].copy()
        s[:F] *= np.linspace(0, 1, F); s[-F:] *= np.linspace(1, 0, F)
        if out is None: out = s
        else: joins.append(len(out) / R); out = np.concatenate([out, s])
    for tag, pr in (("plain", None), ("verb", "Umm, uh, mhm, I- I mean, like, you know, so, yeah.")):
        ss, _ = m.transcribe(out, language="en", beam_size=5, condition_on_previous_text=False, word_timestamps=True, initial_prompt=pr)
        print(arg, tag, "joins", [round(j, 2) for j in joins], "|", " ".join(f"{w.word.strip()}@{w.start:.2f}" for x in ss for w in x.words), flush=True)
