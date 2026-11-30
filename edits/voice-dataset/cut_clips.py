"""Cut the hand-picked 45-60 s training clips from the de-paused voice WAVs (cuts land on the quietest 10 ms inside the pause)."""
import json, subprocess, numpy as np, make_voice_dataset as D
SRC = dict(gw="DAN VOICE - GREAT WALL (clean, no pauses).wav", aw="DAN VOICE - COME TO AWARENESS (clean, no pauses).wav")
CLIPS = [  # key, first word start, last word end, name
    ("gw", 114.04, 160.02, "GREAT WALL - grateful, travelling alone"),
    ("gw", 194.50, 247.24, "GREAT WALL - travel instead of a student loan"),
    ("gw", 276.84, 328.34, "GREAT WALL - obsessive or productive thought"),
    ("gw", 401.94, 454.44, "GREAT WALL - the present is melting away"),
    ("aw", 0.00, 46.86, "COME TO AWARENESS - welcome and gratitude"),
    ("aw", 102.34, 158.94, "COME TO AWARENESS - nowhere to go"),
]
OUT = D.OUT / "CLIPS 45-60s"; OUT.mkdir(exist_ok=True); SR = 48000
def read24(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "s32le", "-ac", "1", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "<i4").astype(np.float64) / 2**31
def quietest(y, a, b):
    a, b = max(0, int(a * SR)), min(len(y), int(b * SR)); h = 480
    if b - a <= h: return (a + b) // 2
    e = np.convolve(y[a:b] ** 2, np.ones(h), "valid"); return a + int(np.argmin(e)) + h // 2
rows = []
for n, (k, s, e, name) in enumerate(CLIPS, 1):
    y = read24(D.OUT / SRC[k]); W = json.load(open(f"words_{k}.json"))
    prev = max([w["e"] for w in W if w["e"] <= s + 0.01] or [0.0]); nxt = min([w["s"] for w in W if w["s"] >= e - 0.01] or [len(y) / SR])
    a = 0 if s == 0 else quietest(y, prev, s + 0.03); b = len(y) if nxt >= len(y) / SR - 0.01 else quietest(y, e - 0.03, nxt)
    z = y[a:b].copy(); f = int(0.01 * SR); z[:f] *= np.linspace(0, 1, f); z[-f:] *= np.linspace(1, 0, f)
    txt = " ".join(w["w"] for w in W if w["s"] >= s - 0.01 and w["e"] <= e + 0.01)
    base = f"DAN VOICE {n:02d} - {name}"
    pcm = (np.clip(z, -1, 1 - 2**-23) * 2**31).astype("<i4").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", str(OUT / f"{base}.wav")], input=pcm, check=True)
    (OUT / f"{base}.txt").write_text(txt.strip() + "\n")
    pk = 20 * np.log10(np.abs(z).max()); rows.append((base, len(z) / SR, pk))
    print(f"{base}: {len(z)/SR:.1f} s, peak {pk:.1f} dBFS, cut at {a/SR:.2f}-{b/SR:.2f}", flush=True)
print("total", round(sum(r[1] for r in rows), 1), "s")
