"""autocut.py jobs.json : surgical stutter / filler removal. Each job {A, B, want, [lo, hi]} = a source window, the clean words it should read,
and optionally the range where the removed part lies. Candidate edges are the energy dips (10 ms) in the window; every pair (c0 < c1) is spliced
([A,c0] + [c1,B], 20 ms fades as in the build) and transcribed verbatim; the smallest removal that reads exactly `want` wins."""
import sys, json, re, subprocess, itertools, numpy as np
sys.path.insert(0, "."); import mq
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
P = "Umm, so, so I, I was, uh, like, the the, you know, I mean, ehh, hmm. Yeah, um, it's, it's like..."
n = lambda x: re.sub(r"[^a-z0-9 ]", "", x.lower().replace("-", " ")).split()
def heard(S):
    v = mq.voice(S); p = "/tmp/claude-501/ac.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "-", "-ar", "16000", p], input=v.astype(np.float32).tobytes())
    segs, _ = m.transcribe(p, language="en", vad_filter=False, initial_prompt=P, condition_on_previous_text=False, beam_size=5)
    return " ".join(s.text.strip() for s in segs)
jobs = json.load(open(sys.argv[1])); res = []
for J in jobs:
    A, B = J["A"], J["B"]; lo, hi = J.get("lo", A + .2), J.get("hi", B - .2); want = n(J["want"])
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{A:.3f}", "-t", f"{B - A:.3f}", "-i", mq.CLV, "-map", "0:a:0", "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True).stdout
    x = np.frombuffer(r, np.float32); k = 480; en = 20 * np.log10(np.sqrt((x[:len(x) // k * k].reshape(-1, k) ** 2).mean(1)) + 1e-9)
    dips = []
    for i in range(3, len(en) - 3):
        t = A + i / 100
        if not (lo - .05 <= t <= hi + .05): continue
        w = en[i - 2:i + 3]
        if en[i] == w.min() and (en[i] < np.median(en[max(0, i - 15):i + 16]) - J.get('depth', 3) or en[i] < -40): dips.append((t, en[i]))
    # every edge sits on a frame boundary (the build snaps spans to 1/30 s): move each dip to the quietest frame edge within 1 frame
    def fe(t):
        c = [f / 30 for f in range(int(t * 30) - 1, int(t * 30) + 3)]
        return min(c, key=lambda u: en[min(max(int(round((u - A) * 100)), 0), len(en) - 1)])
    dips = [(fe(t), e) for t, e in dips]
    # merge dips closer than 40 ms (keep the deeper)
    md = []
    for t, e in dips:
        if md and t - md[-1][0] < .04:
            if e < md[-1][1]: md[-1] = (t, e)
        else: md.append((t, e))
    e0, e1 = J.get("e0", lo), J.get("e1", hi)      # rough guess of the removed part: candidates nearest to it are tried first
    cands = sorted(((abs(c0 - e0) + abs(c1 - e1), c0, c1) for (c0, _), (c1, _) in itertools.combinations(md, 2) if .08 <= c1 - c0 <= J.get("maxcut", 2.5)))
    orig = heard([[A, B]])
    if J["want"] == "auto":          # the original minus fillers and stutters (a word or 2-3 word run said twice in a row)
        ww = [x for x in n(orig) if x not in ("uh", "um", "umm", "ah", "eh", "ehh", "hmm")]
        for L_ in (3, 2, 1):
            i = 0
            while i + 2 * L_ <= len(ww):
                if ww[i:i + L_] == ww[i + L_:i + 2 * L_]: del ww[i:i + L_]
                else: i += 1
        want = ww
    print(f"job {J['want']!r} -> {' '.join(want)!r}: {len(md)} dips, {len(cands)} pairs; original: {orig!r}", flush=True)
    best = None
    for d, c0, c1 in cands[:J.get("tries", 40)]:
        h = heard([[A, c0], [c1, B]])
        hw = n(h); import difflib
        clean = not re.search(r'\b(uh|um|umm|ah|eh|ehh|hmm)\b', h.lower()) and all(a != b for a, b in zip(hw, hw[1:])) and all(hw[i:i + 2] != hw[i + 2:i + 4] for i in range(len(hw) - 3))
        ok = hw == want or (J.get('loose') and clean and len(hw) == len(want) and difflib.SequenceMatcher(None, hw, want).ratio() >= .9)
        print(f"   cut {c0:.2f}-{c1:.2f} ({c1 - c0:.2f}s): {h!r}{'  <== OK' if ok else ''}", flush=True)
        if ok: best = (round(c0 * 30) / 30, round(c1 * 30) / 30); break
    res.append(dict(J, cut=best)); print("  BEST", best, flush=True)
json.dump(res, open(sys.argv[1].replace(".json", "_out.json"), "w"), indent=1)
