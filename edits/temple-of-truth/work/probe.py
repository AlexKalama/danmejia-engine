"""probe.py clip:t0:t1 ...  -> large-v3 word times inside each window of the cleaned voice (local alignment is far tighter than the long-file pass)"""
import sys, numpy as np, vad, edges
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
for arg in sys.argv[1:]:
    c, a, b = arg.split(":"); a, b = float(a), float(b); x = vad.load(c)[int(a * 48000):int(b * 48000)]
    y = x[:len(x) // 3 * 3].reshape(-1, 3).mean(1)          # 48k -> 16k
    segs, _ = m.transcribe(y.astype(np.float32), language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    d, thr = edges.env(c)
    print(f"== {c} {a}-{b}: " + " ".join(f"{a + w.start:.2f}-{a + w.end:.2f}{w.word}" for s in segs for w in s.words))
    print("   gaps:", [(round(i / 100, 2), round(j / 100, 2)) for i, j in [(i, i) for i in range(int(a * 100), int(b * 100))] if edges.quiet(d, thr, i) and d[i - 1] >= thr])
