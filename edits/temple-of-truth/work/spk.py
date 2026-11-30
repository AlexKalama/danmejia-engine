"""Temple: who speaks each word, from the two Insta360 mic channels (Dan stands on the left mic, Ash on the right:
per-sentence L-R is -5..-18 dB for Dan, +6..+21 dB for Ash). Out: spk/NN.json = ["dan"|"ash", ...] one per tx2 word.
Solo clips (01-04, 08) are all Dan."""
import json, os, sys, wave, numpy as np
os.makedirs("spk", exist_ok=True)
SOLO = {"01", "02", "03", "04", "08"}
def rd(p):
    w = wave.open(p); b = w.readframes(w.getnframes()); a = np.frombuffer(b, np.uint8).reshape(-1, 3)
    x = (a[:, 0].astype(np.int32) | (a[:, 1].astype(np.int32) << 8) | (a[:, 2].astype(np.int32) << 16)); x = np.where(x >= 1 << 23, x - (1 << 24), x) / float(1 << 23)
    return x.reshape(-1, w.getnchannels()).T, w.getframerate()
for c in sys.argv[1:] or ["01", "02", "03", "04", "05", "06", "07", "08"]:
    W = [w for sg in json.load(open(f"tx2/{c}.json")) for w in sg["w"]]
    if c in SOLO: json.dump(["dan"] * len(W), open(f"spk/{c}.json", "w")); print(c, "solo"); continue
    X, sr = rd(f"audio48/{c}.wav")
    d = []
    for w in W:
        a, b = int(max(w[0] - .05, 0) * sr), int((w[1] + .05) * sr)
        if b - a < 400: d.append(0.0); continue
        L = 10 * np.log10(np.mean(X[0, a:b] ** 2) + 1e-12); R = 10 * np.log10(np.mean(X[1, a:b] ** 2) + 1e-12); d.append(L - R)
    d = np.array(d)
    # smooth over neighbouring words (a speaker turn is several words long); a short reply ("100%", "many times") still flips it
    sm = np.array([np.median(d[max(0, i - 2):i + 3]) for i in range(len(d))])
    lab = ["dan" if v < 0 else "ash" for v in sm]
    json.dump(lab, open(f"spk/{c}.json", "w"))
    turns = sum(1 for i in range(1, len(lab)) if lab[i] != lab[i - 1])
    print(c, len(lab), "words,", round(100 * lab.count("ash") / len(lab)), "% Ash,", turns, "turns")
