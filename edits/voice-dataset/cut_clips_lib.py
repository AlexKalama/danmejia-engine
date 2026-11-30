import subprocess, numpy as np, make_voice_dataset as D
SR = 48000
SRC = dict(gw="DAN VOICE - GREAT WALL (clean, no pauses).wav", aw="DAN VOICE - COME TO AWARENESS (clean, no pauses).wav")
OUT = D.OUT / "CLIPS 45-60s"
def read24(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "s32le", "-ac", "1", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "<i4").astype(np.float64) / 2**31
def quietest(y, a, b):
    a, b = max(0, int(a * SR)), min(len(y), int(b * SR)); h = 480
    if b - a <= h: return (a + b) // 2
    e = np.convolve(y[a:b] ** 2, np.ones(h), "valid"); return a + int(np.argmin(e)) + h // 2
