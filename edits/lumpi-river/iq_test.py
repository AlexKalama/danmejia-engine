"""Which voice version keeps the consonants? Decode the same 150 s of the cut with medium Whisper for each processing option and score against the caption text."""
import json, re, wave, subprocess, difflib, numpy as np
from faster_whisper import WhisperModel
FF = "/Users/aktorking/.local/bin/ffmpeg"; SR = 48000; M = "/Users/aktorking/Downloads/danmejia-engine/library/models/rnnoise-bd.rnnn"
c = json.load(open("cut2.json"))
def rd(p):
    w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
def cut(y):
    out = []
    for sp in c["spans"]:
        a = int(round(sp["a"] * SR)); n = int(round((sp["f1"] - sp["f0"]) / 30 * SR)); s = y[a:a + n].copy(); m = int(sp["mute"] * SR)
        if m: s[:m] = 0
        out.append(s)
    return np.concatenate(out)
EQ = "equalizer=f=150:t=q:w=1.0:g=1.5,equalizer=f=360:t=q:w=1.2:g=-2.5,equalizer=f=3200:t=q:w=1.2:g=2.2,equalizer=f=10000:t=q:w=1.5:g=1.0"
def proc(name, af):
    subprocess.run([FF, "-v", "error", "-y", "-i", "voice_raw2.wav", "-af", af, "-ar", str(SR), "-ac", "1", f"/tmp/iq_{name}.wav"], check=True); return rd(f"/tmp/iq_{name}.wav")
V = {"raw": rd("voice_raw2.wav"), "current": rd("voice2_clean.wav"),
     "rnn60_eq": proc("a", f"highpass=f=75,arnndn=m={M}:mix=0.6,{EQ}"), "rnn85_eq": proc("b", f"highpass=f=75,arnndn=m={M}:mix=0.85,{EQ}"), "fft_eq": proc("c", f"highpass=f=75,afftdn=nr=10:nf=-42,{EQ}")}
m = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=8)
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")).split()
A0, A1 = 300.0, 450.0; ref = norm(" ".join(w["text"] for w in c["words"] if A0 <= w["start"] < A1))
for name, y in V.items():
    z = cut(y)[int(A0 * SR):int(A1 * SR)]; z = z / (np.abs(z).max() + 1e-6) * .9
    segs, _ = m.transcribe(z[::3].astype(np.float32), language="en", beam_size=5, vad_filter=True, condition_on_previous_text=False)
    hyp = norm(" ".join(s.text for s in segs)); print(f"{name:10s} match {difflib.SequenceMatcher(None, ref, hyp, autojunk=False).ratio()*100:.1f} %  words {len(hyp)}/{len(ref)}", flush=True)
