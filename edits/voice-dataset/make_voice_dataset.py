"""Dan's voice only, for training a voice model (Dan, 2026-11-10). No music, SFX or picture; long pauses removed, words never cut.
Great Wall: the five unedited recordings through the approved voice chain (tools/clean_voice.sh filters, mono, 48 kHz float), joined in order.
Come to Awareness: the finished, cleaned body voice (edits/awareness/voice.wav; music was never in it).
Pause rule: speech found from 10 ms energy; anything quieter than the speech threshold for more than 0.4 s is shortened to 0.3 s (0.15 s kept each side, 15 ms crossfade).
Level: -16 LUFS integrated, true peak under -1.5 dB, 48 kHz 24-bit mono WAV."""
import subprocess, json, re, sys, wave
from pathlib import Path
import numpy as np
FF = str(Path.home() / ".local/bin/ffmpeg"); SR = 48000
ROOT = Path("/Users/aktorking/Downloads/danmejia-engine"); RAW = Path("/Users/aktorking/Documents/DAN FREE MIND HUB/CLAUDE EDIT RAW FILES")
OUT = ROOT / "out/2026-11-10/pending/DAN-VOICE-TRAINING"; OUT.mkdir(parents=True, exist_ok=True)
M = ROOT / "library/models/rnnoise-bd.rnnn"
CHAIN = f"highpass=f=70,arnndn=m={M}:mix=0.9,afftdn=nr=6:nf=-45,deesser=i=0.35:f=0.5,equalizer=f=180:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-21dB:ratio=2.6:attack=12:release=140:makeup=3"
GW = ["GREAT WALL SHORT I UNEDITED.mov", "GREAT WALL SHORT II UNEDITED .mov", "GREAT WALL SHORT III UNEDITED.mov", "GREAT WALL SHORT IV UNEDITED.mov", "GREAT WALL SHORT V UNEDITED.mov"]
def load(src, af):
    r = subprocess.run([FF, "-v", "error", "-i", str(src), "-vn", "-af", af + ",aresample=48000:filter_size=64:phase_shift=10:cutoff=0.97", "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()
def db(x): return 20 * np.log10(np.maximum(x, 1e-9))
def depause(y, name):
    h = SR // 100; n = len(y) // h; e = db(np.sqrt((y[:n * h].reshape(n, h) ** 2).mean(1)))
    speech = np.percentile(e, 95); thr = max(speech - 34, np.percentile(e, 20) + 8)
    act = e > thr
    i = 0                                                        # fill holes under 0.25 s (inside words / between syllables)
    while i < n:
        if not act[i]:
            j = i
            while j < n and not act[j]: j += 1
            if 0 < i and j < n and j - i < 25: act[i:j] = True
            i = j
        else: i += 1
    i = 0                                                        # drop blips under 60 ms (clicks, taps)
    while i < n:
        if act[i]:
            j = i
            while j < n and act[j]: j += 1
            if j - i < 6: act[i:j] = False
            i = j
        else: i += 1
    out = []; X = int(0.015 * SR); keep = int(0.15 * SR); i = 0; removed = 0.0; gaps = 0
    segs = []; s = 0                                             # cut points: long quiet runs become 0.2 s + 0.2 s
    while i < n:
        if not act[i]:
            j = i
            while j < n and not act[j]: j += 1
            if j - i > 40:
                a, b = i * h + keep, j * h - keep
                if i == 0: a = 0
                if j == n: b = len(y)
                segs.append((s, a)); s = b; removed += (b - a) / SR; gaps += 1
            i = j
        else: i += 1
    segs.append((s, len(y))); segs = [(a, b) for a, b in segs if b - a > 2 * X]
    z = y[segs[0][0]:segs[0][1]].copy()
    ramp = np.linspace(0, 1, X, dtype=np.float32)
    for a, b in segs[1:]:
        p = y[a:b]; z[-X:] = z[-X:] * (1 - ramp) + p[:X] * ramp; z = np.concatenate([z, p[X:]])
    print(f"{name}: {len(y)/SR:.1f} s -> {len(z)/SR:.1f} s ({gaps} long pauses shortened, {removed:.1f} s removed; speech p95 {speech:.1f} dB, threshold {thr:.1f} dB)", flush=True)
    return z
def write(z, path, lufs=-16.0, tp=-1.5):
    tmp = OUT / "_tmp.wav"
    with wave.open(str(tmp), "wb") as o:
        o.setnchannels(1); o.setsampwidth(4); o.setframerate(SR)
    raw = (np.clip(z.astype(np.float64), -1, 1) * 2147483647).astype(np.int32)
    subprocess.run([FF, "-v", "error", "-y", "-f", "s32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s32le", str(tmp)], input=raw.tobytes(), check=True)
    m = subprocess.run([FF, "-hide_banner", "-i", str(tmp), "-af", f"loudnorm=I={lufs}:TP={tp}:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    af = (f"loudnorm=I={lufs}:TP={tp}:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,"
          f"aresample=48000")
    subprocess.run([FF, "-v", "error", "-y", "-i", str(tmp), "-af", af, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s24le", str(path)], check=True); tmp.unlink()
    print("wrote", path.name, flush=True)
if __name__ == "__main__":
    which = sys.argv[1:] or ["greatwall", "awareness"]
    if "greatwall" in which:
        parts = []
        for f in GW:
            y = load(RAW / f, CHAIN); parts.append(depause(y, f)); parts.append(np.zeros(int(0.5 * SR), np.float32))
        write(np.concatenate(parts[:-1]), OUT / "DAN VOICE - GREAT WALL (clean, no pauses).wav")
    if "awareness" in which:
        y = load(ROOT / "edits/awareness/voice.wav", "anull")
        write(depause(y, "Come to Awareness voice"), OUT / "DAN VOICE - COME TO AWARENESS (clean, no pauses).wav")
