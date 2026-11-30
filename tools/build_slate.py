"""Build one edit folder per slate piece of clips/img-5277/slate.json.

Each folder gets source.mp4 (the sentence ranges joined) and words.raw.json (re-timed). Pieces in "shorts60"
keep the 4K source, so the 9:16 crop stays sharp. The older lists use 1080p.
Usage: python3 tools/build_slate.py [piece names...]
"""
import json, re, subprocess, sys
from pathlib import Path
import sys as _sys, os as _os; _sys.path.append(_os.path.dirname(_os.path.abspath(__file__))); from venc import x264  # DAN_VENC encoder switch (tools/venc.py); unset = libx264, args unchanged

ROOT = Path(__file__).resolve().parents[1]
CL = ROOT / "clips/img-5277"
FF = str(Path.home() / ".local/bin/ffmpeg")
words = [w for w in json.load(open(CL / "words.raw.json")) if w.get("type", "word") == "word"]

# sentence index -> word indices, the same split as sentences.txt
sents, cur = [], []
for i, w in enumerate(words):
    cur.append(i)
    if re.search(r"[.?!]$", w["text"]):
        sents.append(cur); cur = []
if cur: sents.append(cur)

slate = json.load(open(CL / "slate.json"))
only = set(sys.argv[1:])
four_k = {p["name"] for p in slate.get("shorts60", [])}
for p in slate["pieces"] + slate["long"] + slate.get("pieces40", []) + slate.get("shorts60", []):
    if only and p["name"] not in only:
        continue
    d = ROOT / "edits" / f"img5277-{p['name']}"
    if (d / "source.mp4").exists():
        print("skip", d.name); continue
    d.mkdir(parents=True, exist_ok=True)
    segs, out_words, t = [], [], 0.0
    for a, b in p["ranges"]:
        ws = [words[k] for s in sents[a - 1:b] for k in s]
        s0 = max(0.0, ws[0]["start"] - 0.2); s1 = ws[-1]["end"] + 0.3
        segs.append((s0, s1))
        for w in ws:
            out_words.append(dict(w, start=round(w["start"] - s0 + t, 3), end=round(w["end"] - s0 + t, 3)))
        t += s1 - s0
    vf = "fps=30" if p["name"] in four_k else "scale=1920:1080,fps=30"
    parts = []
    for i, (s0, s1) in enumerate(segs):
        f = d / f".seg{i}.mp4"
        subprocess.run([FF, "-v", "error", "-y", "-ss", f"{s0:.3f}", "-i", str(CL / "source.mp4"), "-t", f"{s1 - s0:.3f}",
                        "-vf", vf, *x264("-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-g", "30", "-bf", "0",
                        "-pix_fmt", "yuv420p"), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(f)], check=True)
        parts.append(f)
    lst = d / ".concat.txt"
    lst.write_text("".join(f"file '{x}'\n" for x in parts))
    subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(d / "source.mp4")], check=True)
    for x in parts: x.unlink()
    lst.unlink()
    json.dump(out_words, open(d / "words.raw.json", "w"))
    json.dump({"from": str(CL), "ranges": p["ranges"], "segments_s": segs, "title": p["title"],
               "remix": len(p["ranges"]) > 1, "aspect": p.get("aspect", "9:16")}, open(d / "clip.json", "w"), indent=1)
    print(d.name, f"{t:.1f}s", "remix" if len(segs) > 1 else "", "4K" if p["name"] in four_k else "")
