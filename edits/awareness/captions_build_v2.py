"""Body captions for the Come to Awareness meditation (Dan's newest guided-meditation format, PHAN 'LATEST VERSION'):
 - every spoken word, one at a time, huge heavy Metropolis lowercase, difference-blend ('negative') over the picture, 3-frame blur-in.
   Built as a white-on-black MASK video (libass); assemble.py turns the mask into the negative effect.
 - yellow Bodoni-H italic key cards ('Breathe in / Hold / Breathe out', mantra, key lines) with a solid dark extruded shadow.
All times are BODY time (cut.json). Output: words_mask.ass, cards.ass, key_windows.json."""
import json, re
c = json.load(open("cut.json")); W = c["words"]; DUR = c["dur"]; SP = c["spans"]
def to_body(src):
    for s in SP:
        if s["a"] - 1e-6 <= src <= s["b"] + 1e-6: return s["t0"] + src - s["a"]
    return min((s["t0"] + (0 if src < s["a"] else s["b"] - s["a"]) for s in SP), key=lambda x: abs(x - 0))
FIX = {"lab.": "lap.", "wonder,": "wander,", "striving.": "thriving.", "not": "now"}     # Whisper misheard (checked by sense)
words = []
for w in W:
    t = w["text"]
    if t in FIX: t = FIX[t]
    if t == "not" and 679 < w["src"] < 681: t = "now"
    words.append(dict(text=t, start=w["start"], end=w["end"], src=w["src"]))
# Dan on camera (src seconds): greeting, neck/posture, 'the nature of the mind', 'everything is subjective', smile, blessing+goodbye
DAN_SRC = [(17.8, 49.4), (85.0, 125.8), (313.1, 346.6), (566.5, 606.2), (776.5, 818.5), (878.5, 1e9)]
DAN = [(to_body(a), (DUR if b > 2000 else to_body(b))) for a, b in DAN_SRC]
def is_dan(t): return any(a - 0.05 <= t <= b + 0.05 for a, b in DAN)
def find(seq, after_src=0.0, nth=0):
    """index of the first word of `seq` (list of normalised words) at/after after_src"""
    n = lambda s: re.sub(r"[^a-z']", "", s.lower()); hits = []
    for i in range(len(words) - len(seq) + 1):
        if words[i]["src"] >= after_src and all(n(words[i + k]["text"]) == seq[k] for k in range(len(seq))): hits.append(i)
    return hits[nth]
# ---- key cards: (lines, start, end). Line = (text, kind); kind 'big' = BodoniH italic yellow, 'lead' = YU-Helvetica white lead-in
CARDS = []
def card(lines, a, b): CARDS.append(dict(lines=lines, a=round(a, 3), b=round(b, 3)))
def at(seq, after, off=0.0, nth=0): return words[find(seq, after, nth)]["start"] + off
# breath cycles
card([("Breathe in", "big")], at(["breathe", "through", "the", "nose"], 138) - 0.05, at(["hold", "it", "in"], 139) - 0.15)
card([("Hold", "big")], at(["hold", "it", "in"], 139) - 0.05, at(["and", "then", "just", "release"], 142) - 0.1)
card([("Breathe out", "big")], at(["release", "through"], 143) - 0.05, at(["let's", "do", "it", "again"], 145.5) - 0.2)
i = find(["let's", "do", "it", "again"], 147); t_again = words[i + 3]["end"]
card([("Breathe in", "big")], t_again + 0.5, at(["hold", "it"], 152) - 0.1)
card([("Hold", "big")], at(["hold", "it"], 152) - 0.05, at(["and", "sigh", "it", "out"], 154) - 0.1)
card([("Breathe out", "big")], at(["sigh", "it", "out"], 157) - 0.05, at(["let's", "start", "paying"], 160) - 0.2)
card([("Breathe in", "big")], at(["breathe", "through", "your", "nose"], 167) - 0.05, at(["hold", "it"], 169) - 0.1)
card([("Hold", "big")], at(["hold", "it"], 169) - 0.05, at(["and", "sigh", "it", "out"], 174) - 0.1)
card([("Breathe out", "big")], at(["sigh", "it", "out"], 175) - 0.05, at(["just", "let's", "start"], 180) - 0.2)
# blessing (kept: sacred, chant-like): two lines - YU-Helvetica lead-in on top, Bodoni-H word below; breath cues above are the only single-line Bodoni cards
def card2(lead, big, a, b): CARDS.append(dict(lines=[(lead, "lead"), (big, "big")], a=round(a, 3), b=round(b, 3)))
a = at(["may", "you", "be", "well"], 900) - 0.05; card2("may you be", "well", a, a + 3.0)
a = at(["may", "you", "be", "happy"], 903) - 0.05; card2("may you be", "happy", a, a + 3.0)
a = at(["may", "you", "be", "at", "peace"], 905) - 0.05; card2("may you be", "at peace", a, a + 3.4)
CARDS.sort(key=lambda x: x["a"])
for k in range(len(CARDS) - 1):                       # a card never overlaps the next
    CARDS[k]["b"] = min(CARDS[k]["b"], CARDS[k + 1]["a"] - 0.04)
# ---- ASS
def ts(t): h, r = divmod(max(t, 0), 3600); m, s = divmod(r, 60); return f"{int(h)}:{int(m):02d}:{s:05.2f}"
HDR = lambda styles: ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
 "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding", *styles, "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
card_windows = [(x["a"], x["b"]) for x in CARDS]
in_card = lambda t: any(a - 0.05 <= t <= b for a, b in card_windows)
ev = []
for i, w in enumerate(words):
    if in_card(w["start"]) or in_card(w["start"] + 0.2): continue
    t = w["text"].strip(); txt = re.sub(r"[.,?!]", "", t)
    if txt == "i": txt = "I"
    if not txt: continue
    a = w["start"]; nxt = words[i + 1]["start"] if i + 1 < len(words) else a + 1
    b = nxt if nxt - a < 0.9 else a + max(0.5, min(0.9, w["end"] - a + 0.25))
    b = max(b, a + 0.22)
    y = 640 if is_dan(a) else 585           # a little below centre so it never covers his face (Dan, 2026-11-06)
    ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},W,,0,0,0,,{{\\an5\\pos(960,{y})\\blur9\\alpha&HFF&\\fscx94\\fscy94\\t(0,100,\\blur0\\alpha&H00&\\fscx100\\fscy100)\\fad(0,70)}}{txt}")
open("words_mask.ass", "w").write("\n".join(HDR(["Style: W,Metropolis Extra Bold,150,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,-7,0,1,0,0,5,0,0,0,1"]) + ev) + "\n")
from PIL import ImageFont
_bh = ImageFont.truetype("test/fd/BodoniH Bold Italic.ttf", 200); _yu = ImageFont.truetype("test/fd/YU-Helvetica Bold.ttf", 200)
def bw(txt, size, tr=-0.09): return _bh.getlength(txt) / 200 * size + len(txt) * tr * size
cev = []
for cd in CARDS:
    a, b = cd["a"], cd["b"]; dan = is_dan(a); n = len(cd["lines"])
    if n == 1:
        txt = cd["lines"][0][0]; size = 150
        y = 700 if not dan else 800
        cev.append(f"Dialogue: 1,{ts(a)},{ts(b)},K,,0,0,0,,{{\\an5\\pos(960,{y})\\fs{size}\\blur8\\alpha&HFF&\\fscx92\\fscy92\\t(0,130,\\blur0\\alpha&H00&\\fscx100\\fscy100)\\fad(0,120)}}{txt}")
    else:   # YU-Helvetica lead-in line (white) over a Bodoni-H line (yellow): the approved Shorts pairing
        lead, big = cd["lines"][0][0], cd["lines"][1][0]
        size = 176
        while bw(big, size) > 1500 and size > 90: size -= 4
        y1 = 640 if not dan else 700; y2 = y1 + 128
        cev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Y,,0,0,0,,{{\\an5\\pos(960,{y1})\\blur8\\alpha&HFF&\\fscx94\\fscy94\\t(0,130,\\blur0\\alpha&H00&\\fscx100\\fscy100)\\fad(0,120)}}{lead[0].upper() + lead[1:]}")
        cev.append(f"Dialogue: 1,{ts(a + 0.10)},{ts(b)},K,,0,0,0,,{{\\an5\\pos(960,{y2})\\fs{size}\\blur8\\alpha&HFF&\\fscx92\\fscy92\\t(0,130,\\blur0\\alpha&H00&\\fscx100\\fscy100)\\fad(0,120)}}{big[0].upper() + big[1:]}")
open("cards.ass", "w").write("\n".join(HDR(["Style: K,BodoniH,150,&H0000FCFC&,&H0000FCFC&,&H00000000,&H00001C1C,0,1,0,0,100,100,-8,0,1,0,6,5,0,0,0,1", "Style: Y,YU-Helvetica,104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,-8,0,1,0,3,5,0,0,0,1"]) + cev) + "\n")
json.dump(dict(dan=DAN, cards=CARDS, nwords=len(ev)), open("key_windows.json", "w"), indent=1)
print("words", len(ev), "cards", len(CARDS), "dan windows", [(round(a, 1), round(b, 1)) for a, b in DAN], "dan total", round(sum(b - a for a, b in DAN)))
