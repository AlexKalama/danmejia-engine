"""Temple: split faces_all.json (every face per 4 fps sample) into the two people and write tracks in the
track_all.json format [t, yaw, pitch, face_w, score] for reframe.py: track_dan.json, track_ash.json, track_pair.json
(pair = the midpoint of the two heads; its face_w is the mean head width). Solo clips: Dan = track_all.json.
Who is on the left (lower yaw) per clip comes from the contact sheets: Dan left in 05/06/07, Ash left in 08."""
import json, numpy as np
OFF = json.load(open("export_offsets.json")); F = json.load(open("faces_all.json")); TA = json.load(open("track_all.json"))
DAN_LEFT = {"05": True, "06": True, "07": True, "08": False}
def cd(a, b): return ((a - b + 180) % 360) - 180
def clip_of(t):
    for c, o in OFF.items():
        if o["start"] <= t < o["start"] + o["dur"]: return c
dan, ash, pair = [], [], []
st = {}
for (t, fl), ta in zip(F, TA):
    c = clip_of(t)
    if c not in DAN_LEFT:
        dan.append(ta); ash.append([t, None, None, None, 0]); pair.append(ta); continue
    s = st.setdefault(c, {"d": None, "a": None})
    # the two people = the two biggest faces near the stick (strangers are smaller / further)
    ded = []                                             # the wrap padding finds a face near the seam twice
    for f in sorted(fl, key=lambda f: -f[3]):
        if all(abs(cd(f[0], g[0])) > 3.0 or abs(f[1] - g[1]) > 3.0 for g in ded): ded.append(f)
    big = max([f[2] for f in ded], default=0)
    fl = sorted([f for f in ded if f[2] > max(6.0, .45 * big) and -30 < f[1] < 28], key=lambda f: -f[2])[:3]   # near the stick, not a carving above
    if s["d"] is not None:                              # drop a third face far from both people
        fl = [f for f in fl if min(abs(cd(f[0], s["d"])), abs(cd(f[0], s["a"]))) < 35] or fl
    fl = fl[:2]
    D = A = None
    if len(fl) == 2:
        l, r = sorted(fl, key=lambda f: f[0] if s["d"] is None else cd(f[0], s["d"]))   # left/right relative to Dan's last place
        if s["d"] is None: D, A = (l, r) if DAN_LEFT[c] else (r, l)
        else:
            # keep identities by continuity (they can swap sides while walking)
            k1 = abs(cd(fl[0][0], s["d"])) + abs(cd(fl[1][0], s["a"])); k2 = abs(cd(fl[1][0], s["d"])) + abs(cd(fl[0][0], s["a"]))
            D, A = (fl[0], fl[1]) if k1 <= k2 else (fl[1], fl[0])
    elif len(fl) == 1 and s["d"] is not None:
        f = fl[0]
        if abs(cd(f[0], s["d"])) <= abs(cd(f[0], s["a"])): D = f
        else: A = f
    if D: s["d"] = D[0]
    if A: s["a"] = A[0]
    dan.append([t, D[0], D[1], D[2], D[3]] if D else [t, None, None, None, 0])
    ash.append([t, A[0], A[1], A[2], A[3]] if A else [t, None, None, None, 0])
    if D and A:
        m = (D[0] + cd(A[0], D[0]) / 2 + 180) % 360 - 180
        pair.append([t, round(m, 2), round((D[1] + A[1]) / 2, 2), round((D[2] + A[2]) / 2, 2), min(D[3], A[3]), round(abs(cd(A[0], D[0])), 2)])
    else: pair.append([t, None, None, None, 0])
for n, L in (("dan", dan), ("ash", ash), ("pair", pair)):
    json.dump(L, open(f"track_{n}.json", "w"))
    for c in DAN_LEFT:
        o = OFF[c]; R = [r for r in L if o["start"] <= r[0] < o["start"] + o["dur"]]
        hit = sum(1 for r in R if r[1] is not None)
        sep = [r[5] for r in R if len(r) > 5 and r[1] is not None]
        print(n, c, f"{100 * hit / max(len(R), 1):.0f}% found", f"gap median {np.median(sep):.1f} deg" if sep else "")
