"""Body captions v3 (2026-11-06). Every spoken word, huge heavy Metropolis lowercase with the difference-blend 'negative' look (libass mask -> ffmpeg).
Fast words are shown TWO AT A TIME as one short line ('you see', 'if you') instead of stacking; a caption never overlaps the next one.
Yellow Bodoni-H cards only for the breath cues and the blessing (two lines: YU-Helvetica lead-in + Bodoni word)."""
import json, re
c = json.load(open("cut.json")); W = c["words"]; DUR = c["dur"]; SP = c["spans"]
def to_body(src):
    for s in SP:
        if s["a"] - 1e-6 <= src <= s["b"] + 1e-6: return s["t0"] + src - s["a"]
    d = [(abs(src - s["a"]), s["t0"]) for s in SP] + [(abs(src - s["b"]), s["t0"] + s["b"] - s["a"]) for s in SP]; return min(d)[1]
words = [dict(text=w["text"], start=w["start"], end=w["end"], src=w["src"]) for w in W]
# Dan on camera (src seconds): greeting, neck/posture, 'the nature of the mind', 'everything is subjective', blessing + goodbye. zoom = (start scale, end scale)
DAN_SRC = [(17.8, 49.4, (1.0, 1.12)), (85.0, 125.8, None), (313.1, 346.6, (1.12, 1.0)), (566.5, 606.2, (1.0, 1.12)), (878.5, 1e9, (1.0, 1.14))]
DAN = [(to_body(a), (DUR if b > 2000 else to_body(b)), z) for a, b, z in DAN_SRC]
def is_dan(t): return any(a - 0.05 <= t <= b + 0.05 for a, b, _ in DAN)
norm = lambda s: re.sub(r"[^a-z']", "", s.lower())
def find(seq, after_src=0.0, nth=0):
    hits = [i for i in range(len(words) - len(seq) + 1) if words[i]["src"] >= after_src and all(norm(words[i + k]["text"]) == seq[k] for k in range(len(seq)))]
    return hits[nth]
def at(seq, after, off=0.0, nth=0): return words[find(seq, after, nth)]["start"] + off
def end_of(seq, after, nth=0): i = find(seq, after, nth); return words[i + len(seq) - 1]["end"]
CARDS = []
def card(lines, a, b): CARDS.append(dict(lines=lines, a=round(a, 3), b=round(b, 3)))
def card2(lead, big, a, b): CARDS.append(dict(lines=[(lead, "lead"), (big, "big")], a=round(a, 3), b=round(b, 3)))
# breath cycles (single-line Bodoni cards)
card([("Breathe in", "big")], at(["breathe", "through", "the", "nose"], 137) - 0.05, at(["hold", "it", "in"], 139) - 0.15)
card([("Hold", "big")], at(["hold", "it", "in"], 139) - 0.05, at(["release", "through"], 142) - 0.1)
card([("Breathe out", "big")], at(["release", "through"], 142) - 0.05, at(["let's", "do", "it", "again"], 145) - 0.2)
t_again = end_of(["let's", "do", "it", "again"], 146)
card([("Breathe in", "big")], t_again + 0.45, at(["hold", "it"], 150) - 0.1)
card([("Hold", "big")], at(["hold", "it"], 150) - 0.05, at(["sigh", "it", "out"], 153) - 0.1)
card([("Breathe out", "big")], at(["sigh", "it", "out"], 153) - 0.05, at(["let's", "do", "it", "once"], 160) - 0.2)
card([("Breathe in", "big")], at(["breathe", "in", "through", "the", "nose"], 164) - 0.05, at(["hold", "it"], 167) - 0.1)
card([("Hold", "big")], at(["hold", "it"], 167) - 0.05, at(["sigh", "it", "out"], 170) - 0.1)
card([("Breathe out", "big")], at(["sigh", "it", "out"], 170) - 0.05, at(["just", "let's", "start", "paying"], 175) - 0.2)
# blessing (two lines)
a = at(["may", "you", "be", "well"], 880) - 0.05; card2("may you be", "well", a, a + 3.0)
a = at(["may", "you", "be", "happy"], 880) - 0.05; card2("may you be", "happy", a, a + 3.0)
a = at(["may", "you", "be", "at", "peace"], 880) - 0.05; card2("may you be", "at peace", a, a + 3.4)
CARDS.sort(key=lambda x: x["a"])
for k in range(len(CARDS) - 1): CARDS[k]["b"] = min(CARDS[k]["b"], CARDS[k + 1]["a"] - 0.04)
card_windows = [(x["a"], x["b"]) for x in CARDS]
in_card = lambda t: any(a - 0.05 <= t <= b for a, b in card_windows)
# ---- caption units: words closer than 0.34 s go together (max two per unit)
units = []; i = 0
while i < len(words):
    w = words[i]
    if in_card(w["start"]) or in_card(w["start"] + 0.2): i += 1; continue
    txt = re.sub(r"[.,?!;:\"]", "", w["text"]).strip()
    if txt == "i": txt = "I"
    if not txt: i += 1; continue
    nxt = words[i + 1] if i + 1 < len(words) else None
    if nxt and nxt["start"] - w["start"] < 0.34 and not in_card(nxt["start"]):
        t2 = re.sub(r"[.,?!;:\"]", "", nxt["text"]).strip(); t2 = "I" if t2 == "i" else t2
        units.append(dict(text=f"{txt} {t2}", start=w["start"], first_end=nxt["end"])); i += 2
    else:
        units.append(dict(text=txt, start=w["start"], first_end=w["end"])); i += 1
def ts(t): h, r = divmod(max(t, 0), 3600); m, s = divmod(r, 60); return f"{int(h)}:{int(m):02d}:{s:05.2f}"
ev = []
for k, u in enumerate(units):
    a = u["start"]; nxt = units[k + 1]["start"] if k + 1 < len(units) else a + 1.0
    b = nxt if nxt - a < 0.9 else a + max(0.5, min(0.9, u["first_end"] - a + 0.25))
    b = max(b, a + (0.36 if " " in u["text"] else 0.24)); b = min(b, nxt) if nxt > a + 0.1 else b
    y = 640 if is_dan(a) else 585
    ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},W,,0,0,0,,{{\\an5\\pos(960,{y})\\blur9\\alpha&HFF&\\fscx94\\fscy94\\t(0,100,\\blur0\\alpha&H00&\\fscx100\\fscy100)\\fad(0,60)}}{u['text']}")
HDR = lambda styles: ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
 "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding", *styles, "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
open("words_mask.ass", "w").write("\n".join(HDR(["Style: W,Metropolis Extra Bold,150,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,-7,0,1,0,0,5,0,0,0,1"]) + ev) + "\n")
from PIL import ImageFont
_bh = ImageFont.truetype("test/fd/BodoniH Bold Italic.ttf", 200)
def bw(txt, size, tr=-0.09): return _bh.getlength(txt) / 200 * size + len(txt) * tr * size
cev = []
for cd in CARDS:
    a, b = cd["a"], cd["b"]; dan = is_dan(a); n = len(cd["lines"])
    if n == 1:
        txt = cd["lines"][0][0]; y = 700 if not dan else 800
        cev.append(f"Dialogue: 1,{ts(a)},{ts(b)},K,,0,0,0,,{{\\an5\\pos(960,{y})\\fs150\\blur8\\alpha&HFF&\\fscx92\\fscy92\\t(0,130,\\blur0\\alpha&H00&\\fscx100\\fscy100)\\fad(0,120)}}{txt}")
    else:
        lead, big = cd["lines"][0][0], cd["lines"][1][0]; size = 176
        while bw(big, size) > 1500 and size > 90: size -= 4
        y1 = 640 if not dan else 700; y2 = y1 + 128
        cev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Y,,0,0,0,,{{\\an5\\pos(960,{y1})\\blur8\\alpha&HFF&\\fscx94\\fscy94\\t(0,130,\\blur0\\alpha&H00&\\fscx100\\fscy100)\\fad(0,120)}}{lead[0].upper() + lead[1:]}")
        cev.append(f"Dialogue: 1,{ts(a + 0.10)},{ts(b)},K,,0,0,0,,{{\\an5\\pos(960,{y2})\\fs{size}\\blur8\\alpha&HFF&\\fscx92\\fscy92\\t(0,130,\\blur0\\alpha&H00&\\fscx100\\fscy100)\\fad(0,120)}}{big[0].upper() + big[1:]}")
open("cards.ass", "w").write("\n".join(HDR(["Style: K,BodoniH,150,&H0000FCFC&,&H0000FCFC&,&H00000000,&H00001C1C,0,1,0,0,100,100,-8,0,1,0,6,5,0,0,0,1", "Style: Y,YU-Helvetica,104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,-8,0,1,0,3,5,0,0,0,1"]) + cev) + "\n")
json.dump(dict(dan=[(a, b, z) for a, b, z in DAN], cards=CARDS, nunits=len(units)), open("key_windows.json", "w"), indent=1)
print("units", len(units), "words", len(words), "cards", len(CARDS), "dan", [(round(a, 1), round(b, 1), z) for a, b, z in DAN])
