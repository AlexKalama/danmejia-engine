"""Download Dan's reference videos (latest versions) from his shared Drive folders, then keep a 1080p reference copy.

Usage: python3 tools/fetch_refs.py [long|short|all] [--limit N]
Reads library/reference_drive/latest.json (built from the two share links, nested version folders resolved to the latest).
Writes library/reference_drive/videos/<kind>/<project>__<file>.mp4 (1080p, 15 fps, H.264 CRF 26, voice audio kept),
deletes the original after the copy is verified, skips files already done, and stops when free disk space < 30 GB.
Progress: library/reference_drive/fetch.log. Safe to re-run; failures (Drive quota) are retried on the next run.
"""
import json, re, shutil, subprocess, sys, time
from pathlib import Path
import sys as _sys, os as _os; _sys.path.append(_os.path.dirname(_os.path.abspath(__file__))); from venc import x264  # DAN_VENC encoder switch (tools/venc.py); unset = libx264, args unchanged

import gdown

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "library/reference_drive"
FF = str(Path.home() / ".local/bin/ffmpeg"); FP = str(Path.home() / ".local/bin/ffprobe")
want = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "all"
limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 10**9
sel = [x for x in json.load(open(REF / "latest.json")) if want in ("all", x["kind"])]
log = open(REF / "fetch.log", "a")
def say(m):
    line = f"{time.strftime('%H:%M:%S')} {m}"; print(line, flush=True); log.write(line + "\n"); log.flush()
def free_gb(): return shutil.disk_usage(str(ROOT)).free / 1e9
def slug(p): return re.sub(r"[^A-Za-z0-9]+", "_", p).strip("_")[:150]

done = 0
for x in sel:
    if done >= limit: break
    out = REF / "videos" / x["kind"] / (slug(x["path"].rsplit(".", 1)[0]) + ".mp4")
    if out.exists() and out.stat().st_size > 1e6: continue
    if free_gb() < 30: say(f"STOP: free disk {free_gb():.0f} GB < 30 GB"); break
    out.parent.mkdir(parents=True, exist_ok=True)
    raw = out.with_suffix(".raw")
    say(f"download {x['path']}")
    try:
        got = gdown.download(id=x["id"], output=str(raw), quiet=True, resume=True)
        if not got or not raw.exists(): raise RuntimeError("no file (Drive quota or permission)")
        subprocess.run([FF, "-v", "error", "-y", "-i", str(raw), "-vf", "scale=-2:'min(1080,ih)',fps=15",
                        *x264("-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-pix_fmt", "yuv420p"),
                        "-c:a", "aac", "-b:a", "96k", str(out)], check=True)
        d = subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)],
                           capture_output=True, text=True).stdout.strip().strip(",")
        raw.unlink(); done += 1
        say(f"ok {out.name} {float(d):.0f}s {out.stat().st_size/1e6:.0f} MB; free {free_gb():.0f} GB")
    except Exception as e:
        say(f"FAIL {x['path']}: {str(e)[:160]}")
        if raw.exists(): raw.unlink()
say(f"finished: {done} new")
