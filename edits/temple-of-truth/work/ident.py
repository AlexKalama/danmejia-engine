"""Temple: who is who, from idfeat.json (ident2.py: 2 fps faces with an appearance score). Ash has a beard (lower face darker
than his cheeks), Dan is clean-shaven: in every verified frame Ash's BEARD score is higher (05@380/520, 06@150/340, 07@300).
Per sample with both faces: the bearded face is Ash when the scores differ by > 0.10, else position continuity decides;
a label flip against continuity that lasts under 2 s is treated as noise. Writes track_dan / track_ash / track_pair.json
(track_all.json format [t, yaw, pitch, face_w, score], pair adds the head separation). Solo clips: Dan = track_all.json."""
import json, numpy as np
OFF = json.load(open("export_offsets.json")); F = json.load(open("idfeat.json")); TA = json.load(open("track_all.json"))
TALK = ("05", "06", "07", "08")
def cd(a, b): return ((a - b + 180) % 360) - 180
def clip_of(t):
    for c, o in OFF.items():
        if o["start"] <= t < o["start"] + o["dur"]: return c
def pick(fl):
    ded = []
    for f in sorted(fl, key=lambda f: -f[3]):
        if all(abs(cd(f[0], g[0])) > 3 or abs(f[1] - g[1]) > 3 for g in ded): ded.append(f)
    big = max([f[2] for f in ded], default=0)
    return sorted([f for f in ded if f[2] > max(6.0, .45 * big) and -30 < f[1] < 28], key=lambda f: -f[2])[:2]
rows = {}
for c in TALK:
    R = [(t, pick(fl)) for t, fl in F if clip_of(t) == c]
    # pass 1: appearance decision per two-face sample (+1 = first face is Dan)
    lab = []
    for t, fl in R:
        if len(fl) == 2 and abs(fl[0][4] - fl[1][4]) > .10: lab.append((t, fl[0] if fl[0][4] < fl[1][4] else fl[1], fl[1] if fl[0][4] < fl[1][4] else fl[0]))
        else: lab.append((t, None, None, fl))
    # pass 2: continuity fills the undecided samples; short contradictions (< 2 s) are smoothed out
    d_last = a_last = None; out = []
    for k, x in enumerate(lab):
        t = x[0]
        if x[1] is not None:
            D, A = x[1], x[2]
            if d_last is not None and abs(cd(D[0], a_last)) + abs(cd(A[0], d_last)) + 20 < abs(cd(D[0], d_last)) + abs(cd(A[0], a_last)):
                # appearance says they swapped places: believe it only if the next 4 decided samples agree
                nxt = [y for y in lab[k + 1:k + 9] if y[1] is not None][:4]
                agree = sum(1 for y in nxt if abs(cd(y[1][0], D[0])) < abs(cd(y[1][0], A[0])))
                if agree < 3: D, A = A, D
        else:
            fl = x[3]; D = A = None
            if d_last is not None:
                if len(fl) == 2:
                    k1 = abs(cd(fl[0][0], d_last)) + abs(cd(fl[1][0], a_last)); k2 = abs(cd(fl[1][0], d_last)) + abs(cd(fl[0][0], a_last))
                    D, A = (fl[0], fl[1]) if k1 <= k2 else (fl[1], fl[0])
                elif len(fl) == 1:
                    if abs(cd(fl[0][0], d_last)) <= abs(cd(fl[0][0], a_last)): D = fl[0]
                    else: A = fl[0]
        if D: d_last = D[0]
        if A: a_last = A[0]
        out.append((t, D, A))
    rows[c] = out
dan, ash, pair = [], [], []
for c in OFF:
    if c not in TALK:
        o = OFF[c]
        for r in TA:
            if o["start"] <= r[0] < o["start"] + o["dur"]: dan.append(r); pair.append(r); ash.append([r[0], None, None, None, 0])
        continue
    for t, D, A in rows[c]:
        dan.append([t, D[0], D[1], D[2], D[3]] if D else [t, None, None, None, 0])
        ash.append([t, A[0], A[1], A[2], A[3]] if A else [t, None, None, None, 0])
        if D and A:
            m = (D[0] + cd(A[0], D[0]) / 2 + 180) % 360 - 180
            pair.append([t, round(m, 2), round((D[1] + A[1]) / 2, 2), round((D[2] + A[2]) / 2, 2), min(D[3], A[3]), round(abs(cd(A[0], D[0])), 2)])
        else: pair.append([t, None, None, None, 0])
for n, L in (("dan", dan), ("ash", ash), ("pair", pair)):
    L.sort(key=lambda r: r[0]); json.dump(L, open(f"track_{n}.json", "w"))
for c in TALK:
    o = OFF[c]; P = [r for r in pair if o["start"] <= r[0] < o["start"] + o["dur"]]
    print(c, "dan", f"{100 * sum(1 for r in dan if o['start'] <= r[0] < o['start'] + o['dur'] and r[1] is not None) / max(len(P), 1):.0f}%",
          "ash", f"{100 * sum(1 for r in ash if o['start'] <= r[0] < o['start'] + o['dur'] and r[1] is not None) / max(len(P), 1):.0f}%",
          "pair gap median", round(float(np.median([r[5] for r in P if r[1] is not None])), 1))
