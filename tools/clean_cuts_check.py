"""usage: ~/.ai-video-editor/venv/bin/python tools/clean_cuts_check.py edits/great-wall-N [card windows come from reframe.py WIN]
Checks base_b.mp4 (picture without text): (1) crop 'sliding' after speech cuts (face x must not drift >0.04 over the first 14 frames),
(2) 1-frame blips (frame differs from both neighbours while the neighbours match), (3) stretches >=0.4 s with no face outside B-roll cards."""
import cv2, json, re, sys, numpy as np
d = sys.argv[1]; FPS = 30
net = cv2.FaceDetectorYN.create('/Users/aktorking/.ai-video-editor/models/yunet.onnx', '', (1080, 1920), 0.6)
def fx(f):
    _, fa = net.detect(f); return None if fa is None else float((fa[0][0] + fa[0][2] / 2) / 1080)
src = open(f'{d}/reframe.py').read(); wm = re.search(r"^WIN = (\[.*?\n)(?=WINF)", src, re.S | re.M)
try: WIN = eval(wm.group(1).replace('CARD', 'tuple').replace('#', '#'), {'tuple': lambda x: x})
except Exception: WIN = []
wins = [(a, b) for a, b, *_ in WIN]
inw = lambda t: any(a - 0.05 <= t <= b + 0.05 for a, b in wins)
cut = json.load(open(f'{d}/cut.json')); cap = cv2.VideoCapture(f'{d}/base_b.mp4'); n = int(cap.get(7))
slide = []
for s in cut['spans'][1:]:
    f0 = int(round(s['t0'] * FPS))
    if inw(s['t0']) or inw(s['t0'] + .45): continue
    xs = []
    for k in (0, 2, 5, 9, 14):
        cap.set(1, f0 + k); ok, fr = cap.read(); xs.append(fx(fr) if ok else None)
    v = [x for x in xs if x is not None]
    if len(v) >= 3 and max(abs(v[0] - x) for x in v) > 0.04: slide.append((round(s['t0'], 2), [None if x is None else round(x, 2) for x in xs]))
print('sliding after cuts:', slide)
cap.set(1, 0); G = []
while True:
    ok, f = cap.read()
    if not ok: break
    G.append(cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (108, 192)).astype(float))
D = [np.abs(G[i] - G[i + 1]).mean() for i in range(len(G) - 1)]
blips = [round((i + 1) / FPS, 2) for i in range(1, len(G) - 2) if D[i - 1] > 8 and D[i] > 8 and np.abs(G[i - 1] - G[i + 1]).mean() < 0.5 * min(D[i - 1], D[i])]
print('1-frame blips:', blips)
miss = []; run = None
for i in range(0, n, 3):
    t = i / FPS
    if inw(t): run = None; continue
    cap.set(1, i); ok, fr = cap.read()
    if not ok: break
    x = fx(fr)
    if x is None or not (0.3 < x < 0.7):
        run = run or t
        if t - run >= 0.4 and (not miss or miss[-1][0] != round(run, 1)): miss.append((round(run, 1), round(t, 1)))
    else: run = None
print('no face / off-centre stretches (>=0.4 s) outside cards:', miss)
