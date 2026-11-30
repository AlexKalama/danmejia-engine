import sys, subprocess
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
f, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); p = "/tmp/claude-501/np.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-ac", "1", "-ar", "16000", p])
segs, _ = m.transcribe(p, language="en", word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
print(f.split("/")[-1][:3], " ".join(f"{w.word.strip()}" for s in segs for w in s.words if a <= w.start <= b))
