import json, subprocess, sys, os
from faster_whisper import WhisperModel
WIN = dict(n2=(790, 900), n3=(845, 1012), n4=(1000, 1102), n5=(1095, 1235), n6=(1450, 1530), n7=(1965, 2095))
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
for N, (a, b) in WIN.items():
    os.makedirs(f"{N}/work", exist_ok=True)
    if not os.path.exists(f"{N}/words_src.json"):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", "work/clv16.wav", f"{N}/src16.wav"], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", "raw/CLV2-2110.MP4", "-map", "0:a:0", "-c:a", "pcm_s16le", f"{N}/src48.wav"], check=True)
        segs, _ = m.transcribe(f"{N}/src16.wav", language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
        W = [dict(w=x.word.strip(), s=round(x.start + a, 3), e=round(x.end + a, 3), p=round(x.probability, 2)) for s in segs for x in s.words]
        json.dump(W, open(f"{N}/words_src.json", "w"), indent=0)
    if not os.path.exists(f"{N}/faces.json"):
        subprocess.run([sys.executable, "work/faces.py", str(a), str(b), f"{N}/faces.json"], check=True)
    print("PREP-DONE", N, flush=True)
print("ALL-PREP-DONE")
