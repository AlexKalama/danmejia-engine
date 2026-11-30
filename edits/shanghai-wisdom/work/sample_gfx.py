"""Captions (Public Sans Italic phrases, every word, spelling by meaning) + graphic overlays for the sample.
Out: sample/subs.ass, sample/gfx/*.png, sample/gfx.json (overlay timings in timeline seconds)."""
import json, re, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FPS = 30000 / 1001; W, H = 3840, 2160
FD = "/Users/aktorking/Downloads/danmejia-engine/library/fonts/"
ED = json.load(open("sample/edl.json")); segs = ED["segs"]
FIX = {"check how": "checkout"}                                   # Whisper "check how date" -> what he said
YELLOW = {"checkout", "date", "traveling", "life", "shanghai", "pudong", "skyline", "futuristic", "present"}
def tl(clip, t):
    for sg in segs:
        if sg["clip"] == clip and not sg.get("mute") and sg["a"] - 1e-3 <= t <= sg["b"] + 1e-3: return sg["t0"] + (t - sg["a"])
    return None
# ---- words: a fresh transcript of the finished cut voice, so captions match exactly what is heard
words = []
for w in json.load(open("sample/words_cut.json")):
    t = w[2].strip()
    if t.startswith("-") and words: words[-1]["w"] += t.lstrip("-") if not words[-1]["w"].lower().startswith("check") else t.lstrip("-"); words[-1]["e"] = w[1]; continue
    words.append(dict(w=t, s=w[0], e=w[1]))
SPELL = {"budong": "Pudong", "pudong": "Pudong", "changhai": "Shanghai", "chenghai": "Shanghai"}
for w in words:
    core = re.sub(r"[^a-z]", "", w["w"].lower())
    if core in SPELL: w["w"] = re.sub(r"[A-Za-z]+", SPELL[core], w["w"], count=1)
txt = " ".join(x["w"] for x in words)
for k, v in FIX.items(): txt = re.sub(k, v, txt, flags=re.I)
# re-split after fixes (keep timings by merging fixed pairs)
out = []; i = 0
while i < len(words):
    w = words[i]
    if i + 1 < len(words) and (w["w"] + " " + words[i + 1]["w"]).lower().strip(",.") in FIX:
        out.append(dict(w=FIX[(w["w"] + " " + words[i + 1]["w"]).lower().strip(",.")], s=w["s"], e=words[i + 1]["e"])); i += 2
    else: out.append(w); i += 1
words = out
# drop words cut from the edit by our splices that still leaked a midpoint (none expected), and fillers
words = [w for w in words if re.sub(r"[^a-z']", "", w["w"].lower()) not in {"uh", "um"}]
# ---- phrases: sentences (punctuation or a > .35 s pause), then balanced lines of <= 30 chars, preferring commas; no orphan words
sent = []; cur = []
for w in words:
    if cur and w["s"] - cur[-1]["e"] > .35: sent.append(cur); cur = []
    cur.append(w)
    if re.search(r"[.?!]$", w["w"]): sent.append(cur); cur = []
if cur: sent.append(cur)
def L(ws): return len(" ".join(x["w"] for x in ws))
def split(ws):
    if L(ws) <= 38 or len(ws) < 4: return [ws]
    best = None
    for i in range(2, len(ws) - 1):
        a, b = ws[:i], ws[i:]
        cost = abs(L(a) - L(b)) - (12 if a[-1]["w"].endswith(",") else 0) + (40 if L(a) > 40 or L(b) > 40 else 0) + (25 if len(a) < 2 or len(b) < 2 else 0)
        if best is None or cost < best[0]: best = (cost, i)
    i = best[1]; return split(ws[:i]) + split(ws[i:])
ph = [p for s_ in sent for p in split(s_)]
def clean(s): return s.replace("Pudong", "Pudong")
def ts(t): h = int(t // 3600); m = int(t % 3600 // 60); return f"{h}:{m:02d}:{t % 60:05.2f}"
HDR = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: S,Public Sans,47,&H00E6FBFF,&H00E6FBFF,&H00000000,&H64000000,0,-1,0,0,100,100,0.2,0,1,0,3,5,0,0,0,1", "", "[Events]",
       "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
ev = []
for k, p in enumerate(ph):
    s = p[0]["s"]; e = p[-1]["e"] + .12
    if k + 1 < len(ph): e = min(e, ph[k + 1][0]["s"] - .02)
    toks = []
    for w in p:
        t = w["w"].rstrip(",.?!") if w is p[-1] else w["w"]
        t = t.rstrip(",") if w is p[-1] else t
        core = re.sub(r"[^a-z]", "", t.lower())
        toks.append("{\\c&H00E3FF&}" + t + "{\\c&HE6FBFF&}" if core in YELLOW else t)
    line = " ".join(toks)
    if (k == 0 or re.search(r"[.?!]$", ph[k - 1][-1]["w"])) and line[:1].isalpha(): line = line[0].upper() + line[1:]
    ev.append(f"Dialogue: 0,{ts(s)},{ts(e)},S,,0,0,0,,{{\\an5\\pos(960,928)\\blur1.2\\alpha&HFF&\\t(0,90,\\blur0\\alpha&H00&)\\fad(0,80)}}{line}")
open("sample/subs.ass", "w").write("\n".join(HDR + ev) + "\n")
print("caption phrases", len(ev)); print("\n".join(e.split(",,")[-1].split("}", 1)[1] for e in ev))
# ---- overlays
os.makedirs("sample/gfx", exist_ok=True)
def font(name, size): return ImageFont.truetype(FD + name, size)
def archivo(size):
    f = ImageFont.truetype(FD + "Archivo.ttf", size); f.set_variation_by_axes([900, 125]); return f
def grain(img, amt=10, seed=1):
    a = np.array(img).astype(np.int16); rng = np.random.default_rng(seed); n = rng.normal(0, amt, a.shape[:2])[..., None]
    a[..., :3] = np.clip(a[..., :3] + n, 0, 255); return Image.fromarray(a.astype(np.uint8))
def text_block(lines, pad=40):
    """lines: [(text, font, fill, dy)] -> RGBA with soft shadow"""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for t, f, fill, xy in lines: d.text(xy, t, font=f, fill=fill)
    sh = img.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: v * .55)
    bb = img.getbbox(); patch = Image.new("L", (W, H), 0)
    if bb: ImageDraw.Draw(patch).rounded_rectangle([bb[0] - 90, bb[1] - 70, bb[2] + 110, bb[3] + 70], radius=80, fill=120)
    patch = patch.filter(ImageFilter.GaussianBlur(60))
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0)); base.putalpha(Image.fromarray(np.maximum(np.array(sh), np.array(patch))))
    base.alpha_composite(img); return base
Y = (255, 227, 0, 255); WH = (250, 246, 235, 255)
# 1. location stamp (top-left)
f1 = font("YUHelveticaBold.ttf", 118); f2 = font("BodoniHBoldItalic.ttf", 92)
text_block([("THE BUND", f1, WH, (180, 150)), ("last morning in Shanghai", f2, Y, (186, 290))]).save("sample/gfx/loc_bund.png")
# 2. name tag (lower-left, above captions)
f3 = font("YUHelveticaBold.ttf", 96); f4 = font("BodoniHBoldItalic.ttf", 76)
img = text_block([("DAN MEJIA", f3, WH, (180, 1380)), ("Shanghai, China", f4, Y, (186, 1498))])
d = ImageDraw.Draw(img); d.rectangle([150, 1388, 162, 1590], fill=Y); img.save("sample/gfx/name.png")
# 3. walking stamp
text_block([("WALKING TO PUDONG", font("YUHelveticaBold.ttf", 104), WH, (180, 150)), ("through the Bund", f2, Y, (186, 280))]).save("sample/gfx/loc_walk.png")
# 4. CHECKOUT DATE beat, left half (Dan eases to the right third): set-up line + giant word fitted to 1500 px, ink texture + glow
img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
X0 = 230; MAXW = 1500
fs = font("BodoniHBoldItalic.ttf", 138); d.text((X0 + 6, 640), "everything has a", font=fs, fill=WH)
def fit(t, maxw):
    sz = 400
    while True:
        f = archivo(sz); b = d.textbbox((0, 0), t, font=f)
        if b[2] - b[0] <= maxw or sz < 60: return f, b
        sz -= 6
fa, bb = fit("CHECKOUT", MAXW)
word = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dw = ImageDraw.Draw(word)
hgt = bb[3] - bb[1]
for t, y in (("CHECKOUT", 820), ("DATE", 820 + hgt + 60)):
    b = dw.textbbox((0, 0), t, font=fa); dw.text((X0 - b[0], y - b[1]), t, font=fa, fill=Y)
wa = np.array(word).astype(np.float32); rng = np.random.default_rng(7)
ink = np.clip(1 - (rng.random(wa.shape[:2]) < .03) * rng.random(wa.shape[:2]) * .85, 0, 1)
ink = np.array(Image.fromarray((ink * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))) / 255.
wa[..., 3] *= ink; word = Image.fromarray(wa.astype(np.uint8))
glow = word.split()[3].filter(ImageFilter.GaussianBlur(36)).point(lambda v: v * .4)
gl = Image.new("RGBA", (W, H), (255, 214, 0, 0)); gl.putalpha(glow)
sh = img.split()[3].filter(ImageFilter.GaussianBlur(12)).point(lambda v: v * .5); shl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); shl.putalpha(sh)
beat = Image.new("RGBA", (W, H), (0, 0, 0, 0)); beat.alpha_composite(gl); beat.alpha_composite(word); beat.alpha_composite(shl); beat.alpha_composite(img)
beat.save("sample/gfx/checkout.png")
# soft left-side gradient so the words read and Dan's face (right third) stays clear
g = np.zeros((H, W, 4), np.uint8); xs = np.arange(W) / W; al = np.clip((0.62 - xs) / 0.62, 0, 1) ** 1.4 * 175
g[..., 3] = al[None, :].astype(np.uint8); Image.fromarray(g).save("sample/gfx/dim.png")
# timings (timeline seconds)
def w_at(clip, t): return tl(clip, t)
G = dict(loc_bund=(0.35, 3.3), name=(round(segs[1]["t0"] + .25, 3), round(segs[1]["t0"] + 3.7, 3)),
         checkout=(round(w_at("05", 22.90), 3), round(w_at("05", 25.55), 3)),
         loc_walk=(round(segs[10]["t0"] + .3, 3), round(segs[10]["t0"] + 3.4, 3)))
json.dump(G, open("sample/gfx.json", "w"), indent=1); print(G)
