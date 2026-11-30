"""en.py nN t0 t1 : 10 ms energy (dB) of the clean CLV voice between t0 and t1, with the verbatim words, to place cuts by hand"""
import sys, json, subprocess, numpy as np
sys.path.insert(0, "."); import mq
N, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", mq.CLV, "-map", "0:a:0", "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True).stdout
x = np.frombuffer(r, np.float32); k = 480
en = 20 * np.log10(np.sqrt((x[:len(x) // k * k].reshape(-1, k) ** 2).mean(1)) + 1e-9)
W = json.load(open(f"{N}/words_verb.json"))
for i, e in enumerate(en):
    t = a + i / 100; ws = [w["w"] for w in W if abs(w["s"] - t) < .005]
    bar = "#" * max(0, int((e + 70) / 2))
    print(f"{t:8.2f} {e:6.1f} {bar:<35} {' '.join(ws)}")
