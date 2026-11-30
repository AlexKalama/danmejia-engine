"""ftx_words.py nN file.mp4 t0 t1 [t0 t1 ...] : words heard in the finished Short in the given output windows, with their source time"""
import sys, json, subprocess
sys.path.insert(0, "."); import mq
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
P = "Umm, so, so I, I was, uh, like, the the, you know, I mean, ehh, hmm. Yeah, um, it's, it's like..."
N, f = sys.argv[1], sys.argv[2]; R = [(float(a), float(b)) for a, b in zip(sys.argv[3::2], sys.argv[4::2])]
QD = json.load(open(f"{N}/work/q.json"))["frames"] / 30 if __import__("os").path.exists(f"{N}/work/q.json") else 2.8
S = mq.spans(N)
def src(t):
    t -= QD; base = 0.0
    for a, b in S:
        if t <= base + (b - a): return a + t - base
        base += b - a
    return S[-1][1]
p = "/tmp/claude-501/fw.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-ac", "1", "-ar", "16000", p])
segs, _ = m.transcribe(p, language="en", word_timestamps=True, vad_filter=False, initial_prompt=P, condition_on_previous_text=False)
for s in segs:
    for w in s.words:
        if any(a <= w.start <= b for a, b in R): print(f"{w.start:6.2f}-{w.end:6.2f} src {src(w.start):8.2f}-{src(w.end):8.2f} {w.word.strip()}")
print("QD", QD)
