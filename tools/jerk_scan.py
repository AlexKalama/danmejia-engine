"""usage: python tools/jerk_scan.py edits/great-wall-N [base.mp4]
Finds frames where HIS face position jumps/jerks inside a shot (the 'pushed right then out then back' glitch): follows the face nearest the previous
one, reports |dx|>0.035 per frame (not at hard cuts/card edges) and x outside 0.38-0.62, plus single-frame duplicates inside motion."""
import cv2, json, re, sys, numpy as np
d = sys.argv[1]; base = sys.argv[2] if len(sys.argv) > 2 else f'{d}/base_b.mp4'; FPS = 30
net = cv2.FaceDetectorYN.create('/Users/aktorking/.ai-video-editor/models/yunet.onnx', '', (1080, 1920), 0.5)
src = open(f'{d}/reframe.py').read(); wm = re.search(r"^WIN = (\[.*?\n)(?=WINF)", src, re.S | re.M)
try: WIN = eval(wm.group(1), {'CARD': lambda r: ('card', r)})
except Exception: WIN = []
edges = {int(round(t * FPS)) for a, b, *_ in WIN for t in (a, b)} | {int(round(s['t0'] * FPS)) for s in json.load(open(f'{d}/cut.json'))['spans']}
inw = lambda i: any(int(round(a * FPS)) <= i < int(round(b * FPS)) for a, b, *_ in WIN)
cap = cv2.VideoCapture(base); X = []; prev = 0.5; G = []; i = 0
while True:
    ok, f = cap.read()
    if not ok: break
    G.append(cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (108, 192)).astype(np.float32))
    x = None
    if not inw(i):
        _, fa = net.detect(f)
        if fa is not None and len(fa):
            c = sorted(((r[0] + r[2] / 2) / 1080, r[2]) for r in fa if r[2] > 60)
            if c:
                best = min(c, key=lambda t: abs(t[0] - prev)); x = float(best[0]); prev = x if i in edges or abs(x - prev) < 0.12 else prev
    X.append(x); i += 1
jerk = []
for k in range(1, len(X)):
    if X[k] is None or X[k - 1] is None or k in edges or inw(k): continue
    dx = X[k] - X[k - 1]
    if abs(dx) > 0.035: jerk.append((round(k / FPS, 2), round(dx, 3)))
off = []; run = None
for k, x in enumerate(X):
    bad = (not inw(k)) and (x is None or not 0.36 < x < 0.64)
    if bad and run is None: run = k
    if not bad and run is not None:
        if k - run >= 2: off.append((round(run / FPS, 2), round(k / FPS, 2)))
        run = None
D = [float(np.abs(G[k] - G[k + 1]).mean()) for k in range(len(G) - 1)]
dup = [round((k + 1) / FPS, 2) for k in range(1, len(D) - 1) if D[k] < 0.6 and D[k - 1] > 3 and D[k + 1] > 3 and not inw(k)]
print(d, 'JERKS (|dx|>0.035/frame):', jerk); print('  off-centre/no-face runs >=2 frames:', off); print('  duplicate frames inside motion:', dup)
