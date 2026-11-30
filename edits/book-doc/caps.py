"""caps.py: long-form subtitles (Dan's spec: Public Sans Italic 47, #FFFBE6, soft shadow, centred at y 928, lower-case phrases, key words yellow)
hidden while a full-frame graphic, a chapter card or a dynamic text overlay is on screen -> caps.ass"""
import json, re, os
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
T = json.load(open("timeline.json")); W = T["words"]
HIDE = [(b["t0"], b["t1"]) for b in T["beats"] if b["kind"] in ("g", "ch", "dv")] + [(t["t0"] - .1, t["t1"] + .2) for t in T["texts"]]
KEY = {"normal", "more", "adaptation", "attention", "perception", "comparison", "enough", "missing", "satisfied", "extraordinary", "noticing", "abundance", "scarcity", "agreement", "here", "life"}
def clean(t):
    t = t.replace("…", "").replace("F#cking", "F*cking").replace("Mejía", "Mejia")
    t = re.sub(r"[.,?!;:\"“”]", "", t).strip(); lo = t.lower()
    if lo in ("i", "i'm", "i'll", "i've", "i'd"): return "I" + t[1:]
    if lo in ("dan", "mejia", "psychology", "friday", "tuesday", "instagram"): return t[0].upper() + lo[1:]
    return lo
ws = [dict(t=clean(w["w"]), a=w["s"], b=w["e"], end=bool(re.search(r"[.?!…]\W*$", w["w"])), com=bool(re.search(r"[,;:]\W*$", w["w"]))) for w in W if clean(w["w"])]
phr = []; cur = []
for i, w in enumerate(ws):
    cur.append(w); L = len(" ".join(x["t"] for x in cur)); g = ws[i + 1]["a"] - w["b"] if i + 1 < len(ws) else 9
    if w["end"] or g >= .28 or L >= 38 or (w["com"] and L >= 20): phr.append(cur); cur = []
if cur: phr.append(cur)
def paint(s): return " ".join("{\\c&H00E3FF&}" + w + "{\\c&HE6FBFF&}" if w.lower() in KEY else w for w in s.split(" "))
def ts(t): h, r = divmod(max(t, 0), 3600); m, s = divmod(r, 60); return f"{int(h)}:{int(m):02d}:{s:05.2f}"
ev = []; hidden = 0
for k, p in enumerate(phr):
    a = p[0]["a"] - .02; b = p[-1]["b"] + .16; nx = phr[k + 1][0]["a"] - .02 if k + 1 < len(phr) else T["dur"]
    b = min(max(b, a + .55), nx - .02) if nx - .02 > a + .3 else b
    if any(a < y and b > x for x, y in HIDE): hidden += 1; continue
    ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},S,,0,0,0,,{{\\an5\\pos(960,928)\\blur1.2\\alpha&HFF&\\t(0,90,\\blur0\\alpha&H00&)\\fad(0,80)}}{paint(' '.join(x['t'] for x in p))}")
HDR = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: S,Public Sans,47,&H00E6FBFF,&H00E6FBFF,&H00000000,&H64000000,0,-1,0,0,100,100,0.2,0,1,0,3,5,0,0,0,1", "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
open("caps.ass", "w").write("\n".join(HDR + ev) + "\n"); print("phrases", len(phr), "shown", len(ev), "hidden", hidden)
