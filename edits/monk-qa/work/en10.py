import sys, subprocess, numpy as np
sys.path.insert(0, "."); import mq
for A, B in zip(sys.argv[1::2], sys.argv[2::2]):
    A, B = float(A), float(B)
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{A}", "-t", f"{B-A}", "-i", mq.CLV, "-map", "0:a:0", "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True).stdout
    x = np.frombuffer(r, np.float32); k = 480; en = 20*np.log10(np.sqrt((x[:len(x)//k*k].reshape(-1,k)**2).mean(1))+1e-9)
    print(f"--- {A}-{B}"); print(" ".join(f"{A+i*.01:.2f}:{e:.0f}" for i, e in enumerate(en) if i % 2 == 0))
