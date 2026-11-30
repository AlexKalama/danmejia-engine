"""Waveform word edges v2 (Dan, 2026-11-15: no clipped endings, no leaked words).
Whisper word times are only a hint (ends are often 0.3-0.8 s early). A boundary must sit in real quiet:
energy below floor + 7 dB for at least 80 ms. Returns (edge, neighbouring speech, clean?)."""
import numpy as np, vad
cache = {}
def env(c):
    if c not in cache:
        x = vad.load(c); d = vad.db10(x); cache[c] = (d, float(np.percentile(d, 10)) + 7)
    return cache[c]
Q = 8   # frames of 10 ms that make a real gap
def quiet(d, thr, i): return i >= 0 and i + Q <= len(d) and (d[i:i + Q] < thr).all()
def onset(c, t):
    d, thr = env(c); i = int(round((t + .05) * 100))
    if d[i] < thr:                                  # Whisper start early: walk forward to the first speech frame
        j = i
        while j < int((t + .35) * 100) and d[j] < thr: j += 1
        if d[j] >= thr and quiet(d, thr, j - Q):
            k = j - 1
            while k > 0 and d[k] < thr: k -= 1
            return j / 100, (k + 1) / 100, True
    j = i                                            # inside the word: walk back to a real gap
    while j > int((t - .6) * 100):
        if quiet(d, thr, j - Q) and d[j] >= thr:
            k = j - Q
            while k > 0 and d[k] < thr: k -= 1
            return j / 100, (k + 1) / 100, True
        j -= 1
    lo, hi = max(int((t - .2) * 100), 0), max(int((t + .05) * 100), 2); k = lo + int(np.argmin(d[lo:hi])); return k / 100, k / 100, False
def offset(c, t):
    d, thr = env(c); i = int(round((t - .05) * 100))
    if quiet(d, thr, i):                             # Whisper end late: walk back to the last speech frame
        j = i
        while j > int((t - .4) * 100) and d[j] < thr: j -= 1
        k = j + 1
        while k < len(d) and d[k] < thr: k += 1
        return (j + 1) / 100, k / 100, True
    j = i                                            # walk forward until a real gap starts
    while j < int((t + 1.0) * 100):
        if quiet(d, thr, j) and d[j - 1] >= thr:
            k = j
            while k < len(d) and d[k] < thr: k += 1
            return j / 100, k / 100, True
        j += 1
    lo, hi = int((t - .05) * 100), int((t + .3) * 100); k = lo + int(np.argmin(d[lo:hi])); return k / 100, k / 100, False
