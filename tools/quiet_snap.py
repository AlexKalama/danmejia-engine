"""Cut points in quiet places. usage inside build_cut.py (after spans have a/b and words):
    from quiet_snap import refine ; unresolved = refine(spans, "audio16k.wav")
For each span: a (start) moves to the quietest 1/30 s frame in [first_word_start-0.25, first_word_start-0.03] and b (end) to the quietest frame in
[last_word_end-0.03, last_word_end+0.30] (never past the next span's a), so no join lands inside a word. Returns joins that stay inside speech (> 30% of speech level)
-> cover those with a fitting B-roll card (or an overlap) instead of leaving a jump cut. Source-timeline audio16k.wav (16 kHz mono) is expected."""
import subprocess, numpy as np
from pathlib import Path
def _env(wav):
    raw = subprocess.run([str(Path.home() / ".local/bin/ffmpeg"), "-v", "error", "-i", str(wav), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768; w = 160; n = len(x) // w
    e = np.sqrt((x[:n * w].reshape(n, w) ** 2).mean(1) + 1e-12); return e, np.percentile(e, 85)
def refine(spans, wav, fps=30):
    e, sp = _env(wav); lvl = lambda t: float(e[int(t * 100):int(t * 100) + 2].max()) / sp if int(t * 100) < len(e) else 0
    q = lambda lo, hi: min((k / fps for k in range(int(np.ceil(lo * fps)), int(hi * fps) + 1)), key=lambda t: (lvl(t), abs(t - (lo + hi) / 2)))
    bad = []
    for k, s in enumerate(spans):
        ws = s["words"]; fw, lw = ws[0]["start"], ws[-1]["end"]
        if k > 0: s["a"] = q(max(fw - 0.25, spans[k - 1]["b"] + 1 / fps), fw - 0.03)
        if k + 1 < len(spans):
            hi = min(lw + 0.30, spans[k + 1]["words"][0]["start"] - 0.03); s["b"] = q(lw - 0.03, max(hi, lw - 0.03 + 1 / fps))
        s["a"] = round(s["a"] * fps) / fps; s["b"] = round(s["b"] * fps) / fps
    for k in range(len(spans) - 1):
        la, lb = lvl(spans[k]["b"]), lvl(spans[k + 1]["a"])
        if la > .30 or lb > .30: bad.append((k + 1, round(la, 2), round(lb, 2)))
    return bad
