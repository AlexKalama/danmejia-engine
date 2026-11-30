"""Transcribe a media file to words JSON (faster-whisper medium int8). usage: transcribe.py in.(mov|mp4) out.json"""
import json, subprocess, sys, tempfile, os
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
wav = out.replace(".json", ".16k.wav")
subprocess.run(["/Users/aktorking/.local/bin/ffmpeg","-v","error","-y","-i",src,"-vn","-ac","1","-ar","16000",wav],check=True)
m = WhisperModel("medium", device="cpu", compute_type="int8")
segs, info = m.transcribe(wav, word_timestamps=True, vad_filter=True, language="en")
res=[]
for s in segs:
    res.append({"start":round(s.start,2),"end":round(s.end,2),"text":s.text.strip(),
                "words":[{"w":w.word,"s":round(w.start,2),"e":round(w.end,2)} for w in (s.words or [])]})
    print(round(s.end), flush=True)
json.dump({"duration":info.duration,"segments":res},open(out,"w"))
print("DONE-RAW" if "5375" in src else "DONE", out, flush=True)
