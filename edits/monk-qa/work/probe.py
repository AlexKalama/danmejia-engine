"""probe.py '[[a,b],[c,d]]' ... : build the cut voice from source spans and transcribe it verbatim (large-v3), to hear a splice"""
import sys, json, subprocess, numpy as np
sys.path.insert(0, "."); import mq
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
P = "Umm, so, so I, I was, uh, like, the the, you know, I mean, ehh, hmm. Yeah, um, it's, it's like..."
for k, arg in enumerate(sys.argv[1:]):
    S = json.loads(arg); v = mq.voice(S); p = f"/tmp/claude-501/probe{k}.wav"; subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar","48000","-ac","1","-i","-",p],input=v.astype(np.float32).tobytes())
    segs, _ = m.transcribe(p, language="en", word_timestamps=True, vad_filter=False, initial_prompt=P, condition_on_previous_text=False)
    print(arg, "->", " ".join(f"{w.word.strip()}@{w.start:.2f}" for s in segs for w in s.words), flush=True)
