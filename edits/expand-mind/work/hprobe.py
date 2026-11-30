"""hprobe.py nN ... : every flagged spot of hes.py re-transcribed alone (verbatim prompt) from the SOURCE audio, 2 words of context each side"""
import sys, json, re, subprocess, numpy as np
sys.path.insert(0, "."); import mq
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
P = "Umm, so, so I, I was, uh, like, the the, you know, I mean, ehh, hmm. Yeah, um, it's, it's like..."
n = lambda x: re.sub(r"[^a-z0-9']", "", x.lower())
for N in sys.argv[1:]:
    S = mq.spans(N); v = np.load(f"{N}/voice.npy"); T = json.load(open(f"{N}/work/tx_cut.json"))
    k = 480; en = 20 * np.log10(np.sqrt((v[:len(v) // k * k].reshape(-1, k) ** 2).mean(1)) + 1e-9); thr = max(float(np.percentile(en, 85)) - 26, -50.0)
    def src(t):
        base = 0.0
        for a, b in S:
            if t <= base + (b - a): return a + t - base
            base += b - a
        return S[-1][1]
    flag = set()
    for i, w in enumerate(T):
        if w["e"] - w["s"] > .75: flag.add(i)
        if i and n(w["w"]) == n(T[i - 1]["w"]): flag.add(i)
        if i and w["s"] - T[i - 1]["e"] > .3 and (en[int(T[i - 1]["e"] * 100):int(w["s"] * 100)] > thr).mean() > .3: flag.add(i)
    done = -1; out = []
    for i in sorted(flag):
        if i <= done: continue
        j0, j1 = max(0, i - 2), min(len(T) - 1, i + 2); done = j1
        a, b = T[j0]["s"] - .1, T[j1]["e"] + .1
        y = v[int(a * 48000):int(b * 48000)]; p = "/tmp/claude-501/hp.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "-", p], input=y.astype(np.float32).tobytes())
        segs, _ = m.transcribe(p, language="en", word_timestamps=True, vad_filter=False, initial_prompt=P, condition_on_previous_text=False)
        heard = " ".join(f"{x.word.strip()}@{a + x.start:.2f}" for s in segs for x in s.words)
        print(f"{N} out {a:6.2f}-{b:6.2f} src {src(a):8.2f} | cut-tx: {' '.join(x['w'] for x in T[j0:j1 + 1])}\n      heard: {heard}", flush=True)
