"""Precise word times for busy scenes: large-v3 on 25 s windows (2 s overlap) of the cleaned voice -> tx_local/NN.json [[s,e,word],...]"""
import sys, json, os, numpy as np, vad
os.makedirs("tx_local", exist_ok=True)
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
for arg in sys.argv[1:]:
    c, a, b = arg.split(":"); a, b = float(a), float(b); x = vad.load(c); out = []; t = a
    while t < b:
        e = min(t + 25, b); y = x[int(t * 48000):int(e * 48000)]; y = y[:len(y) // 3 * 3].reshape(-1, 3).mean(1)
        segs, _ = m.transcribe(y.astype(np.float32), language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
        for s_ in segs:
            for w in s_.words:
                ws = t + w.start
                if ws >= t + (1 if t > a else 0) and (ws < e - 1 or e >= b) and not any(abs(ws - o[0]) < .05 for o in out): out.append([round(ws, 3), round(t + w.end, 3), w.word])
        t = e - 2 if e < b else b
    out.sort(); json.dump(out, open(f"tx_local/{c}.json", "w")); print(c, len(out), flush=True)
