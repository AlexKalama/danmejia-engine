"""Dan's long-form / Short text layer as one ASS pass: subtitle + Metropolis key text.

Usage: python3 tools/overlay_text.py <edit_dir> <in.mp4> <out.mp4> [--subs] [--texts spec.json] [--sub-size 39] [--sub-y 87]

--subs   burn the Public Sans Italic subtitle exactly as on the monk Shorts: cream #FFFBE6, lower case, NO outline,
         NO shadow, no box (measured 39 px at 1080p on Dan's latest long-form, 87 % down).
--texts  spec.json: list of key-text blocks (Dan's Metropolis text, measured from ORjZ_9UVW4w):
  {"mode":"right","start":70.0,"end":76.0,"lines":[[["Instead of ",0],["identifying",1],[" with your",0]],[["thoughts, simply ",0],["observe",1],[" them.",0]]]}
     right block, right-aligned at the right margin, vertically centred (45 %), Metropolis SemiBold 61 px (calibrated to libass; measured 48.75 % of the frame width),
     white with yellow (#F5F500) keywords (the 1 flag), tracking -0.04 em, soft shadow.
  {"mode":"list","start":..,"end":..,"items":[{"t":0.0,"parts":[["1. Being the ",0],["observer",1]]}, ...]}
     left-aligned numbered list at x 3.5 %, Metropolis Bold 64.5 px, items revealed one by one at start+t.
     (pair with a "dim" window in broll_insert.py so the footage goes dark grayscale like Dan's)
  {"mode":"above","start":..,"end":..,"y":14.0,"lines":[...]}  centred line for Shorts, above the head / card,
     Metropolis SemiBold 60 px, white with a drop shadow.
  {"mode":"hook","start":..,"end":..,"text":"HOW DO YOU LET GO OF NEGATIVE THOUGHTS?"}  yellow YU-Helvetica Bold caps (tight, as on the monk hook), top, 2 lines.
Entrances (ASS): text slides 40 px toward its rest position while it fades in over 0.45 s with a short blur; it
dissolves over 0.3 s on exit. Nothing flat-pastes in.
"""
import json, subprocess, sys
from pathlib import Path
import sys as _sys, os as _os; _sys.path.append(_os.path.dirname(_os.path.abspath(__file__))); from venc import x264  # DAN_VENC encoder switch (tools/venc.py); unset = libx264, args unchanged

ROOT = Path(__file__).resolve().parents[1]
FF = str(Path.home() / ".local/bin/ffmpeg"); FP = str(Path.home() / ".local/bin/ffprobe")
edit, src, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
subs = "--subs" in sys.argv
texts = json.load(open(arg("--texts"))) if arg("--texts") else []
W, H = [int(x) for x in subprocess.run([FP, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                        "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().strip(",").split(",")]
S = H / 1080 if W > H else W / 1080  # scale factor against a 1080-short-side canvas
sub_size = float(arg("--sub-size", 39)) * S
sub_y = float(arg("--sub-y", 87 if W > H else 79.5))

def ts(t):
    h, r = divmod(max(t, 0), 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"

def bgr(hexrgb):  # "#RRGGBB" -> "&HBBGGRR&"
    h = hexrgb.lstrip("#"); return f"&H{h[4:6]}{h[2:4]}{h[0:2]}&"

WHITE, YELLOW, CREAM = bgr("#FFFFFF"), bgr("#F5F500"), bgr("#FFFBE6")
ass = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "", "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       f"Style: Rail,Public Sans,{sub_size:.1f},&H00E6FBFF,&H00E6FBFF,&H00000000,&H00000000,0,1,0,0,100,100,0.6,0,1,0,0,2,{int(W*0.15)},{int(W*0.15)},{int(H*(100-sub_y)/100)},1",
       f"Style: MetroR,Metropolis,{61*S:.1f},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,600,0,0,0,100,100,0,0,1,0,3,6,0,{int(W*0.035)},0,1",
       f"Style: MetroL,Metropolis,{64.5*S:.1f},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,700,0,0,0,100,100,0,0,1,0,3,7,0,0,0,1",
       f"Style: MetroT,Metropolis,{60*S:.1f},&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,600,0,0,0,100,100,0,0,1,0,3,8,0,0,0,1",
       f"Style: Hook,YU-Helvetica,{92*S:.1f},{YELLOW},{YELLOW},&H00000000,&H78000000,1,0,0,0,100,100,-6.0,0,1,0,3,8,0,0,0,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]

def run(parts):  # [[text, yellow?], ...] -> override-tagged text
    o = []
    for t, y in parts:
        col = YELLOW if y else WHITE
        o.append(f"{{\\c{col}}}{t}")
    return "".join(o)

def ev(a, b, style, text, pos=None, move=None):
    fade = f"\\fad(450,300)"
    tag = f"{{{fade}\\blur1.2"
    if move: tag += f"\\move({move[0]},{move[1]},{move[2]},{move[3]},0,450)"
    elif pos: tag += f"\\pos({pos[0]},{pos[1]})"
    tag += "}"
    ass.append(f"Dialogue: 1,{ts(a)},{ts(b)},{style},,0,0,0,,{tag}{text}")

if subs:
    cap = json.load(open(edit / "captions.json"))
    words, items = [], (cap if isinstance(cap, list) else (cap.get("chunks") or cap.get("captions") or cap.get("words") or []))
    for ch in items:
        if isinstance(ch, dict) and ch.get("words"): words += ch["words"]
        elif isinstance(ch, dict) and "text" in ch and "start" in ch: words.append(ch)
    cards, cur = [], []
    for i, w in enumerate(words):
        cur.append(w); txt = " ".join(x["text"] for x in cur); nxt = words[i + 1] if i + 1 < len(words) else None
        gap = (nxt["start"] - w["end"]) if nxt else 9
        if (w["text"].rstrip()[-1:] in ".?!" and len(cur) >= 3) or gap > 0.6 or len(cur) >= 9 or len(txt) >= 52 or not nxt:
            cards.append(cur); cur = []
    def wrap(t):
        if len(t) <= 40: return t
        ws = t.split(); k = min(range(1, len(ws)), key=lambda k: abs(len(" ".join(ws[:k])) - len(" ".join(ws[k:]))))
        return " ".join(ws[:k]) + r"\N" + " ".join(ws[k:])
    for k, c in enumerate(cards):
        a = c[0]["start"]; b = cards[k + 1][0]["start"] if k + 1 < len(cards) else c[-1]["end"] + 0.4
        b = min(b, c[-1]["end"] + 1.2)
        t = " ".join(x["text"] for x in c).strip().lower().replace(" i ", " I ").replace(" i'", " I'")
        if t.startswith("i "): t = "I " + t[2:]
        ass.append(f"Dialogue: 0,{ts(a)},{ts(b)},Rail,,0,0,0,,{{\\blur0.4}}{wrap(t)}")

for t in texts:
    a, b, m = t["start"], t["end"], t["mode"]
    if m == "right":
        x = W - int(W * 0.035); y0 = int(H * 0.45)
        n = len(t["lines"]); pitch = int(80 * S)
        for i, line in enumerate(t["lines"]):
            y = y0 + int((i - (n - 1) / 2) * pitch)
            ev(a + i * 0.18, b, "MetroR", run(line), move=(x + int(40 * S), y, x, y)) if False else \
                ass.append(f"Dialogue: 1,{ts(a + i * 0.18)},{ts(b)},MetroR,,0,0,0,,{{\\an6\\fad(450,300)\\blur1.2\\move({x + int(40*S)},{y},{x},{y},0,450)}}{run(line)}")
    elif m == "list":
        x = int(W * 0.035); y0 = int(H * 0.27); pitch = int(150 * S)
        for i, it in enumerate(t["items"]):
            y = y0 + i * pitch
            ass.append(f"Dialogue: 1,{ts(a + it['t'])},{ts(b)},MetroL,,0,0,0,,{{\\an7\\fad(400,300)\\blur1.2\\move({x - int(40*S)},{y},{x},{y},0,450)}}{run(it['parts'])}")
    elif m == "above":
        y = int(H * t.get("y", 14) / 100); n = len(t["lines"]); pitch = int(72 * S)
        for i, line in enumerate(t["lines"]):
            yy = y + i * pitch
            ass.append(f"Dialogue: 1,{ts(a + i * 0.15)},{ts(b)},MetroT,,0,0,0,,{{\\an8\\fad(450,300)\\blur1.2\\move({W//2},{yy + int(30*S)},{W//2},{yy},0,450)}}{run(line)}")
    elif m == "hook":
        words = t["text"].split()
        if len(t["text"]) > 28:  # balanced 2-line split by character count, like Dan's 29 + 29
            k = min(range(1, len(words)), key=lambda k: abs(len(" ".join(words[:k])) - len(" ".join(words[k:]))))
            lines = [" ".join(words[:k]), " ".join(words[k:])]
        else:
            lines = [t["text"]]
        ass.append(f"Dialogue: 1,{ts(a)},{ts(b)},Hook,,0,0,{int(H*0.09)},,{{\\an8\\fad(300,300)\\blur1.2\\pos({W//2},{int(H*0.09)})}}{(chr(92)+'N').join(lines)}")

sub = edit / "overlay.ass"
sub.write_text("\n".join(ass) + "\n", encoding="utf-8")
fonts = ROOT / "library/fonts/dan-exact"
# fontconfig needs the folders: the metropolis family lives one level down
vf = f"ass={sub}:fontsdir={fonts}"
subprocess.run([FF, "-v", "error", "-y", "-i", src, "-vf", vf, *x264("-c:v", "libx264", "-preset", "medium", "-crf", "17",
                "-pix_fmt", "yuv420p"), "-c:a", "copy", out], check=True)
print(f"overlay_text: {len(texts)} text blocks{' + subtitles' if subs else ''} -> {out}")
