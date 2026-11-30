"""hookrows.py handle...: one line per torn-down video: W (>=2x median) / C, views, x-median, seconds, the opening
spoken line (report.json hooks) and the first on-screen text the OCR read (look.json). For coding hooks and triggers."""
import json, sys
from pathlib import Path
for h in sys.argv[1:]:
    d = Path("creator-teardowns") / h
    try: V = {v["id"]: v for v in json.load(open(d / "videos.json"))["videos"]}; R = json.load(open(d / "report.json"))
    except Exception: continue
    for k in R.get("hooks") or []:
        v = V.get(k["id"], {}); lk = {}
        try: lk = json.load(open(d / "video" / f"{k['id']}.look.json"))
        except Exception: pass
        ocr = ((lk.get("captions") or {}).get("first_text") or (lk.get("first_text") or ""))
        x = v.get("vs_median") or 0
        print(f"{h[:14]:14s} {'W' if x >= 2 else 'C'} {v.get('view_count', 0):>10,} x{x:<5} {v.get('duration', 0):>4}s | {(k.get('opening_line') or '')[:90]} | os:{str(k.get('title_on_screen'))[:50]}")
