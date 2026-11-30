"""spk.py : speaker turns for IMG_4949 from the lav level (Dan wears the lav, Luang Pi Peem is ~11 dB quieter).
Each large-v3 word gets its 85th-percentile 10 ms level; words are labelled dan/lp by a threshold, then smoothed into turns
(a turn changes only after 2+ consecutive words of the other speaker). -> spk.json [[t0, t1, who], ...] in source time"""
import json, subprocess, numpy as np
y = np.frombuffer(subprocess.run(["/Users/aktorking/.local/bin/ffmpeg", "-v", "error", "-i", "raw48.wav", "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
k = 480; en = 20 * np.log10(np.sqrt((y[:len(y) // k * k].reshape(-1, k) ** 2).mean(1)) + 1e-9)
W = [w for s in json.load(open("tx_raw.json")) for w in s["w"]]
lv = []
for w in W:
    a, b = int(w[0] * 100), max(int(w[1] * 100), int(w[0] * 100) + 3); lv.append(float(np.percentile(en[a:b], 85)))
lv = np.array(lv); thr = float(np.median(lv)) if False else -30.5
lab = ["dan" if v > thr else "lp" for v in lv]
# smooth: single-word flips follow their neighbours
for i in range(1, len(lab) - 1):
    if lab[i - 1] == lab[i + 1] != lab[i]: lab[i] = lab[i - 1]
turns = []
for w, l in zip(W, lab):
    if turns and turns[-1][2] == l: turns[-1][1] = w[1]
    else: turns.append([w[0], w[1], l])
json.dump(turns, open("spk.json", "w"))
print("level hist", np.histogram(lv, bins=[-70, -45, -40, -36, -33, -30, -27, -24, -20, 0])[0].tolist())
for t in turns:
    txt = " ".join(w[2] for w in W if t[0] <= w[0] < t[1] + .01)
    print(f"{t[0]:7.2f}-{t[1]:7.2f} {t[2]:3s} {txt[:110]}")
