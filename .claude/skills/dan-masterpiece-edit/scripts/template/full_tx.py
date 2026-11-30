"""large-v3 on the finished cut voice (2 s lead pad) -> full/words_cut.json in body-timeline seconds"""
import json, subprocess, proj
from faster_whisper import WhisperModel
FF = proj.ffmpeg
subprocess.run([FF, "-v", "error", "-y", "-i", "full/voice_final.wav", "-af", "adelay=2000,aresample=16000", "-ac", "1", "full/voice16.wav"], check=True)
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=6)
# PROJECT: prompt with this video's places, apps, names and the title line
P = ("Dan Mejia's last day in Shanghai, China: the Bund, Pudong, the Bund Sightseeing Tunnel, the Oriental Pearl Tower, Yuyuan Garden. "
     "Amap, Alipay, WeChat, DiDi, Uber, Grab, Meituan, 200 yuan, Chongqing, Dallas, Miami, McDonald's. Everything has a checkout date.")
segs, _ = m.transcribe("full/voice16.wav", word_timestamps=True, vad_filter=False, language="en", beam_size=5, condition_on_previous_text=False, initial_prompt=P)
W = [[w.start - 2, w.end - 2, w.word, round(w.probability, 3)] for s in segs for w in s.words]
json.dump(W, open("full/words_cut.json", "w")); json.dump(json.load(open("full/edl.json")), open("full/edl_tx.json", "w"))   # template: full_caps.py maps words through the EDL they were made on
print(" ".join(w[2].strip() for w in W))
