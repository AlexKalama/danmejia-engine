"""Hook montage: three lines (pieces cut in measured silences), Dan shots with a slow push, a size change on every cut.
Word times come from local large-v3 alignment checked against the waveform. -> full/hook.json, full/hook_words.json"""
import json, hashlib
FPS = 30.0
# PROJECT: the hook montage. PIECES = (clip, a, b, size0, size1) cut in measured silences (probe.py); LINE_OF = hook line per piece;
# WORDS = every spoken word (piece, raw start, word[, 1 = emphasis]) with "/" between caption phrases; vend below = where the voice stops
# (clip, a, b, size0, size1)  - a/b sit in measured silences
PIECES = [("06", 1.07, 5.06, "WIDE", "WIDE"),        # r7 (Dan 2026-11-26: Ash looked away from the lens on the old line 1): Dan "I'm having a panic attack. I'm having so much anxiety." - energy dip 1.07 (a soft 60 ms breath at 0.98-1.04 left out), voice ends 4.95       # was ("05", 410.995, 414.80) Ash punish line
          #     # r3: waveform - "themselves" ends 414.55 (was cut at 414.50), "get." of the line before ends 410.99       # Ash: "The only reason it gets worse is because people punish themselves."
          ("05", 371.58, 374.44, "WIDE", "WIDE"),       # r3: "pass" ends 374.40 (its "ss" was cut at 374.06), "you" starts 374.47       # Dan: "Anxiety is arising, and this will pass."
          ("06", 99.86, 101.34, "WIDE", "WIDE"),        # Ash: "You have to stop, and you have to get wet."  (picture: the storm graphic)
          ("07", 359.70, 362.04, "WIDE", "WIDE")]       # r3: "key" ends 361.94       # Ash: "The breath is the key."
LINE_OF = [0, 1, 2, 3]
WORDS = [
    [(0, 1.10, "I'm"), (0, 1.66, "having"), (0, 1.90, "a"), (0, 2.02, "panic", 1), (0, 2.30, "attack.", 1), "/",
     (0, 2.80, "I'm"), (0, 3.22, "having"), (0, 3.50, "so"), (0, 3.80, "much"), (0, 4.12, "anxiety.")],
    [(1, 371.64, "Anxiety"), (1, 372.42, "is"), (1, 372.60, "arising,"), "/", (1, 372.88, "and"), (1, 373.48, "this", 1), (1, 373.58, "will", 1), (1, 373.72, "pass.", 1)],
    [(2, 99.88, "You"), (2, 99.92, "have"), (2, 100.04, "to"), (2, 100.10, "stop,"), "/", (2, 100.40, "and"), (2, 100.54, "you"), (2, 100.56, "have"), (2, 100.68, "to"), (2, 100.80, "get", 1), (2, 100.92, "wet.", 1)],
    [(3, 359.76, "The"), (3, 359.86, "breath"), (3, 360.06, "is"), (3, 360.44, "the", 1), (3, 361.28, "key.", 1)],
]
FOV = {"WIDE": 112, "MEDIUM": 98, "MEDIUM+": 93, "CLOSE+": 91, "CLOSE": 86}
def head(f): return round(.36 + (112 - f) / (112 - 86) * .03, 4)
segs = []; shots = []; T = 0.0
for k, (c, a, b, z0, z1) in enumerate(PIECES):
    n = int(round((b - a) * FPS))
    segs.append(dict(clip=c, a=a, b=round(a + n / FPS, 4), n=n, t0=round(T, 4), line=LINE_OF[k]))
    VEND = {0: 4.95, 1: 374.41, 3: 361.96}          # r3 (Dan: "clean up the audio bleeding into the next clips"): every line stops on its last word
    if k in VEND: segs[-1]["vend"] = VEND[k]         # PROJECT: per-piece voice end (raw s) where the picture holds after the line         # v2d: "future" ends 29.52 (waveform), then "like" - was cut mid-word at 29.39 (he goes on "like, everything is so clean")
    sh = dict(mode="dan", clip=c, a=a, n=n, fov0=FOV[z0], fov1=FOV[z1], head0=head(FOV[z0]), head1=head(FOV[z1]), ease=(0, 1))
    sh["file_out"] = "full/shots/h_" + hashlib.md5(json.dumps(sh, sort_keys=True).encode()).hexdigest()[:12] + ".mp4"; sh["t0"] = round(T, 4)
    shots.append(sh); T += n / FPS
phr = []
for line in WORDS:
    cur = []
    for w in line + ["/"]:
        if w == "/":
            if cur: phr.append(dict(words=cur)); cur = []
            continue
        p = segs[w[0]]; cur.append(dict(w=w[2], s=round(p["t0"] + w[1] - p["a"], 3), emph=len(w) > 3))
for k, p in enumerate(phr):       # a phrase holds until the next one starts (or its piece ends)
    p["e"] = phr[k + 1]["words"][0]["s"] - .05 if k + 1 < len(phr) else T - .05
json.dump(dict(segs=segs, shots=shots, dur=T, flashes=[s["t0"] for k, s in enumerate(segs) if k and s["line"] != segs[k - 1]["line"]]), open("full/hook.json", "w"), indent=1)
_l2 = (segs[2]["t0"], segs[2]["t0"] + segs[2]["n"] / FPS)          # Temple: line 2 is spelled out by the storm graphic itself (no duplicate words)
phr = [p for p in phr if not (_l2[0] <= p["words"][0]["s"] < _l2[1])]
json.dump(phr, open("full/hook_words.json", "w"), indent=1)
print("hook", round(T, 2), "s", len(phr), "phrases")
