"""Transcribe the finished cut voice around every splice and print it next to the words the edit meant to keep."""
import json, numpy as np, subprocess
from faster_whisper import WhisperModel
FPS = 30000 / 1001; S = json.load(open("full/edl.json"))["segs"]
y = np.frombuffer(subprocess.run(["/Users/aktorking/.local/bin/ffmpeg", "-v", "error", "-i", "full/voice_cut.wav", "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
W = {}
def words(c):
    if c not in W: W[c] = [w for sg in json.load(open(f"tx2/{c}.json")) for w in sg["w"]]
    return W[c]
def kept(s, a, b): return " ".join(w[2].strip() for w in words(s["clip"]) if a <= (w[0] + w[1]) / 2 <= b)
for k in range(1, len(S)):
    p, q = S[k - 1], S[k]
    if p["kind"] != "say" or q["kind"] != "say": continue
    if p["clip"] == q["clip"] and abs(p["b"] - q["a"]) < .004: continue        # seamless continuation
    t = q["t0"]; a, b = int(max(t - 1.6, 0) * 16000), int((t + 1.6) * 16000)
    segs, _ = m.transcribe(y[a:b], language="en", beam_size=5, condition_on_previous_text=False)
    heard = " ".join(s_.text.strip() for s_ in segs)
    want = kept(p, p["b"] - 1.6, p["b"]) + " | " + kept(q, q["a"], q["a"] + 1.6)
    print(f"{t:7.2f}  WANT: {want}\n         HEARD: {heard}", flush=True)
