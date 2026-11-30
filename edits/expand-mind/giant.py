"""giant.py nN : the cinematic opener over the first shot of base.mp4 -> work/giant.mp4 (overlaid in asm).
Dan 2026-11-22: the opener says EXACTLY his words, each landing on its own spoken onset.
plan.GIANT = dict(kicker="my monk life was", lines=["extremely", "hard."], end=3.55)
  kicker : small YU-Helvetica white words, typed on word by word as he says them
  lines  : the giant Archivo Expanded Black lines (yellow ink, glow, white-to-yellow wipe), each slams in on its own word; last line biggest
The world behind him darkens and cools (BiRefNet cut-out keeps him as shot), a light streak crosses behind him on the first slam,
the frame punches in on each slam; everything clears by `end` (before the first camera switch)."""
import importlib.util, json, math, os, re, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT)
N = sys.argv[1]; FPS = 30; W, H = 1080, 1920; CX = 540; SAFE_W = 680
spec = importlib.util.spec_from_file_location("plan", f"{N}/plan.py"); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
G = P.GIANT; t_end = G["end"]
k1 = round(P.SHOTS[1][0] * FPS)
FONTS = "/Users/aktorking/Downloads/danmejia-engine/library/fonts"
n_ = lambda w: re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))

# ---- word times from the Short's own caption words (voice-onset snapped)
WO = json.load(open(f"{N}/words_out.json"))
def find_seq(words, start=0):
    toks = [n_(x) for x in words]
    for i in range(start, len(WO) - len(toks) + 1):
        if all(n_(WO[i + j]["w"]) == toks[j] for j in range(len(toks))): return i
    raise SystemExit(f"opener words not found: {words}")
kw = G["kicker"].split() if G.get("kicker") else []
i0 = find_seq(kw + G["lines"][0].split())
KT = [(kw[j].upper(), WO[i0 + j]["s"]) for j in range(len(kw))]
j = i0 + len(kw); LT = []
for ln in G["lines"]:
    LT.append((ln.upper(), WO[j]["s"])); j += len(ln.split())
if G.get("t"):                                                   # measured onsets (energy + splice test) override Whisper's word times
    tt = list(G["t"]); assert len(tt) == len(KT) + len(LT), "GIANT t needs one time per kicker word and per line"
    KT = [(w, tt[i]) for i, (w, _) in enumerate(KT)]; LT = [(w, tt[len(KT) + i]) for i, (w, _) in enumerate(LT)]
print("opener timing:", KT, LT)

base = f"{N}/work/base.mp4"; sub = os.path.abspath(f"{N}/work/giant_src.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", base, "-frames:v", str(k1), "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-pix_fmt", "yuv420p", sub], check=True)
os.chdir("/Users/aktorking/Downloads/danmejia-engine/edits/lumpi-river"); sys.path.insert(0, "/Users/aktorking/Downloads/danmejia-engine/tools/cinematic")
import matte_tools as MT
MT.W, MT.H = W, H
sys.path.insert(0, ROOT); import mq as _mq
al = _mq.clean_alphas(MT, sub, k1, f"expmind_{N}_giant_{k1}"); os.chdir(ROOT)
ALP = [np.clip(a, 0, 1).astype(np.float32) if a is not None else np.zeros((H, W), np.float32) for a in al]
tops = [int(np.argmax((a[:, 300:780] > .5).any(1))) for a in ALP[int(.3 * FPS):] if (a[:, 300:780] > .5).any()]
head = int(np.median(tops)) if tops else 600

# ---- layout: kicker row on top, giant lines under it, the block's bottom just tucked behind his crown
def fa(s):
    f = ImageFont.truetype(f"{FONTS}/Archivo.ttf", s); f.set_variation_by_axes([900, 125]); return f
fk = ImageFont.truetype(f"{FONTS}/YUHelveticaBold.ttf", 54)
lines = [l for l, _ in LT]; sizes = []
for i, l in enumerate(lines):
    s0 = fa(100).getlength(l); cap = SAFE_W if i < len(lines) - 1 else min(SAFE_W, 640)
    sizes.append(min(int(100 * cap / s0), 260))
# kicker rows (wrap at the safe width)
krow = [[]]
if KT:
    sp_ = fk.getlength(" ")
    for w, t in KT:
        cur = krow[-1]; wid = sum(fk.getlength(x) for x, _ in cur) + sp_ * len(cur) + fk.getlength(w)
        if cur and wid > 760: krow.append([(w, t)])
        else: cur.append((w, t))
bottom = head + 40; gap = 16; kick_h = (54 + 12) * len(krow) + 14 if KT else 0
caps = [fa(fs).getbbox(l) for l, fs in zip(lines, sizes)]
total = sum(c[3] - c[1] for c in caps) + gap * (len(lines) - 1)
if bottom - total - kick_h < 296:
    k_ = (bottom - kick_h - 296) / total; sizes = [int(x * k_) for x in sizes]; caps = [fa(fs).getbbox(l) for l, fs in zip(lines, sizes)]
    total = sum(c[3] - c[1] for c in caps) + gap * (len(lines) - 1)
top_w = bottom - total
LINE = []
y = top_w
for l, fs, c in zip(lines, sizes, caps):
    f_ = fa(fs); lw = f_.getlength(l); h_ = c[3] - c[1]
    def img(col, l=l, f_=f_, lw=lw, y=y, c=c):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(im).text((CX - lw / 2, y - c[1]), l, font=f_, fill=col + (255,))
        return np.asarray(im).astype(np.float32) / 255
    wy = img((255, 227, 0)); LINE.append(dict(wy=wy, ww=img((255, 255, 255)), gl=cv2.GaussianBlur(wy[..., 3], (0, 0), 22), top=y, bot=y + h_, cy=y + h_ / 2))
    y += h_ + gap
KW = []
if KT:
    sp = fk.getlength(" "); ky = top_w - kick_h
    for row in krow:
        ws = [fk.getlength(w) for w, _ in row]; x = CX - (sum(ws) + sp * (len(ws) - 1)) / 2
        for (w, t), w_ in zip(row, ws):
            im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(im).text((x, ky), w, font=fk, fill=(255, 255, 255, 255)); x += w_ + sp
            a = np.asarray(im).astype(np.float32) / 255; KW.append(dict(img=a, sh=cv2.GaussianBlur(a[..., 3], (0, 0), 9), t=t))
        ky += 54 + 12
ink = cv2.resize(cv2.imread("/Users/aktorking/Downloads/danmejia-engine/edits/lumpi-river/mg/tex/ink.png", cv2.IMREAD_GRAYSCALE), (W, H)).astype(np.float32) / 255
inkm = np.clip(.55 + .45 * ink, 0, 1)
ys_ = np.arange(H, dtype=np.float32)[:, None]; xs_ = np.arange(W, dtype=np.float32)[None, :]
vig = np.clip(1 - .55 * (((xs_ - CX) / (W * .75)) ** 2 + ((ys_ - H * .42) / (H * .7)) ** 2), .35, 1)[..., None]
ease = lambda u: 1 - (1 - min(max(u, 0), 1)) ** 3
t_first = KT[0][1] if KT else LT[0][1]

rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", sub, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264",
                        "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p", f"{N}/work/giant.mp4"], stdin=subprocess.PIPE)
last = None
for k in range(k1):
    raw = rd.stdout.read(W * H * 3)
    if len(raw) == W * H * 3: last = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
    b = last; t = k / FPS; a = ALP[min(k, len(ALP) - 1)]
    out_ = 1 - ease((t - (t_end - .30)) / .30)
    live = ease((t - (t_first - .45)) / .35) * out_
    bg = b * np.array([1.06, .98, .88], np.float32) ** live * (1 - .50 * live) * (vig * live + (1 - live))
    u = (t - (LT[0][1] - .30)) / .55
    if 0 <= u <= 1:
        sx = -300 + u * (W + 600); st = np.exp(-((ys_ - LINE[0]["cy"]) / 7) ** 2) * np.exp(-((xs_ - sx) / 260) ** 2) * math.sin(u * math.pi)
        bg = bg + (st * 255 * .9)[..., None] * np.array([.55, .93, 1.0], np.float32)
    out = bg
    for kwd in KW:
        kt = ease((t - kwd["t"] + .03) / .18) * out_
        if kt <= 0: continue
        dy = int(16 * (1 - kt)); ki = np.roll(kwd["img"], dy, 0); ks = np.roll(kwd["sh"], dy, 0)
        if kt < .95: ki = cv2.GaussianBlur(ki, (0, 0), 6 * (1 - kt) + .01)
        out = out * (1 - (.55 * ks * kt)[..., None]); out = out * (1 - (ki[..., 3] * kt)[..., None]) + ki[..., :3][..., ::-1] * 255 * (ki[..., 3] * kt)[..., None]
    zmax = 0.0
    for L, (_, tl) in zip(LINE, LT):
        tw = t - tl + .04
        if tw <= 0: continue
        uu = min(1.0, tw / .30); sc = 1.35 - .35 * (1 - (1 - uu) ** 3); blur = 12 * (1 - uu) + 14 * (1 - out_)
        fade = min(1.0, tw / .10) * out_
        wp = min(1.0, max(0.0, (tw - .06) / .34)); edge = L["bot"] - wp * (L["bot"] - L["top"] + 30)
        M = np.float32([[sc, 0, (1 - sc) * CX], [0, sc, (1 - sc) * L["cy"]]])
        wy = cv2.warpAffine(L["wy"], M, (W, H)); ww = cv2.warpAffine(L["ww"], M, (W, H)); gl = cv2.warpAffine(L["gl"], M, (W, H))
        if blur > .5: wy = cv2.GaussianBlur(wy, (0, 0), blur); ww = cv2.GaussianBlur(ww, (0, 0), blur)
        mix = np.clip((ys_ - edge) / 18 + .5, 0, 1)[..., None]; col = wy[..., :3] * mix + ww[..., :3] * (1 - mix)
        aw = np.maximum(wy[..., 3], ww[..., 3]) * inkm * fade
        out = out * (1 - (.38 * gl * fade)[..., None]) + np.array([0, 227, 255], np.float32) * (.38 * gl * fade)[..., None]
        out = out * (1 - aw[..., None]) + col[..., ::-1] * 255 * aw[..., None]
        zmax = max(zmax, .05 * math.exp(-tw / .35))
    out = out * (1 - a[..., None]) + b * a[..., None]
    held = .03 * ease((t - LT[0][1]) / .3) if t > LT[0][1] else 0.0
    z = 1 + (held + zmax) * out_
    if z > 1.0005:
        Mz = np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H * .4]]); out = cv2.warpAffine(out, Mz, (W, H), borderMode=cv2.BORDER_REFLECT)
    enc.stdin.write(np.clip(out + .5, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); rd.kill()
json.dump(dict(k1=k1, head=head, sizes=sizes, kicker=KT, lines=LT), open(f"{N}/work/giant.json", "w"))
print(f"giant: {k1} frames, lines {lines} {sizes}px, head top {head}")
