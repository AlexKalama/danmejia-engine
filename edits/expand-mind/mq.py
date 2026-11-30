"""expand-mind (fork of monk-qa) shared helpers: spans -> output timeline, word times on the cut (onset-snapped on the clean CLV voice)."""
import json, os, re, subprocess, numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); FPS = 30; SR = 48000
# Expand-mind (IMG_4949, one locked iPhone 4K camera). CLV keeps its old name for every audio tool: it is the levelled, cleaned voice
# (work/voice_clean.wav, same timeline as the raw). RAW is the picture.
CLV = os.path.join(ROOT, "work/voice_clean.wav"); RAW = os.path.join(ROOT, "raw/IMG_4949.MOV")
OFF = lambda t: 0.0
n_ = lambda w: re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))

def spans(N): return json.load(open(os.path.join(ROOT, N, "spans.json")))

def o(S, t):
    """source time -> output time. Spans may be re-ordered (a line moved to the end); a time inside a removed pause lands on the
    start of the span that follows it in source order."""
    base = 0.0; starts = []
    for a, b in S:
        if a - 1e-6 <= t <= b + 1e-6: return base + t - a
        starts.append((a, base)); base += b - a
    nxt = [(a, bs) for a, bs in starts if a > t]
    return min(nxt)[1] if nxt else base


def place(S, w):
    """the span that holds most of a word (None if the word was cut out)"""
    best = None
    for a, b in S:
        ov = min(b, w["e"]) - max(a, w["s"])
        if ov > 0 and (best is None or ov > best[0]): best = (ov, a, b)
    if best is None: return None
    ov, a, b = best
    return (max(w["s"], a), min(w["e"], b)) if ov >= .4 * (w["e"] - w["s"]) or ov > .12 else None


def voice(S):
    """the cut voice, mono float32 48 k, exact length (sum of spans). Joins sit in quiet: each piece gets 20 ms sine fades in place
    (no overlap, so picture and sound never drift)."""
    out = []; f = int(.02 * SR)
    for a, b in S:
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.4f}", "-t", f"{b - a + .05:.4f}", "-i", CLV, "-map", "0:a:0", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
        y = np.frombuffer(r, np.float32).copy()[:int(round((b - a) * SR))]
        g = np.sin(np.linspace(0, np.pi / 2, f)) ** 2; y[:f] *= g; y[-f:] *= g[::-1]
        out.append(y)
    v = np.concatenate(out)
    return v

def words(N, extra=()):
    """source large-v3 words mapped onto the cut; starts snapped to the voice onset (10 ms energy)"""
    S = spans(N); W = json.load(open(os.path.join(ROOT, N, "words_src.json")))
    a0, b1 = S[0][0], S[-1][1]
    v = voice(S); k = 480; en = 20 * np.log10(np.sqrt((v[:len(v) // k * k].reshape(-1, k) ** 2).mean(1)) + 1e-9)
    thr = max(float(np.percentile(en, 85)) - 26, -50.0)
    out = []
    for w in list(W) + [dict(x) for x in extra]:
        pl = place(S, w)
        if pl is None: continue
        s_, e_ = o(S, pl[0]), o(S, pl[1]); out.append(dict(w=w["w"], s=s_, e=max(e_, s_ + .06), p=w.get("p", 1)))
    out.sort(key=lambda w: w["s"])
    for i, w in enumerate(out):               # snap a start to the nearest clear onset within 0.4 s
        lo = out[i - 1]["s"] + .12 if i else 0.0; hi = out[i + 1]["s"] - .05 if i + 1 < len(out) else 1e9
        best = None
        for j in range(max(int((w["s"] - .4) * 100), 8), min(int((w["s"] + .4) * 100), len(en))):
            if en[j] > thr and (en[j - 8:j] < thr).all() and (best is None or abs(j / 100 - w["s"]) < abs(best - w["s"])): best = j / 100
        if best is not None and lo < best < hi: w["s"] = best
    return out, v


def words_cut(N, fillers=("uh", "um", "ah", "er", "hmm")):
    """caption words = the source words (punctuated) re-timed on THIS Short's cut voice (large-v3, n/work/tx_cut.json), plus every word
    the cut transcript hears that the source pass merged away (fillers excepted). Starts snapped to the voice onset."""
    import difflib
    W, v = words(N); T = json.load(open(os.path.join(ROOT, N, "work", "tx_cut.json")))
    A = [n_(w["w"]) for w in W]; B = [n_(w["w"]) for w in T]; out = []
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if op == "equal":
            for k in range(a1 - a0): w = dict(W[a0 + k]); w["s"], w["e"] = T[b0 + k]["s"], T[b0 + k]["e"]; out.append(w)
        elif op == "insert":
            out += [dict(w=T[k]["w"], s=T[k]["s"], e=T[k]["e"], new=1) for k in range(b0, b1) if B[k] not in fillers]
        elif op == "delete": print("  not heard on the cut (dropped):", [W[k]["w"] for k in range(a0, a1)])
        else:   # replace: keep the source spelling ("going to" for "gonna"); if the cut hears extra real words, add them
            src = [n_(W[k]["w"]) for k in range(a0, a1)]
            extra = [T[k] for k in range(b0, b1) if B[k] not in fillers and B[k] not in src and B[k] not in ("gonna",)]
            ts = T[b0]["s"]; te = T[b1 - 1]["e"]; n = a1 - a0
            for k in range(n): w = dict(W[a0 + k]); w["s"] = ts + (te - ts) * k / n; w["e"] = ts + (te - ts) * (k + 1) / n; out.append(w)
            if extra: print("  replace adds:", [x["w"] for x in extra], "near", [W[k]["w"] for k in range(a0, a1)])
    out.sort(key=lambda w: w["s"])
    k = 480; en = 20 * np.log10(np.sqrt((v[:len(v) // k * k].reshape(-1, k) ** 2).mean(1)) + 1e-9)
    thr = max(float(np.percentile(en, 85)) - 26, -50.0); ns = 0
    def onset_after(t, lim):          # first frame from t where the voice comes up out of quiet
        for j in range(max(int(t * 100), 15), min(int(lim * 100), len(en))):
            if en[j] > thr and (en[j - 3:j] < thr).all(): return j / 100
        return None
    for i, w in enumerate(out):
        j = int(w["s"] * 100)
        if j >= len(en): continue
        hi = out[i + 1]["e"] - .06 if i + 1 < len(out) else 1e9
        in_quiet = (en[max(j - 2, 0):j + 3] < thr).all()
        if not in_quiet and w["e"] - w["s"] > .55:      # a long word that straddles a real pause starts after the pause
            je = min(int(w["e"] * 100), len(en)); q = en[j:je] < thr; run = 0; last_end = None
            for kk, qq in enumerate(q):
                run = run + 1 if qq else 0
                if run >= 30: last_end = j + kk
            if last_end is not None:
                o = onset_after(last_end / 100, min(w["e"] + .3, hi))
                if o is not None and o < hi:
                    w["s"] = o; ns += 1
                    if i: out[i - 1]["e"] = min(out[i - 1]["e"], o - .02)
                    continue
        if in_quiet:                     # Whisper parked the word inside a pause: it starts where the voice comes back
            o = onset_after(w["s"], min(w["s"] + 1.5, hi))
            if o is not None and o < hi:
                w["s"] = o; w["e"] = max(w["e"], o + .08); ns += 1
                if i: out[i - 1]["e"] = min(out[i - 1]["e"], o - .02)
        else:                            # inside speech: only pull back onto its own onset if one is just before it
            best = None
            for jj in range(max(j - 30, 15), j + 1):
                if en[jj] > thr and (en[jj - 15:jj] < thr).all(): best = jj / 100
            if best is not None and (not i or best > out[i - 1]["s"] + .1) and abs(best - w["s"]) > .03:
                w["s"] = best; ns += 1
    for i in range(1, len(out)):    # keep the order: a word never starts before the previous one has begun
        if out[i]["s"] < out[i - 1]["s"] + .1: out[i]["s"] = out[i - 1]["s"] + .1; out[i]["e"] = max(out[i]["e"], out[i]["s"] + .08)
    print(f"  {ns} word starts moved onto the voice onset after a pause")
    return out, v


def clean_alphas(MT, src, n, tag, step=2):
    """Premium cut-out for the openers (Dan 2026-11-23: the old mattes wobbled). BiRefNet only takes a 1024 square: run it on the
    1080x1080 top square of the portrait frame (head + shoulders, where the words sit behind him) instead of squashing the whole
    1080x1920 frame; a key every 2 frames carried by optical flow; then a 3-frame temporal median so the edge never shimmers.
    Below the square his body is fully opaque (nothing is ever drawn behind his chest)."""
    al = MT.biref_alphas(src, n, 0, step=step, region=(0, 0, 1080, 1080), tag=tag + "_sq")
    full = MT.biref_alphas(src, n, 0, step=6, tag=tag)           # whole-frame matte (cached from earlier builds) for the body below the square
    A = [np.clip(a, 0, 1).astype(np.float32) if a is not None else None for a in al]
    out = []
    ys = np.arange(1920, dtype=np.float32)[:, None]; wsq = np.clip((1060 - ys) / 120, 0, 1)   # square matte above y 940, full matte below 1060
    for k in range(n):
        win = [A[j] for j in (k - 1, k, k + 1) if 0 <= j < n and A[j] is not None]
        m = np.median(np.stack(win), 0) if len(win) == 3 else (A[k] if A[k] is not None else np.zeros((1920, 1080), np.float32))
        f = np.clip(full[k], 0, 1).astype(np.float32) if full[k] is not None else m
        out.append((m * wsq + f * (1 - wsq)).astype(np.float32))
    return out
