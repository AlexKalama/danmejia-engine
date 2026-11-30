"""For every caption/transcript disagreement, decode just that moment with three local models and vote: is the caption right, or what the second transcript heard?"""
import json, re, wave, numpy as np
from faster_whisper import WhisperModel
SR = 48000; w = wave.open("voice2_cut.wav"); y = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
peak = lambda s: s / (np.abs(s).max() + 1e-6) * .9
models = {"medium": WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=5), "small.en": WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=5), "base.en": WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=5)}
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", "")).split()
def contains(seq, words):
    if not seq: return False
    return any(words[i:i + len(seq)] == seq for i in range(len(words) - len(seq) + 1))
D = json.load(open("cap_diffs.json")); out = []
for k, d in enumerate(D):
    a = max(0, d["t0"] - 1.3); b = d["t1"] + 1.6; clip = peak(y[int(a * SR):int(b * SR)])
    x = clip[::3].astype(np.float32)      # 16 kHz
    texts = {}
    for name, m in models.items():
        segs, _ = m.transcribe(x, language="en", beam_size=8, vad_filter=False, condition_on_previous_text=False, temperature=0.0); texts[name] = " ".join(s.text.strip() for s in segs)
    votes = dict(cap=0, heard=0)
    for name, t in texts.items():
        ws = norm(t); c_seq = d["before"][-1:] + d["cap"] + d["after"][:1]; h_seq = d["before"][-1:] + d["heard"] + d["after"][:1]
        if contains(c_seq, ws) or (d["cap"] and contains(d["cap"], ws)): votes["cap"] += 1
        if contains(h_seq, ws) or (d["heard"] and contains(d["heard"], ws)): votes["heard"] += 1
    out.append(dict(d, votes=votes, texts=texts)); print(k, flush=True)
json.dump(out, open("cap_votes.json", "w"), indent=0); print("VOTE-DONE", flush=True)
