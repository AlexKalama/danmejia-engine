"""Clips 07-17: the rest of both voice WAVs in 45-60 s pieces (a clip may join two passages), to reach ~15 min with clips 01-06."""
import json, subprocess, numpy as np, make_voice_dataset as D
from cut_clips_lib import read24, quietest, SR, SRC, OUT
CLIPS = [  # name, [(key, first word start, last word end), ...]
    ("GREAT WALL - wonders of the world", [("gw", 0.00, 58.36)]),
    ("GREAT WALL - use your body while you can", [("gw", 58.92, 113.62)]),
    ("GREAT WALL - surrender to a higher power", [("gw", 160.52, 187.22), ("gw", 247.50, 276.04)]),
    ("GREAT WALL - thinking makes you tired", [("gw", 328.54, 381.50)]),
    ("COME TO AWARENESS - breath and posture", [("aw", 47.06, 102.16)]),
    ("COME TO AWARENESS - collecting your focus", [("aw", 159.14, 208.60)]),
    ("COME TO AWARENESS - rays of the sun", [("aw", 208.76, 257.92)]),
    ("COME TO AWARENESS - everything is subjective", [("aw", 258.34, 307.02)]),
    ("COME TO AWARENESS - pain is temporary", [("aw", 307.24, 355.42)]),
    ("COME TO AWARENESS - put a smile on your face", [("aw", 356.00, 403.38)]),
    ("COME TO AWARENESS - blessing and goodbye", [("aw", 403.62, 452.28)]),
]
Y = {k: read24(D.OUT / f) for k, f in SRC.items()}; WS = {k: json.load(open(f"words_{k}.json")) for k in SRC}
f = int(0.01 * SR); fade = lambda z: (z.__setitem__(slice(0, f), z[:f] * np.linspace(0, 1, f)), z.__setitem__(slice(-f, None), z[-f:] * np.linspace(1, 0, f)), z)[-1]
tot = 0
for n, (name, segs) in enumerate(CLIPS, 7):
    parts, txt = [], []
    for k, s, e in segs:
        y, W = Y[k], WS[k]; L = len(y) / SR
        prev = max([w["e"] for w in W if w["e"] <= s + 0.01] or [0.0]); nxt = min([w["s"] for w in W if w["s"] >= e - 0.01] or [L])
        a = 0 if s == 0 else quietest(y, prev, s + 0.03); b = len(y) if nxt >= L - 0.01 else quietest(y, e - 0.03, nxt)
        parts.append(fade(y[a:b].copy())); txt.append(" ".join(w["w"] for w in W if w["s"] >= s - 0.01 and w["e"] <= e + 0.01))
    z = np.concatenate(parts); base = f"DAN VOICE {n:02d} - {name}"
    pcm = (np.clip(z, -1, 1 - 2**-23) * 2**31).astype("<i4").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", str(OUT / f"{base}.wav")], input=pcm, check=True)
    (OUT / f"{base}.txt").write_text(" ".join(t.strip() for t in txt) + "\n"); tot += len(z) / SR
    print(f"{base}: {len(z)/SR:.1f} s", flush=True)
print("new total", round(tot, 1), "s")
