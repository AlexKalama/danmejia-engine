"""Hook montage: three lines (pieces cut in measured silences), Dan shots with a slow push, a size change on every cut.
Word times come from local large-v3 alignment checked against the waveform. -> full/hook.json, full/hook_words.json"""
import json, hashlib
FPS = 30.0
# (clip, a, b, size0, size1)  - a/b sit in measured silences
PIECES = [("01", 26.15, 27.42, "CLOSE", "CLOSE+"), ("01", 28.40, 30.00, "MEDIUM", "MEDIUM+"),     # v2b: picture holds 0.8 s on FUTURE, voice ends after "future"
          ("07", 152.21, 157.215, "MEDIUM", "CLOSE+"),
          ("05", 20.40, 25.1714, "CLOSE+", "CLOSE")]
LINE_OF = [0, 0, 1, 2]                  # which hook line each piece belongs to (flash only between lines)
WORDS = [  # (piece, raw start, word, emphasis); phrases split with "/"
    [(0, 26.28, "Because"), (0, 26.56, "these"), (0, 26.76, "people,"), "/", (1, 28.52, "they're"), (1, 28.64, "living"), (1, 28.82, "in"), (1, 28.98, "the"), (1, 29.15, "future.", 1)],
    [(2, 152.34, "That"), (2, 152.52, "in"), (2, 152.62, "12"), (2, 152.76, "hours"), (2, 153.04, "you're"), (2, 153.42, "going"), (2, 153.46, "to"), (2, 153.54, "be"), "/",
     (2, 153.58, "on"), (2, 153.70, "the"), (2, 153.74, "other"), (2, 153.88, "side"), (2, 154.04, "of"), (2, 154.16, "the"), (2, 154.18, "planet."), "/",
     (2, 154.62, "They"), (2, 154.90, "will"), (2, 155.04, "say,"), (2, 155.38, "oh,"), (2, 155.92, "this"), (2, 156.18, "is"), (2, 156.32, "witchcraft.", 1)],
    [(3, 20.54, "One"), (3, 20.70, "of"), (3, 20.78, "the"), (3, 20.82, "things"), (3, 21.04, "that"), (3, 21.20, "I"), (3, 21.32, "realized"), "/",
     (3, 21.70, "through"), (3, 22.02, "traveling"), (3, 22.50, "is"), (3, 22.78, "that"), "/", (3, 23.00, "everything"), (3, 23.66, "has"), (3, 23.98, "a"), (3, 24.12, "checkout", 1), (3, 24.40, "date.", 1)],
]
FOV = {"WIDE": 112, "MEDIUM": 98, "MEDIUM+": 93, "CLOSE+": 91, "CLOSE": 86}
def head(f): return round(.36 + (112 - f) / (112 - 86) * .03, 4)
segs = []; shots = []; T = 0.0
for k, (c, a, b, z0, z1) in enumerate(PIECES):
    n = int(round((b - a) * FPS))
    segs.append(dict(clip=c, a=a, b=round(a + n / FPS, 4), n=n, t0=round(T, 4), line=LINE_OF[k]))
    if k == 1: segs[-1]["vend"] = 29.525         # v2d: "future" ends 29.52 (waveform), then "like" - was cut mid-word at 29.39 (he goes on "like, everything is so clean")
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
json.dump(phr, open("full/hook_words.json", "w"), indent=1)
print("hook", round(T, 2), "s", len(phr), "phrases")
