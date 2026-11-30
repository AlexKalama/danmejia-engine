"""v4: remove three unintended bits from the finished body WITHOUT re-running the whole chain.
  C1  "So today," (mispronounced first attempt; Dan repeats it right after)        body 22.033-22.633
  C2  stray spoken "of" before "that you have" (restart, not captioned)            body 53.100-53.500
  C3  spoken "like" in "is just like illuminating" (filler, not captioned)         body 695.933-696.533
All cuts sit in silence (checked against the voice energy).  Cuts are whole frames so picture and voice stay locked.
Edits: body_plain.mp4 (frames), voice.wav (samples), words_mask.ass + cards.ass (times).  Originals are kept as *_v3.*."""
import re, shutil, subprocess, sys, wave
from pathlib import Path
import numpy as np

FF = "/Users/aktorking/.local/bin/ffmpeg"
FR = [(661, 679), (1593, 1605), (20874, 20896)]            # [a, b) body frames removed
CUTS = [(a / 30, b / 30) for a, b in FR]
REMOVED = sum(b - a for a, b in CUTS)
def g(t):                                                   # old body time -> new body time (continuous)
    return t - sum(min(ce - cs, max(0.0, t - cs)) for cs, ce in CUTS)

for n in ("body_plain.mp4", "voice.wav", "words_mask.ass", "cards.ass"):
    b = Path(n.replace(".", "_v3.", 1) if False else n.rsplit(".", 1)[0] + "_v3." + n.rsplit(".", 1)[1])
    if not b.exists(): shutil.copy(n, b)

# --- picture: done by trim_video.py (frame-exact pipe)

# --- voice (sample exact, 6 ms fades at each join)
w = wave.open("voice_v3.wav"); sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth(); raw = w.readframes(w.getnframes()); w.close()
y = np.frombuffer(raw, dtype=np.int16).reshape(-1, ch).astype(np.float32)
keep, cur = [], 0
for cs, ce in CUTS:
    a, b = round(cs * sr), round(ce * sr); seg = y[cur:a].copy(); k = int(0.006 * sr); seg[-k:] *= np.linspace(1, 0, k)[:, None]; keep.append(seg); cur = b
    nxt = y[cur:cur + 1]  # fade-in applied when the next segment is appended
last = y[cur:].copy(); keep.append(last)
out = []
for i, seg in enumerate(keep):
    if i > 0: k = int(0.006 * sr); seg = seg.copy(); seg[:k] *= np.linspace(0, 1, k)[:, None]
    out.append(seg)
z = np.concatenate(out).clip(-32768, 32767).astype(np.int16)
o = wave.open("voice.wav", "wb"); o.setnchannels(ch); o.setsampwidth(sw); o.setframerate(sr); o.writeframes(z.tobytes()); o.close()
print("voice", round(len(y) / sr, 3), "->", round(len(z) / sr, 3))

# --- captions (ASS times)
def ts(s): h, m, x = s.split(":"); return int(h) * 3600 + int(m) * 60 + float(x)
def fmt(t): t = max(t, 0); cs = round(t * 100); return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"
DROP = [(21.84, 22.76), (52.34, 52.36 - 1)]                 # first "So" and "today," units; nothing else dropped
for name in ("words_mask.ass", "cards.ass"):
    out = []; n_drop = 0
    for ln in open(name.replace(".ass", "_v3.ass"), encoding="utf-8").read().split("\n"):
        m = re.match(r"(Dialogue: \d+,)(\d+:\d+:\d+\.\d+),(\d+:\d+:\d+\.\d+)(,.*)", ln)
        if not m: out.append(ln); continue
        a, b = ts(m.group(2)), ts(m.group(3))
        if name == "words_mask.ass" and 21.84 <= a <= 22.76: n_drop += 1; continue      # unit 'So' and unit 'today,' (the first, mispronounced attempt)
        a2, b2 = g(a), g(b)
        if b2 - a2 < 0.05: n_drop += 1; continue
        out.append(m.group(1) + fmt(a2) + "," + fmt(b2) + m.group(4))
    open(name, "w", encoding="utf-8").write("\n".join(out)); print(name, "dropped", n_drop)
print("removed", round(REMOVED, 3), "s;  g(861.70) =", round(g(861.70), 3), " g(862.0)=", round(g(862.0), 3))
