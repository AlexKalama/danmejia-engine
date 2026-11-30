"""enc.py t0 t1 [t0 t1 ...] : compact 10 ms energy strip of the CLV voice, 1 char = 10 ms (' '<-45 '.'<-35 ':'<-25 '|'<-15 '#'), 50 per line"""
import sys, subprocess, numpy as np
sys.path.insert(0, "."); import mq
a_ = sys.argv[1:]
for a, b in zip(map(float, a_[::2]), map(float, a_[1::2])):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", mq.CLV, "-map", "0:a:0", "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True).stdout
    x = np.frombuffer(r, np.float32); k = 480; en = 20 * np.log10(np.sqrt((x[:len(x) // k * k].reshape(-1, k) ** 2).mean(1)) + 1e-9)
    ch = "".join(" " if e < -45 else "." if e < -35 else ":" if e < -25 else "|" if e < -15 else "#" for e in en)
    for i in range(0, len(ch), 50): print(f"{a + i / 100:8.2f} {ch[i:i + 50]}")
    print()
