"""voice_clean.py : the whole raw voice, levelled and cleaned -> voice_clean.wav (mono 48 k, same length as the raw).
Dan wears the lav; Luang Pi Peem reaches it ~10 dB quieter. Turns: long monologues locked by hand (from the transcript), the quick
back-and-forth zones labelled per word by level (spk.py logic, 2-word smoothing). Luang Pi Peem's turns get +GAIN dB with 120 ms ramps
centred in the gap between the two speakers' words. Then: 70 Hz high-pass, light RNNoise, gentle FFT denoise, close-mic EQ, 2:1 glue."""
import json, subprocess, numpy as np
FF = "/Users/aktorking/.local/bin/ffmpeg"; SR = 48000; GAIN = 9.5
LOCK = dict(dan=[(0, 63.0), (176.0, 199.0), (268.6, 341.6), (446.6, 479.0), (562.5, 580.8), (678.0, 720)],
            lp=[(63.0, 175.95), (199.0, 241.2), (246.0, 268.5), (341.7, 446.5), (533.0, 562.4), (581.0, 620.6), (645.0, 678.0)])
y = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", "raw48.wav", "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout, np.float32).copy()
k = 480; en = 20 * np.log10(np.sqrt((y[:len(y) // k * k].reshape(-1, k) ** 2).mean(1)) + 1e-9)
W = [w for s in json.load(open("tx_raw.json")) for w in s["w"]]
def locked(t):
    for who, rr in LOCK.items():
        if any(a <= t < b for a, b in rr): return who
    return None
lab = []
for w in W:
    l = locked((w[0] + w[1]) / 2)
    if l is None:
        a, b = int(w[0] * 100), max(int(w[1] * 100), int(w[0] * 100) + 3); l = "dan" if np.percentile(en[a:b], 85) > -30.5 else "lp"
    lab.append(l)
for i in range(1, len(lab) - 1):
    if lab[i - 1] == lab[i + 1] != lab[i] and locked((W[i][0] + W[i][1]) / 2) is None: lab[i] = lab[i - 1]
turns = []
for w, l in zip(W, lab):
    if turns and turns[-1][2] == l: turns[-1][1] = w[1]
    else: turns.append([w[0], w[1], l])
json.dump(turns, open("spk.json", "w"))
# gain envelope (dB) at 10 ms, switching in the middle of the gap between turns
g = np.zeros(len(en)); 
for i, (a, b, l) in enumerate(turns):
    lo = (turns[i - 1][1] + a) / 2 if i else 0.0; hi = (b + turns[i + 1][0]) / 2 if i + 1 < len(turns) else len(en) / 100
    if l == "lp": g[int(lo * 100):int(hi * 100)] = GAIN
ker = np.ones(12) / 12; g = np.convolve(g, ker, "same")
gs = np.interp(np.arange(len(y)) / SR, np.arange(len(g)) / 100, g)
y = (y * 10 ** (gs / 20)).astype(np.float32)
y.tofile("_lev.f32")
M = "/Users/aktorking/Downloads/danmejia-engine/library/models/rnnoise-bd.rnnn"
EQ = "deesser=i=0.25:f=0.5,equalizer=f=150:t=q:w=1.0:g=1.2,equalizer=f=360:t=q:w=1.2:g=-2.0,equalizer=f=3200:t=q:w=1.2:g=2.0,equalizer=f=10000:t=q:w=1.5:g=0.8"
af = f"highpass=f=70:p=2,arnndn=m={M}:mix=0.65,afftdn=nr=6:nf=-48:tn=1,{EQ},acompressor=threshold=-24dB:ratio=2:attack=12:release=180:makeup=1"
subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "_lev.f32", "-af", af, "-ar", str(SR), "-c:a", "pcm_f32le", "voice_clean.wav"], check=True)
import os; os.remove("_lev.f32")
z = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", "voice_clean.wav", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
e2 = 20 * np.log10(np.sqrt((z[:len(z) // k * k].reshape(-1, k) ** 2).mean(1)) + 1e-9)
for a, b, l in [(30, 44, 'dan'), (77, 94, 'lp'), (300, 320, 'dan'), (376, 394, 'lp'), (581, 600, 'lp')]:
    print(l, "p85 %.1f floor %.1f" % (np.percentile(e2[a * 100:b * 100], 85), np.percentile(e2[a * 100:b * 100], 10)))
print("turns", len(turns), "len", len(z) / SR, "raw", len(y) / SR)
