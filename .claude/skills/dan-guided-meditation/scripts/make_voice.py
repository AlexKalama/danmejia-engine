"""Cleaned, gated voice for the cut body: strong denoise (RNNoise mix 1.0 + FFT denoise), then a word-based gate: everything outside the spoken words
(+0.30 s before, +0.45 s after) is muted with 0.2 s ramps, so the pauses carry the music only (Dan: 'remove the background noise completely')."""
import json, subprocess, numpy as np, wave
FF = "/Users/aktorking/.local/bin/ffmpeg"; M = "/Users/aktorking/Downloads/danmejia-engine/library/models/rnnoise-bd.rnnn"
subprocess.run([FF, "-v", "error", "-y", "-i", "cut_body.mkv", "-vn", "-af", f"highpass=f=70,arnndn=m={M}:mix=1.0,afftdn=nr=14:nf=-50,deesser=i=0.35:f=0.5,equalizer=f=180:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-21dB:ratio=2.6:attack=12:release=140:makeup=3,atrim=start=0.035,asetpts=PTS-STARTPTS", "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", "voice_clean.wav"], check=True)
w = wave.open("voice_clean.wav"); sr = w.getframerate(); y = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
c = json.load(open("cut.json")); g = np.zeros(len(y), dtype=np.float32)
for wd in c["words"]:
    a = max(int((wd["start"] - 0.30) * sr), 0); b = min(int((wd["end"] + 0.45) * sr), len(y)); g[a:b] = 1.0
# smooth the mask (0.2 s ramps) and floor at -60 dB
k = int(0.2 * sr); kern = np.hanning(2 * k + 1); kern /= kern.sum()
gs = np.convolve(g, kern, mode="same"); gs = np.maximum(gs, 0.001); gs = np.maximum(gs, g * 0.0 + gs)
out = (y * gs).astype(np.float32)
with wave.open("voice.wav", "wb") as o:
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
print("voice.wav", round(len(y) / sr, 1), "s; muted share", round(float((g == 0).mean()), 3))
