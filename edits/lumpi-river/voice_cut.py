import json, wave, numpy as np
c = json.load(open("cut.json")); SR = 48000; SPF = SR // 30
w = wave.open("voice_clean.wav"); assert w.getframerate() == SR and w.getnchannels() == 1
y = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32); w.close()
out = []; k = int(0.012 * SR)
for i, s in enumerate(c["spans"]):
    seg = y[s["af"] * SPF: s["bf"] * SPF].copy()
    if i > 0: seg[:k] *= np.linspace(0, 1, k)
    if i < len(c["spans"]) - 1: seg[-k:] *= np.linspace(1, 0, k)
    out.append(seg)
z = np.concatenate(out).clip(-32768, 32767).astype(np.int16)
o = wave.open("voice_cut.wav", "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes(z.tobytes()); o.close()
print("voice_cut", round(len(z) / SR, 3), "s; body dur", c["dur"])
