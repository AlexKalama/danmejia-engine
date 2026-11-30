"""Check no words were lost: transcribe the cleaned voice before and after pause removal and compare word sequences."""
import sys, re, difflib, numpy as np, make_voice_dataset as D
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
def words(y):
    seg, _ = m.transcribe(y.astype(np.float32)[::3].copy(), language="en", vad_filter=False, beam_size=1, condition_on_previous_text=False)
    return [re.sub(r"[^a-z0-9']", "", w.lower()) for s in seg for w in s.text.split() if re.sub(r"[^a-z0-9']", "", w.lower())]
def load_wav(p): return D.load(p, "anull")
pre = np.concatenate([D.load(D.RAW / f, D.CHAIN) for f in D.GW]); post = load_wav(D.OUT / "DAN VOICE - GREAT WALL (clean, no pauses).wav")
for name, a, b in (("Great Wall", pre, post), ("Awareness", D.load(D.ROOT / "edits/awareness/voice.wav", "anull"), load_wav(D.OUT / "DAN VOICE - COME TO AWARENESS (clean, no pauses).wav"))):
    A, B = words(a), words(b); sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
    lost = [" ".join(A[i1:i2]) for op, i1, i2, j1, j2 in sm.get_opcodes() if op in ("delete", "replace")]
    print(name, "words before", len(A), "after", len(B), "match", round(sm.ratio(), 3), "differences", len(lost), lost[:25], flush=True)
