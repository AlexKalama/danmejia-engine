"""usage: python tools/glitch_scan.py edits/great-wall-N ...   finds 1-3 frame 'wrong picture' glitches in cut_wide.mkv: a jump in, a jump out, and the frames either side resemble each other."""
import cv2, numpy as np, sys
for d in sys.argv[1:]:
    cap = cv2.VideoCapture(f"{d}/cut_wide.mkv"); G = []
    while True:
        ok, f = cap.read()
        if not ok: break
        G.append(cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (192, 108)).astype(np.float32))
    D = [0] + [float(np.abs(G[i] - G[i - 1]).mean()) for i in range(1, len(G))]; hits = []
    for k in range(2, len(G) - 5):
        if D[k] > 18:
            for m in range(1, 4):
                if D[k + m] > 18:
                    bridge = float(np.abs(G[k - 1] - G[k + m]).mean())
                    if bridge < 0.6 * min(D[k], D[k + m]): hits.append((k, k + m - 1, round(k / 30, 2), round(bridge, 1), round(D[k], 1), round(D[k + m], 1)))
                    break
    print(d, "glitch runs (out frames first-last, time, bridge diff, jump in, jump out):", hits)
