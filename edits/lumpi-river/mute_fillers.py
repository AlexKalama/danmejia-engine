"""Last confirmed fillers: silence them in place (timeline and picture stay locked; the music covers the tiny gap)."""
import json, wave, numpy as np, shutil, os
V = [(w["w"].strip(), w["s"], w["e"]) for s in json.load(open("vcheck3.json"))["segments"] for w in s["words"]]
T = [(166.5, ["yeah"]), (171.3, ["you", "know"]), (229.14, ["yeah"]), (235.0, ["you", "know"]), (236.58, ["yeah"]), (542.02, ["not"]), (563.68, ["yeah"])]
SR = 48000
if not os.path.exists("voice2_cut_premute.wav"): shutil.copy("voice2_cut.wav", "voice2_cut_premute.wav")
w = wave.open("voice2_cut_premute.wav"); y = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32); w.close()
norm = lambda s: "".join(c for c in s.lower() if c.isalpha() or c == "'"); F = int(.012 * SR)
for t, seq in T:
    i = min((k for k in range(len(V)) if norm(V[k][0]) == seq[0]), key=lambda k: abs(V[k][1] - t)); j = i + len(seq) - 1
    assert abs(V[i][1] - t) < 1.0, (t, seq, V[i])
    assert [norm(V[i + q][0]) for q in range(len(seq))] == seq, (t, seq)
    a = V[i][1] - .02; b = min(V[j][2] + .08, V[j + 1][1] - .02) if j + 1 < len(V) else V[j][2]
    A, B = int(a * SR), int(b * SR); y[A:B] = 0; y[A - F:A] *= np.linspace(1, 0, F); y[B:B + F] *= np.linspace(0, 1, F); print(f"muted {seq} {a:.2f}-{b:.2f}")
o = wave.open("voice2_cut.wav", "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes(np.clip(y, -32768, 32767).astype(np.int16).tobytes()); o.close()
