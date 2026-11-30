"""Interview captions (reference style): phrase subtitles in Public Sans Italic ~42 px, off-white lowercase near the bottom (y ~ 85 %), no box;
question cards (YU-Helvetica Bold, yellow caps, top centre); level / key cards (Bodoni-H label + Metropolis).  Writes subs.ass + cards.ass (PlayRes 1920x1080)."""
import json, re
c = json.load(open("cut.json")); W = c["words"]; DUR = c["dur"]
FIX = {"kanika": "Khanika", "upakara": "Upacara", "upachara": "Upacara", "apana": "Appana", "lumpy": "Lumpi", "samadhi": "Samadhi", "pali": "Pali", "buddha": "Buddha", "thailand": "Thailand",
       "nirvana": "nirvana", "jhana": "Jhana", "river": "River", "mit": "MIT"}
def clean(w, nxt=None, prev=None):
    t = re.sub(r"[.,?!;:\"]", "", w).strip()
    if not t: return ""
    lo = t.lower()
    if lo == "ai" and nxt and nxt.lower().startswith("monastery"): return "i"
    if lo.startswith("monastery") and prev and prev.lower() == "ai": return "Monastery"
    if lo in ("i", "i'm", "i'll", "i've", "i'd"): return "I" + t[1:]
    if lo == "river" and prev and prev.lower() == "lumpy": return "River"
    return FIX.get(lo, lo)
words = []
for i, w in enumerate(W):
    t = clean(w["text"], W[i + 1]["text"] if i + 1 < len(W) else None, W[i - 1]["text"] if i else None)
    if t: words.append(dict(t=t, a=w["start"], b=w["end"], end=bool(re.search(r"[.?!]$", w["text"].strip())), comma=bool(re.search(r"[,;:]$", w["text"].strip()))))
# group into phrases: break at sentence ends, gaps >= 0.30 s, or > 40 characters (prefer commas)
phr = []; cur = []
def flush():
    global cur
    if cur: phr.append(cur); cur = []
for i, w in enumerate(words):
    cur.append(w); L = len(" ".join(x["t"] for x in cur)); gap = (words[i + 1]["a"] - w["b"]) if i + 1 < len(words) else 9
    if w["end"] or gap >= 0.30 or L >= 40 or (w["comma"] and L >= 22): flush()
flush()
# merge very short fragments into their neighbour when close in time and the line stays short
m = []
for p in phr:
    if m and len(" ".join(x["t"] for x in p)) <= 7 and p[0]["a"] - m[-1][-1]["b"] < 0.4 and len(" ".join(x["t"] for x in m[-1] + p)) <= 44 and not m[-1][-1]["end"]: m[-1] = m[-1] + p
    else: m.append(p)
phr = m
def ts(t): h, r = divmod(max(t, 0), 3600); mi, s = divmod(r, 60); return f"{int(h)}:{int(mi):02d}:{s:05.2f}"
ev = []
for k, p in enumerate(phr):
    a = p[0]["a"] - 0.02; b = p[-1]["b"] + 0.18; nxt = phr[k + 1][0]["a"] - 0.02 if k + 1 < len(phr) else DUR
    b = min(max(b, a + 0.6), nxt - 0.02) if nxt - 0.02 > a + 0.3 else b
    ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},S,,0,0,0,,{{\\an5\\pos(960,916)\\fad(70,90)}}{' '.join(x['t'] for x in p)}")
HDR = lambda styles: ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
 "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding", *styles, "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
# Public Sans Italic, off-white (#FFFBE6 -> BGR E6FBFF), tiny soft shadow only for legibility on the orange robes
open("subs.ass", "w").write("\n".join(HDR(["Style: S,Public Sans,42,&H00E6FBFF,&H00E6FBFF,&H00000000,&H78000000,0,-1,0,0,100,100,0.3,0,1,0,2,5,0,0,0,1"]) + ev) + "\n")
# ---- cards
TC = json.load(open("text_cards.json"))["cards"]
def body_of_src(src):
    for w in W:
        if w["src"] >= src - 1e-6: return w["start"]
    return DUR
cev = []; wins = []
for cd in TC:
    if cd["kind"] == "cta": continue
    a = body_of_src(cd["raw"]); b = min(a + cd["dur"], DUR); wins.append((cd["id"], round(a, 2), round(b, 2)))
    fade = "\\fad(180,220)"
    if cd["kind"] == "q":
        for j, ln in enumerate(cd["lines"]):
            y = 96 + j * 70
            cev.append(f"Dialogue: 2,{ts(a + 0.06 * j)},{ts(b)},Q,,0,0,0,,{{\\an5\\pos(960,{y})\\blur6\\alpha&HFF&\\fscx96\\fscy96\\t(0,220,\\blur0\\alpha&H00&\\fscx100\\fscy100){fade}}}{ln}")
    elif cd["kind"] == "level":
        cev.append(f"Dialogue: 2,{ts(a)},{ts(b)},LB,,0,0,0,,{{\\an5\\pos(960,92)\\blur6\\alpha&HFF&\\t(0,240,\\blur0\\alpha&H00&){fade}}}Level {cd['n']}")
        cev.append(f"Dialogue: 2,{ts(a + 0.10)},{ts(b)},LN,,0,0,0,,{{\\an5\\pos(960,170)\\blur6\\alpha&HFF&\\t(0,240,\\blur0\\alpha&H00&){fade}}}{cd['name']}")
        cev.append(f"Dialogue: 2,{ts(a + 0.20)},{ts(b)},LS,,0,0,0,,{{\\an5\\pos(960,232)\\blur6\\alpha&HFF&\\t(0,240,\\blur0\\alpha&H00&){fade}}}{cd['small']}")
    else:
        cev.append(f"Dialogue: 2,{ts(a)},{ts(b)},KB,,0,0,0,,{{\\an5\\pos(960,120)\\blur6\\alpha&HFF&\\fscx94\\fscy94\\t(0,260,\\blur0\\alpha&H00&\\fscx100\\fscy100){fade}}}{cd['big']}")
        cev.append(f"Dialogue: 2,{ts(a + 0.14)},{ts(b)},LS,,0,0,0,,{{\\an5\\pos(960,200)\\blur6\\alpha&HFF&\\t(0,240,\\blur0\\alpha&H00&){fade}}}{cd['small']}")
open("cards.ass", "w").write("\n".join(HDR([
 "Style: Q,YU-Helvetica,54,&H0000FCFC,&H0000FCFC,&H00101010,&H90000000,-1,0,0,0,100,100,-1.5,0,1,2,2,5,0,0,0,1",
 "Style: LB,BodoniH,70,&H0000FCFC,&H0000FCFC,&H00000000,&H90000000,0,1,0,0,100,100,-2,0,1,0,3,5,0,0,0,1",
 "Style: LN,Metropolis Extra Bold,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,-2.5,0,1,0,3,5,0,0,0,1",
 "Style: LS,Metropolis Medium,36,&H00F0F0F0,&H00F0F0F0,&H00000000,&H90000000,0,0,0,0,100,100,1.5,0,1,0,2,5,0,0,0,1",
 "Style: KB,Metropolis Extra Bold,90,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,-3,0,1,0,3,5,0,0,0,1"]) + cev) + "\n")
json.dump(dict(cards=wins), open("card_windows.json", "w"))
print("phrases", len(phr), "mean chars", round(sum(len(" ".join(x["t"] for x in p)) for p in phr) / len(phr), 1), "cards", wins)
