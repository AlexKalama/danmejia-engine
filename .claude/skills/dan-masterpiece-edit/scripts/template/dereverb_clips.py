"""Dereverb every cleaned clip (Lebart late-reverb suppression, from the approved Luang Pi River voice chain), with some dry
signal blended back so it never sounds processed. Echoey places (escalator, tunnel, vehicle) get a longer RT60.
clean/NN.wav (analysis copy, unchanged) -> clean2/NN.wav (what the edit uses)."""
import sys, os, subprocess, wave, numpy as np, vad
SR = 48000; GMIN = 10 ** (-14 / 20); TD = 0.05
# PROJECT: per-clip reverb: RT = RT60 seconds for echoey places (default .5), DRY = dry blend (default .26), BETA_ = suppression strength (default 1.0)
RT = {"09": .85, "10": .8, "11": .6, "12": .6}      # v2d: tunnel/vehicle much lighter (Dan: "the voice seems eaten up")          # tunnel entrance, ticket hall, underwater tunnel, the vehicle
DRY = {"12": .5, "11": .45, "09": .2, "10": .2}
BETA_ = {"09": 1.3, "10": 1.3, "11": 0.9, "12": 0.9}
os.makedirs("clean2", exist_ok=True)
def dereverb(y, RT60, BETA=1.0):
    N, H = 1536, 384; win = np.sqrt(np.hanning(N + 1)[:-1]); out = np.zeros(len(y) + N, dtype=np.float32); norm = np.zeros(len(y) + N, dtype=np.float32)
    nd = int(round(TD * SR / H)); decay = np.exp(-2 * (3 * np.log(10) / RT60) * TD)
    B = 2000; hist = []; Gp = None; pos = 0
    while pos + N <= len(y):
        idx = np.arange(pos, min(pos + B * H, len(y) - N + 1), H)
        fr = np.stack([y[i:i + N] * win for i in idx]); X = np.fft.rfft(fr, axis=1).astype(np.complex64); P = np.abs(X) ** 2
        G = np.zeros_like(P)
        for n in range(len(idx)):
            hist.append(P[n])
            if len(hist) > nd:
                late = decay * hist[-nd - 1]
                # short-time smoothed estimate so single bins don't drive the gain
                g2 = 1 - BETA * late / (P[n] + 1e-10)
                g = np.sqrt(np.clip(g2, GMIN ** 2, 1.0))
                g = np.convolve(g, np.ones(5) / 5, mode="same")
                Gp = g if Gp is None else np.maximum(g, 0.45 * Gp + 0.55 * g)      # fast recovery, slower suppression: fewer artefacts
                G[n] = Gp
            else: G[n] = 1.0
            if len(hist) > nd + 2: hist.pop(0)
        Z = np.fft.irfft(X * G, n=N, axis=1).astype(np.float32) * win
        for j, i in enumerate(idx): out[i:i + N] += Z[j]; norm[i:i + N] += win ** 2
        pos = int(idx[-1]) + H
    return out[:len(y)] / np.maximum(norm[:len(y)], 1e-4)

for c in sys.argv[1:]:
    y = vad.load(c)
    rt = RT.get(c, .5); dry = DRY.get(c, .26)
    z = (1 - dry) * dereverb(y, rt, BETA_.get(c, 1.0)) + dry * y
    q = (np.clip(z, -1, 1 - 1 / 8388608) * 8388608).astype(np.int32); b = np.stack([q & 255, (q >> 8) & 255, (q >> 16) & 255], 1).astype(np.uint8).tobytes()
    w = wave.open(f"clean2/{c}.wav", "wb"); w.setnchannels(1); w.setsampwidth(3); w.setframerate(SR); w.writeframes(b); w.close(); print("dereverb", c, rt, flush=True)
