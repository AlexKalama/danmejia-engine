"""edgeaudit.py nN ... : verbatim large-v3 words of each Short's source window; lists every span edge that cuts through a word,
and what each gap between consecutive spans removes (for review against Dan's rule: only repeats, fillers and long silences)."""
import sys, os, json, subprocess
sys.path.insert(0, "."); import mq
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
P = "Umm, so, so I, I was, uh, like, the the, you know, I mean, ehh, hmm. Yeah, um, it's, it's like..."
for N in sys.argv[1:]:
    S = mq.spans(N); A = min(a for a, b in S) - 1; B = max(b for a, b in S) + 1
    c = f"{N}/work/verb_words.json"
    if os.path.exists(c) and json.load(open(c))["A"] == A: W = json.load(open(c))["w"]
    else:
        p = f"/tmp/claude-501/ea_{N}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{A}", "-t", f"{B-A}", "-i", mq.CLV, "-map", "0:a:0", "-ac", "1", "-ar", "16000", p])
        segs, _ = m.transcribe(p, language="en", vad_filter=False, initial_prompt=P, condition_on_previous_text=False, beam_size=5, word_timestamps=True)
        W = [dict(w=w.word.strip(), s=A + w.start, e=A + w.end) for s in segs for w in s.words]
        json.dump(dict(A=A, w=W), open(c, "w"))
    print(f"===== {N}")
    srt = sorted(S)
    for a, b in S:   # edges cutting into a word
        for w in W:
            if w["s"] < b - .06 and w["e"] > b + .08 and (w["s"] + w["e"]) / 2 < b + .2: print(f"  END {b:.2f} cuts '{w['w']}' [{w['s']:.2f}-{w['e']:.2f}]")
            if w["s"] < a - .08 and w["e"] > a + .06: print(f"  START {a:.2f} cuts '{w['w']}' [{w['s']:.2f}-{w['e']:.2f}]")
    for (a0, b0), (a1, b1) in zip(srt, srt[1:]):
        gone = [w["w"] for w in W if b0 - .03 < (w["s"] + w["e"]) / 2 < a1 + .03]
        if gone: print(f"  GAP {b0:.2f}-{a1:.2f} removes: {' '.join(gone)}")
    inside = lambda t: any(a <= t <= b for a, b in S)
    print("  KEPT:", " ".join(w["w"] for w in W if inside((w["s"] + w["e"]) / 2)))
