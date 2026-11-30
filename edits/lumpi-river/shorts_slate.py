"""Six vertical Shorts cut from the approved Luang Pi River long-form. Windows are in body time of cut2.json / subs2.ass."""
import json, wave
import numpy as np
FPS = 30; SR = 48000
CUT = json.load(open("cut2.json")); SPANS = CUT["spans"]; PHR = json.load(open("shorts/phrases.json")); W_ = sorted(CUT["words"], key=lambda w: w["start"])
CTA = (13 * 60 + 58.77, 14 * 60 + 5.45)
m = lambda a, b=0: a * 60 + b
SLATE = {
 "s1": dict(name="WHY YOU ONLY SEE CHAOS", win=[(m(2, 54.30), m(3, 55.42)), CTA]),
 "s2": dict(name="THE STACK OF PAPERS", win=[(m(1, 55.74), m(2, 54.20)), CTA]),
 "s3": dict(name="THE 3 LEVELS", win=[(m(6, 35.39), m(6, 56.10)), (m(7, 21.37), m(8, 1.11)), CTA]),
 "s4": dict(name="NOTHING COMPARES", win=[(m(9, 3.59), m(10, 19.03)), CTA]),
 "s5": dict(name="I AM NOT MY THOUGHTS", win=[(m(10, 40.15), m(11, 8.71)), (m(13, 22.71), m(14, 5.45))]),
 "s6": dict(name="A TASTE OF MEDITATION", win=[(m(11, 20.03), m(12, 15.30)), (m(12, 52.28), m(13, 6.15)), CTA]),
}
GAP = 8            # silent frames between joined windows
_w = wave.open("voice2_cut.wav"); VOICE = np.frombuffer(_w.readframes(_w.getnframes()), dtype=np.int16).astype(np.float32) / 32768; _w.close()
_H = int(.005 * SR); _E = np.sqrt(np.convolve(VOICE ** 2, np.ones(_H) / _H, mode="same"))[::_H]
def quiet(t, back=.14, fwd=.14):
    a, b = int(max(t - back, 0) * 200), int((t + fwd) * 200) + 1; return (a + int(np.argmin(_E[a:b]))) / 200
def plan(sid):
    """segments: short frame, body frame range; chunks: continuous raw reads. Boundaries sit on the quietest point near each window edge, on whole frames."""
    segs = []; f = 0
    for k, (a, b) in enumerate(SLATE[sid]["win"]):
        fa = round(quiet(a) * FPS); fb = round(quiet(b) * FPS); segs.append(dict(f0=f, n=fb - fa, ba=fa, bb=fb)); f += fb - fa + GAP
    return segs, f - GAP
def chunks(segs):
    """[(short frame, n, proxy frame, raw seconds)] for every continuous source run; the GAP frames hold the last source frame"""
    out = []
    for s in segs:
        for sp in SPANS:
            lo = max(s["ba"], sp["f0"]); hi = min(s["bb"], sp["f1"])
            if hi > lo: pf = sp["af"] + (lo - sp["f0"]); out.append((s["f0"] + lo - s["ba"], hi - lo, pf, pf / FPS + (1036 if pf / FPS >= 40.5 else 0)))
    return out
def to_short(segs, body_t):
    """body seconds -> short seconds, None if outside every window"""
    for s in segs:
        if s["ba"] / FPS - .001 <= body_t <= s["bb"] / FPS + .001: return s["f0"] / FPS + body_t - s["ba"] / FPS
    return None
def phrases(sid):
    segs, n = plan(sid); out = []
    P = [dict(p) for p in PHR]
    for p in P:                                     # the long-form phrase that straddles the turn at 2:54 becomes two captions
        if p["plain"].startswith("Samadhi a lot of people"):
            cut_ = next(w["start"] for w in W_ if abs(w["start"] - 174.3) < .4 and w["text"].lower().strip(".,") == "a"); rest = p["plain"].split("Samadhi ", 1)[1]; q = dict(p, a=cut_, t=rest, plain=rest); p.update(b=cut_ - .03, t="Samadhi", plain="Samadhi"); P.append(q)
    P.sort(key=lambda x: x["a"])
    for p in P:
        for s in segs:
            ba, bb = s["ba"] / FPS, s["bb"] / FPS; c = (p["a"] + p["b"]) / 2
            if ba <= c <= bb:
                a = s["f0"] / FPS + max(p["a"], ba) - ba; b = s["f0"] / FPS + min(p["b"], bb) - ba; out.append(dict(a=round(a, 3), b=round(b, 3), t=p["t"], plain=p["plain"], body=p["a"]))
    return out
def voice(sid):
    segs, n = plan(sid); y = np.zeros(int(n / FPS * SR) + SR, np.float32); fade = int(.025 * SR)
    for s in segs:
        a = int(s["ba"] / FPS * SR); b = int(s["bb"] / FPS * SR); x = VOICE[a:b].copy(); x[:fade] *= np.linspace(0, 1, fade); x[-fade:] *= np.linspace(1, 0, fade); i = int(s["f0"] / FPS * SR); y[i:i + len(x)] = x
    return y[:int(n / FPS * SR)]
if __name__ == "__main__":
    for k in SLATE:
        s, n = plan(k); ph = phrases(k); print(k, SLATE[k]["name"], "body", round(n / FPS, 1), "s, total with outro", round(n / FPS + 3.73, 1), "chunks", len(chunks(s)), "phrases", len(ph), "first:", ph[0]["plain"], "| last:", ph[-1]["plain"])
