"""Checkpoint-A only: large-v3 on the first END+3 s of the current cut voice -> full/words_cut.json + full/edl_tx.json (same format as full_tx.py)."""
import json, subprocess, proj
from faster_whisper import WhisperModel
END = float(open("sample_end.txt").read()) + 3
subprocess.run([proj.ffmpeg, "-v", "error", "-y", "-i", "full/voice_final.wav", "-t", f"{END:.2f}", "-af", "adelay=2000,aresample=16000", "-ac", "1", "full/voice16_s.wav"], check=True)
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
exec(open("full_tx.py").read().split("# PROJECT: prompt")[1].split("\n", 1)[1].split("segs, _")[0])   # P = the film's prompt
segs, _ = m.transcribe("full/voice16_s.wav", word_timestamps=True, vad_filter=False, language="en", beam_size=5, condition_on_previous_text=False, initial_prompt=P)
W = [[w.start - 2, w.end - 2, w.word, round(w.probability, 3)] for s in segs for w in s.words]
json.dump(W, open("full/words_cut.json", "w")); json.dump(json.load(open("full/edl.json")), open("full/edl_tx.json", "w"))
print(" ".join(w[2].strip() for w in W))
