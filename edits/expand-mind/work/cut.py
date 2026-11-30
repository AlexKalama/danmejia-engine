"""cut.py: speech spans for a Short. Joins only in real quiet (10 ms RMS) and only to shorten pauses; nothing spoken is removed
unless listed in DROP (source-time ranges, each edge snapped into the quiet around it)."""
import numpy as np, json, subprocess, sys
FPS = 30
def energy(wav_path, t0):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", wav_path, "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True).stdout
    x = np.frombuffer(r, np.float32); k = 480
    en = 20 * np.log10(np.sqrt((x[:len(x) // k * k].reshape(-1, k) ** 2).mean(1)) + 1e-9)
    return en, t0
def plan(wav, t0, a, b, keep=0.38, longer=0.55, drop=(), exact=(), dropw=(), q=27):
    en, t0 = energy(wav, t0)
    sp = en[int((a - t0) * 100):int((b - t0) * 100)]
    thr = max(float(np.percentile(sp, 85)) - q, -60.0)        # expand-mind: the levelled lav voice has a -62 floor; -27 below speech still keeps soft endings (0.26 s tail kept)
    q = en < thr; T = lambda i: t0 + i / 100
    # quiet runs inside [a, b]
    runs = []; i = int((a - t0) * 100); e = int((b - t0) * 100)
    while i < e:
        if q[i]:
            j = i
            while j < e and q[j]: j += 1
            runs.append((T(i), T(j))); i = j
        else: i += 1
    cuts = []
    for r0, r1 in runs:
        if r1 - r0 > longer and r0 > a + .1 and r1 < b - .1:
            cuts.append((r0 + .26, r1 - .12))   # Dan 2026-11-23: never clip a word ending - 0.26 s of tail after the word, 0.12 s before the next
    for d0, d1 in drop:                     # snap a requested drop into the quiet runs around it
        L = max((r for r in runs if r[0] <= d0 + .05), key=lambda r: r[0]); R = min((r for r in runs if r[1] >= d1 - .05), key=lambda r: r[1])
        cuts.append(((L[0] + L[1]) / 2, (R[0] + R[1]) / 2))
    def dip_before(ws):           # the quietest 30 ms point just before a word's Whisper start (Whisper starts run ~0.1 s late)
        lo, hi = int((ws - .38 - t0) * 100), int((ws + .06 - t0) * 100)
        sm = np.convolve(en, np.ones(3) / 3, "same")
        return T(lo + int(np.argmin(sm[lo:hi])))
    for w0, w1 in dropw:                   # drop by words: from the first dropped word to the first kept word, each edge in its own dip
        cuts.append((dip_before(w0), dip_before(w1)))
    cuts += [tuple(c) for c in exact]            # surgical stutter/filler cuts found by autocut.py (already on frame edges, transcript-verified)
    cuts.sort(); spans = []; s = a
    for c0, c1 in cuts:
        if c0 > s: spans.append([s, c0])
        s = max(s, c1)                          # an overlapping cut still extends the removal
    spans.append([s, b])
    spans = [[round(x * FPS) / FPS, round(y * FPS) / FPS] for x, y in spans]
    for x, y in spans:
        if y - x < .2: print(f"  WARNING short span {x:.3f}-{y:.3f} kept")
    spans = [sp for sp in spans if sp[1] - sp[0] > .04]
    return spans, thr, en
if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    spans, thr, en = plan(cfg["wav"], cfg["t0"], cfg["a"], cfg["b"], drop=cfg.get("drop", []), exact=cfg.get("exact", []), dropw=cfg.get("dropw", []), q=cfg.get("q", 27))
    for m in cfg.get("more", []):          # an appended passage (its own window, wav and t0), cut the same way
        sp2, _, _ = plan(m["wav"], m["t0"], m["a"], m["b"], exact=m.get("exact", []))
        spans += sp2
    W = json.load(open(cfg["words"])); tot = 0
    for s0, s1 in spans:
        ws = [w["w"] for w in W if s0 - .12 <= w["s"] < s1 - .05]
        try: e0 = en[int((s0 - cfg["t0"]) * 100)]; e1 = en[int((s1 - cfg["t0"]) * 100) - 1]
        except IndexError: e0 = e1 = float("nan")
        print(f"{s0:8.3f}-{s1:8.3f} ({s1 - s0:5.2f}s) edge dB {e0:6.1f} {e1:6.1f} | {' '.join(ws)}"); tot += s1 - s0
    print(f"threshold {thr:.1f} dB, {len(spans)} spans, body {tot:.2f}s, with outro {tot + 4:.2f}s")
    json.dump(spans, open(cfg["out"], "w"))
