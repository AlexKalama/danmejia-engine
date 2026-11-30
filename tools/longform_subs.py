"""Burn Dan's monk-Short subtitle style into a 16:9 long-form: Public Sans Italic, #FFFBE6, thin dark outline,
soft shadow, no box, at most 2 lines, hard cuts between cards. Words come from the edit's captions.json.

Usage: python3 tools/longform_subs.py <edit_dir> <in.mp4> <out.mp4> [--size 40] [--y 86]
Size and position scale from the Short rail (42 px at 1080x1920) to Dan's measured long-form caption
(about 1.9% of the long side, about 85% down).
"""
import json, subprocess, sys
from pathlib import Path
import sys as _sys, os as _os; _sys.path.append(_os.path.dirname(_os.path.abspath(__file__))); from venc import x264  # DAN_VENC encoder switch (tools/venc.py); unset = libx264, args unchanged

ROOT = Path(__file__).resolve().parents[1]
FF = str(Path.home() / ".local/bin/ffmpeg")
edit, src, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
size = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else 40
ypct = float(sys.argv[sys.argv.index("--y") + 1]) if "--y" in sys.argv else 86

cap = json.load(open(edit / "captions.json"))
words = []
items = cap if isinstance(cap, list) else (cap.get("chunks") or cap.get("captions") or cap.get("words") or [])
for ch in items:  # either caption chunks with "words", or a flat word list
    if isinstance(ch, dict) and ch.get("words"):
        words += ch["words"]
    elif isinstance(ch, dict) and "text" in ch and "start" in ch:
        words.append(ch)

# cards: break at sentence ends or pauses, at most ~2 lines (about 9 words / 52 chars)
cards, cur = [], []
for i, w in enumerate(words):
    cur.append(w)
    txt = " ".join(x["text"] for x in cur)
    nxt = words[i + 1] if i + 1 < len(words) else None
    gap = (nxt["start"] - w["end"]) if nxt else 9
    if (w["text"].rstrip()[-1:] in ".?!" and len(cur) >= 3) or gap > 0.6 or len(cur) >= 9 or len(txt) >= 52 or not nxt:
        cards.append(cur); cur = []

def ts(t):
    h, r = divmod(max(t, 0), 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"

def wrap(t):  # balanced 2-line break at about 40 chars
    if len(t) <= 40: return t
    ws = t.split(); best = min(range(1, len(ws)), key=lambda k: abs(len(" ".join(ws[:k])) - len(" ".join(ws[k:]))))
    return " ".join(ws[:best]) + r"\N" + " ".join(ws[best:])

y = int(1080 * ypct / 100)
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 2", "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       # colours are &HAABBGGRR; #FFFBE6 -> &H00E6FBFF
       f"Style: Rail,Public Sans,{size},&H00E6FBFF,&H00E6FBFF,&H50000000,&H8C000000,0,1,0,0,100,100,0.8,0,1,1.3,2,2,300,300,{1080 - y},1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for k, c in enumerate(cards):
    a = c[0]["start"]; b = cards[k + 1][0]["start"] if k + 1 < len(cards) else c[-1]["end"] + 0.4
    b = min(b, c[-1]["end"] + 1.2)
    text = " ".join(x["text"] for x in c).strip().lower()  # lower case, as on the monk Shorts
    ass.append(f"Dialogue: 0,{ts(a)},{ts(b)},Rail,,0,0,0,,{{\\blur0.6}}{wrap(text)}")
sub = edit / "longform.ass"
sub.write_text("\n".join(ass) + "\n", encoding="utf-8")
fonts = ROOT / "library/fonts/dan-exact"
subprocess.run([FF, "-v", "error", "-y", "-i", src, "-vf", f"ass={sub}:fontsdir={fonts}",
                *x264("-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p"), "-c:a", "copy", out], check=True)
print(f"{len(cards)} subtitle cards -> {out}")
