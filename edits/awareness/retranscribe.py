"""Block-wise re-transcription: Whisper's word times drift after long silences and it drops quiet speech. Find speech blocks by energy on the cleaned voice,
boost each block to a healthy level, transcribe each separately (times are then relative to the block = accurate), merge."""
import numpy as np, wave, json
from faster_whisper import WhisperModel
w = wave.open("voice_src16k.wav"); sr = w.getframerate(); y = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
H = int(0.05 * sr); n = len(y) // H
db = np.array([20 * np.log10(np.sqrt((y[i * H:(i + 1) * H] ** 2).mean()) + 1e-9) for i in range(n)])
floor = np.percentile(db, 10); thr = floor + 9; print("floor", round(floor, 1), "thr", round(thr, 1))
on = db > thr
blocks = []; i = 0
while i < n:
    if on[i]:
        j = i
        while j < n and (on[j] or (j + 1 < n and on[j + 1:j + 24].any())): j += 1       # bridge gaps < 1.2 s
        blocks.append([i * 0.05, j * 0.05]); i = j
    else: i += 1
# drop blips shorter than 0.5 s, pad, split blocks longer than 28 s at their quietest point
blocks = [[max(a - 0.4, 0), min(b + 0.5, n * 0.05)] for a, b in blocks if b - a >= 0.5]
out = []
for a, b in blocks:
    while b - a > 28:
        lo, hi = int((a + 14) / 0.05), int((a + 26) / 0.05); k = lo + int(np.argmin(db[lo:hi])); out.append([a, k * 0.05]); a = k * 0.05
    out.append([a, b])
print("blocks", len(out), "speech s", round(sum(b - a for a, b in out)))
json.dump(out, open("blocks.json", "w"))
m = WhisperModel("medium", compute_type="int8")
words = []
for k, (a, b) in enumerate(out):
    seg = y[int(a * sr):int(b * sr)].copy(); pk = np.abs(seg).max() + 1e-6
    g = min(0.7 / pk, 30.0); seg = np.clip(seg * g, -1, 1)
    segs, _ = m.transcribe(seg, language="en", word_timestamps=True, vad_filter=False, condition_on_previous_text=False, beam_size=5,
                           initial_prompt="Guided meditation by Dan. Breathe in through the nose, hold, sigh it out. Awareness, mind, body, relax, sun, peace.", no_speech_threshold=0.2, log_prob_threshold=-1.5, temperature=0.0)
    for s in segs:
        for wd in s.words: words.append(dict(text=wd.word.strip(), start=round(a + wd.start, 3), end=round(a + wd.end, 3), prob=round(wd.probability, 2)))
    print(k, round(a, 1), round(b, 1), len(words), flush=True)
json.dump(words, open("words_v3.json", "w"), indent=0)
open("transcript_v3.txt", "w").write(" ".join(wd["text"] for wd in words)); print("DONE", len(words))
