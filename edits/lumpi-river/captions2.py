"""v2 subtitles: Public Sans Italic phrases (same family as the references, a little larger), key words in yellow; hidden on the full-screen list and silhouette cards."""
import json, re
c = json.load(open("cut2.json")); W = c["words"]; DUR = c["dur"]; SH = json.load(open("shots2.json"))["shots"]
STRIP = [(s["f0"] / 30, s["f1"] / 30) for s in SH if s["type"] == "fx" and s.get("id") == "nirvana"]
FIX = {"lumpy": "Luang Pi", "river": "River", "kanika": "Khanika", "upakara": "Upacara", "upachara": "Upacara", "apana": "Appana", "samadhi": "Samadhi", "pali": "Pali", "buddha": "Buddha", "thailand": "Thailand", "entry": "in-tray", "wondering": "wandering", "youtube": "YouTube", "mit": "MIT"}
KEY = {"samadhi", "chaos", "stillness", "still", "waves", "retreat", "bliss", "nirvana", "unwind", "khanika", "upacara", "appana", "absorption", "concentration", "momentary", "neighborhood", "gratitude", "thoughts", "kind", "joy", "happiness", "clarity"}
def clean(t):
    t = re.sub(r"[.,?!;:\"]", "", t).strip(); lo = t.lower()
    if lo in ("i", "i'm", "i'll", "i've", "i'd"): return "I" + t[1:]
    return FIX.get(lo, lo)
ws = [dict(t=clean(w["text"]), a=w["start"], b=w["end"], end=bool(re.search(r"[.?!]$", w["text"].strip())), com=bool(re.search(r"[,;:]$", w["text"].strip())), src=w["src"]) for w in W if clean(w["text"])]
EDITS = [("so yes at the beginning", "yes in the beginning"), ("I felt that level", "I feel that level"), ("I called that", "I would call that"), ("that stillness then definitely", "that stillness now then definitely"), ("even a long period", "even longer"), ("going for extremely long periods", "going for an extremely long period"), ("define thought", "define a thought"), ("ten minutes just one", "ten minutes and just one"), ("that's been reset", "being reset"), ("before we close", "so before we close"), ("and so on a meditation", "so on a meditation"), ("just one single experience", "one single experience"), ('a I at know that first', 'a guide at first'), ('is on your mind just goes', 'is on your mind and just goes'), ('embrace the chaos recognize', 'embrace the chaos right recognize'), ('weird effects some people', 'weird effects but yeah some people'), ('stillness now you still have this problem in an hour', 'stillness but you still have this problem or in an hour'), ('breaks up when', 'breaks off when'), ('one meditation so level two', 'one meditation okay so level two'), ('maybe for some meditations', 'maybe for like some meditations'), ('so I began my process', 'so that began my process'), ('joined this is a little bit deeper program', 'joined you know a little bit you know deeper program'), ('so happy because I know', 'so happy you know like because I know'), ("I don't have to think why I don't need to think and most", "I don't think I don't have to think why you know like I don't need to think and like most"), ('being reset maybe', 'being reset you know maybe'), ('I would say if you want', 'I always say if you want'), ('to revise them real quick', 'revise them real quick'), ('what happens as the stack', 'what happens as this stack'), ('soon get back to where', 'soon see where'), ('developed our religious', 'developed I believe'), ("minute a of", "a minute of"), ("so for me I'm", "so for me you know I'm"), ("just bringing my mind", "just like bringing my mind"), ("this issue once you put", "this issue or whatever once you put"), ("an hour period you can have", "an hour period yeah you can have"), ("I meditate I'm so happy", "I meditate I just like I'm so happy"), ('yes embrace', 'embrace'), ("you're going to be lucky", "you'll be lucky"), ("a benefit there's degrees", "a benefit you know there's degrees"), ('very long distances', 'very long distance right'), ('it happens and', 'it happened and'), ("asking me I don't like", "asking me like I don't like"), ('I tell them the mind', 'I tell them you know like the mind'), ('chaos right recognize', 'chaos right you know recognize'), ('well some people maybe do but it starts', "it's just like some people maybe yeah yeah it starts"), ("in Pali what's the name", "in Pali or like what's the name"), ('I feel that level', 'yeah I feel that level'), ('but then finally you can', 'but then finally I said you can'), ('for long periods and this', 'for a long period and this'), ('focus these are', 'focus yeah these are'), ('keep meditating later that day', 'keep meditating like later that day'), ('much easier but if', 'much easier yeah but if'), ('River have helped', 'River have had helped'), ("just said I've been", "just said like I've been"), ('excited about so again', 'excited about and so again')]
applied = 0
for old, new in EDITS:
    o = [x.lower() for x in old.split()]; n = new.split(); hit = None
    for i in range(len(ws) - len(o) + 1):
        if [ws[i + k]["t"].lower() for k in range(len(o))] == o: hit = i; break
    if hit is None: print("edit not found:", old); continue
    seg = ws[hit:hit + len(o)]; a, b = seg[0]["a"], seg[-1]["b"]; step = (b - a) / max(len(n), 1)
    ws[hit:hit + len(o)] = [dict(t=FIX.get(t.lower(), t) if t != "I" else t, a=a + step * j, b=a + step * (j + 1), end=seg[-1]["end"] and j == len(n) - 1, com=False, src=seg[0]["src"]) for j, t in enumerate(n)]; applied += 1
print("caption edits applied:", applied, "of", len(EDITS))
phr = []; cur = []
for i, w in enumerate(ws):
    cur.append(w); L = len(" ".join(x["t"] for x in cur)); g = ws[i + 1]["a"] - w["b"] if i + 1 < len(ws) else 9
    if w["end"] or g >= .28 or L >= 38 or (w["com"] and L >= 20): phr.append(cur); cur = []
if cur: phr.append(cur)
def text(p):
    s = " ".join(x["t"] for x in p); s = re.sub(r"\bexperience them in a happiness\b", "experience inner happiness", s); s = re.sub(r"\bai Monastery\b|\bai monastery\b", "iMonastery", s); s = re.sub(r"\bteachings on Luang Pi\b", "teachings Luang Pi", s); return s
def paint(s):
    out = []
    for w in s.split(" "):
        out.append("{\\c&H00E3FF&}" + w + "{\\c&HE6FBFF&}" if w.lower() in KEY else w)
    return " ".join(out)
def ts(t): h, r = divmod(max(t, 0), 3600); m, s = divmod(r, 60); return f"{int(h)}:{int(m):02d}:{s:05.2f}"
ev = []
for k, p in enumerate(phr):
    a = p[0]["a"] - .02; b = p[-1]["b"] + .16; nx = phr[k + 1][0]["a"] - .02 if k + 1 < len(phr) else DUR
    b = min(max(b, a + .55), nx - .02) if nx - .02 > a + .3 else b
    st_ = "B" if any(a < y and b > x for x, y in STRIP) else "S"
    ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},{st_},,0,0,0,,{{\\an5\\pos(960,928)\\blur1.2\\alpha&HFF&\\t(0,90,\\blur0\\alpha&H00&)\\fad(0,80)}}{paint(text(p))}")
HDR = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding", "Style: S,Public Sans,47,&H00E6FBFF,&H00E6FBFF,&H00000000,&H64000000,0,-1,0,0,100,100,0.2,0,1,0,3,5,0,0,0,1", "Style: B,Public Sans,47,&H00E6FBFF,&H00E6FBFF,&H000B0B0B,&H000B0B0B,0,-1,0,0,100,100,0.2,0,3,12,0,5,0,0,0,1", "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
open("subs2.ass", "w").write("\n".join(HDR + ev) + "\n"); print("phrases", len(phr), "shown", len(ev), "max chars", max(len(text(p)) for p in phr))
