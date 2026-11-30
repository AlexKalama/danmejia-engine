"""Frame-level audit of one reference Short: text (OCR), B-roll share, cut rate, loudness.
Usage: python tools/audit_ref.py <video> <out.json>   (run with the editor venv python)"""
import json, subprocess, sys, io, re, colorsys
from pathlib import Path
from PIL import Image
from ocrmac import ocrmac
FF = str(Path.home() / ".local/bin/ffmpeg"); FP = str(Path.home() / ".local/bin/ffprobe")
v, out = sys.argv[1], sys.argv[2]
dur = float(subprocess.check_output([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v]).decode().strip().strip(","))
wh = subprocess.check_output([FP, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", v]).decode().strip().strip(",").split(",")
W, H = int(wh[0]), int(wh[1]); FPS = 3
tmp = Path("/tmp/aud_" + re.sub(r"\W+", "_", Path(v).stem)[:40]); tmp.mkdir(exist_ok=True)
subprocess.run([FF, "-v", "error", "-y", "-i", v, "-vf", f"fps={FPS},scale=540:-2", "-q:v", "3", str(tmp / "f%04d.jpg")], check=True)
frames = sorted(tmp.glob("f*.jpg")); rows = []
def saf(im):
    im = im.resize((48, 85)).convert("RGB"); b = im.tobytes(); n = 0; T = 48 * 85
    for i in range(0, len(b), 3):
        h, s, val = colorsys.rgb_to_hsv(b[i] / 255, b[i + 1] / 255, b[i + 2] / 255)
        if 0.04 <= h <= 0.11 and s >= 0.6 and val >= 0.45: n += 1
    return n / T
for i, f in enumerate(frames):
    im = Image.open(f); res = ocrmac.OCR(im, recognition_level="accurate").recognize()
    texts = [(t, c, (b[0], 1 - b[1] - b[3], b[2], b[3])) for t, c, b in res if c > 0.5 and len(t.strip()) > 1]
    rows.append(dict(t=i / FPS, saf=saf(im), texts=[dict(s=t, x=b[0], y=b[1], w=b[2], h=b[3]) for t, c, b in texts]))
cuts = subprocess.run([FF, "-i", v, "-vf", "select='gt(scene,0.3)',metadata=print:file=-", "-an", "-f", "null", "-"], capture_output=True, text=True).stdout.count("pts_time")
lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run([FF, "-i", v, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)
saf_med = sorted(r["saf"] for r in rows)[len(rows) // 2]
broll = sum(1 for r in rows if r["saf"] < max(0.03, saf_med * 0.3)) / len(rows)
tv = [r for r in rows if r["texts"]]
ys = sorted(t["y"] for r in tv for t in r["texts"]); hs = sorted(t["h"] for r in tv for t in r["texts"])
med = lambda a: a[len(a) // 2] if a else None
phr = []
for r in rows:
    for t in r["texts"]:
        if not phr or phr[-1][1] != t["s"]: phr.append((round(r["t"], 1), t["s"], round(t["y"], 2), round(t["h"] * H)))
json.dump(dict(video=Path(v).name, dur=dur, size=[W, H], cuts=cuts, cuts_per_10s=round(cuts / dur * 10, 1), lufs=lufs[-1] if lufs else None,
               text_time_share=round(len(tv) / len(rows), 2), text_y_median=med(ys), text_h_px_median_at_1920=round(med(hs) * 1920) if hs else None,
               broll_share=round(broll, 2), saffron_median=round(saf_med, 3), phrases=phr[:60]), open(out, "w"), indent=1)
print("ok", Path(v).name[:50], cuts, round(broll, 2))
