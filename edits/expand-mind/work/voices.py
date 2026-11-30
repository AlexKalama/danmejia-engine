import sys, json, subprocess, numpy as np, difflib; sys.path.insert(0, '.'); import mq
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
for N in sys.argv[1:]:
    W, v = mq.words(N); np.save(f'{N}/voice.npy', v); v.astype(np.float32).tofile('/tmp/claude-501/v.f32')
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "/tmp/claude-501/v.f32", "-ar", "16000", f"{N}/work/voice16.wav"], check=True)
    s, _ = m.transcribe(f"{N}/work/voice16.wav", language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    T = [dict(w=w.word.strip(), s=round(w.start, 2), e=round(w.end, 2), p=round(w.probability, 2)) for x in s for w in x.words]
    json.dump(T, open(f"{N}/work/tx_cut.json", "w"), indent=0)
    print(f"===== {N}", flush=True)
    W2, _ = mq.words_cut(N); json.dump(W2, open(f'{N}/words_out.json', 'w'), indent=0)
    print("CAPTION WORDS:", " ".join(('*' + w['w'] + '*' if w.get('new') else w['w']) for w in W2), flush=True)
print("VOICES-DONE")
