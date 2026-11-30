"""bam.py n1 : the "bam, bam, bam" moment as a graphic hit -> work/bam.mp4 (frames f0..f1 of base.mp4, overlaid in asm).
Each BAM slams in on its syllable (Archivo Expanded Black, yellow / white ink print, glow, blur-to-sharp, scale 1.5 -> 1), the earlier ones
pile up around it, shrink and dim; every hit shakes the frame and flashes a soft yellow glow. All of it sits BEHIND Dan (BiRefNet cut-out)
in the sky above his head, inside the safe box, and clears on the camera switch."""
import importlib.util, json, math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT)
N = sys.argv[1]; FPS = 30; W, H = 1080, 1920
spec = importlib.util.spec_from_file_location("plan", f"{N}/plan.py"); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
BT = list(P.BAM_T)
sh = [s for s in P.SHOTS if s[0] <= BT[0] + 1e-6][-1]; nxt = [s for s in P.SHOTS if s[0] > BT[0]][0]
f0, f1 = round(sh[0] * FPS), round(nxt[0] * FPS); n = f1 - f0
FONTS = "/Users/aktorking/Downloads/danmejia-engine/library/fonts"
sub = os.path.abspath(f"{N}/work/bam_src.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{N}/work/base.mp4", "-vf", f"select='between(n,{f0},{f1 - 1})',setpts=N/30/TB", "-frames:v", str(n),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-pix_fmt", "yuv420p", sub], check=True)
os.chdir("/Users/aktorking/Downloads/danmejia-engine/edits/lumpi-river"); sys.path.insert(0, "/Users/aktorking/Downloads/danmejia-engine/tools/cinematic")
import matte_tools as MT
MT.W, MT.H = W, H
na = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", sub], capture_output=True, text=True).stdout)
sys.path.insert(0, ROOT); import mq as _mq
al = _mq.clean_alphas(MT, sub, na, f"monkqa_{N}_bam_{f0}_{f1}"); os.chdir(ROOT)
ALP = [np.clip(a, 0, 1).astype(np.float32) for a in al] + [np.clip(al[-1], 0, 1).astype(np.float32)] * (n - na)
tops = [int(np.argmax((a[:, 300:780] > .5).any(1))) for a in ALP if (a[:, 300:780] > .5).any()]
head = int(np.median(tops)) if tops else 600

def fa(s):
    f = ImageFont.truetype(f"{FONTS}/Archivo.ttf", s); f.set_variation_by_axes([900, 125]); return f
def stamp(size, col):
    f = fa(size); bb = f.getbbox("BAM"); w_, h_ = bb[2] - bb[0] + 40, bb[3] - bb[1] + 40
    im = Image.new("RGBA", (w_, h_), (0, 0, 0, 0)); ImageDraw.Draw(im).text((20 - bb[0], 20 - bb[1]), "BAM", font=f, fill=col + (255,))
    return np.asarray(im).astype(np.float32) / 255
ink = cv2.imread("/Users/aktorking/Downloads/danmejia-engine/edits/lumpi-river/mg/tex/ink.png", cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
# where each hit lands: a loose pile in the sky band (x 192-888, y 300 .. just behind the crown), centre one last and biggest
band_b = head + 40
spots = [(-.30, .22, -7), (.30, .30, 6), (-.22, .62, 4), (.26, .70, -5), (-.02, .10, -3), (.0, .48, 3), (.0, .80, 0)]
SIZE = [190, 192, 194, 196, 198, 200, 206]
COL = [(255, 227, 0)] * 8
ease = lambda u: 1 - (1 - min(max(u, 0), 1)) ** 3
def place(canvas, st, cx, cy, sc, rot, alpha, blur):
    h_, w_ = st.shape[:2]; M = cv2.getRotationMatrix2D((w_ / 2, h_ / 2), rot, sc); M[0, 2] += cx - w_ / 2; M[1, 2] += cy - h_ / 2
    s2 = cv2.warpAffine(st, M, (W, H))
    if blur > .5: s2 = cv2.GaussianBlur(s2, (0, 0), blur)
    a = s2[..., 3] * alpha * np.clip(.6 + .4 * cv2.resize(ink, (W, H)), 0, 1)
    canvas[:] = canvas * (1 - a[..., None]) + s2[..., :3][..., ::-1] * 255 * a[..., None]
    return cv2.GaussianBlur(s2[..., 3], (0, 0), 20) * alpha
ST = [stamp(SIZE[i], COL[i]) for i in range(len(BT))]
def pos(i):
    dx, fy, rot = spots[i % len(spots)]; return 540 + dx * 600, 330 + fy * (band_b - 330 - 60), rot
t_out = (f1 - f0) / FPS - .30
CY = int(min(head + 10, 640)) - 120            # BAM centre: in the sky, its bottom tucked just behind the crown
ROT = [-5, 4, -3, 5, -4, 3, 0]
vig_c = np.clip(1 - .55 * (((np.arange(W)[None, :] - 540) / (W * .75)) ** 2 + ((np.arange(H)[:, None] - H * .42) / (H * .7)) ** 2), .35, 1)[..., None]
vig_c = 1 - (1 - vig_c)
rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", sub, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264",
                        "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p", f"{N}/work/bam.mp4"], stdin=subprocess.PIPE)
last = None
for k in range(n):
    raw = rd.stdout.read(W * H * 3)
    if len(raw) == W * H * 3: last = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
    b = last; t = sh[0] + k / FPS; out = b.copy(); glow = np.zeros((H, W), np.float32)
    fade_all = 1 - ease((t - sh[0] - t_out) / .30)
    hits = [i for i, x in enumerate(BT) if t >= x - .03]
    # the world behind him darkens and cools for the hits (he stays as shot), like the opener
    look = ease((t - (BT[0] - .25)) / .25) * fade_all
    out = out * np.array([1.06, .98, .88], np.float32) ** look * (1 - .52 * look) * (vig_c * look + (1 - look))
    if hits:
        cur = hits[-1]; age = t - BT[cur]; u = ease(age / .14)
        # the previous hit blows outward and fades
        if cur > 0:
            pa = t - BT[cur]; po = max(0.0, 1 - pa / .14)
            if po > 0: glow = np.maximum(glow, place(out, ST[cur - 1], 540, CY, 1 + .45 * (1 - po), ROT[cur - 1], po * .8 * fade_all, 4 + 8 * (1 - po)))
        glow = np.maximum(glow, place(out, ST[cur], 540, CY, 1.6 - .6 * u, ROT[cur] * (1 + .8 * (1 - u)), min(1, .3 + age / .04) * fade_all, 12 * (1 - u)))
        fl = math.exp(-age / .12) * fade_all
        out = out * (1 - (.40 * glow)[..., None]) + np.array([0, 227, 255], np.float32) * (.40 * glow)[..., None]
        yy = np.exp(-(((np.arange(H) - CY) / 380.0) ** 2))[:, None, None]
        out = out + fl * 40 * yy * np.array([0, .9, 1.0], np.float32)
    a = ALP[k]; out = out * (1 - a[..., None]) + b * a[..., None]                      # Dan in front
    if hits:
        age = t - BT[hits[-1]]; amp = 14 * math.exp(-age / .09) * fade_all; z = 1 + .035 * math.exp(-age / .14) * fade_all
        dx_, dy_ = amp * math.sin(age * 90), amp * .6 * math.cos(age * 70)
        M = np.float32([[z, 0, (1 - z) * W / 2 + dx_], [0, z, (1 - z) * H * .4 + dy_]]); out = cv2.warpAffine(out, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    enc.stdin.write(np.clip(out + .5, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); rd.kill()
json.dump(dict(f0=f0, f1=f1, head=head), open(f"{N}/work/bam.json", "w"))
print(f"bam: frames {f0}-{f1}, {len(BT)} hits, head top {head}")
