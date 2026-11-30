"""Intro montage v3: Dan's own text position and fonts (YU-Helvetica white + Bodoni-H yellow, centred lower-middle), every spoken word animated, giant print-texture word BEHIND the speaker,
real screen time for both monks from the 4K raw, sunset-flash transitions, flare build into the welcome clip."""
import json, os, re, subprocess, sys
import numpy as np, cv2
import sys as _sys, os as _os; _sys.path.append(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))); from venc import x264  # DAN_VENC encoder switch (tools/venc.py); unset = libx264, args unchanged
FF = "/Users/aktorking/.local/bin/ffmpeg"; RAW = "/Users/aktorking/Documents/DAN FREE MIND HUB/CLAUDE EDIT RAW FILES/IMG_5375 ✅.MOV"
P = json.load(open("hook_plan.json")); S = P["S"]; d_ = json.load(open("raw_transcript.json")); RW = [w for s in d_["segments"] for w in s["words"]]
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower())
PLAN = {"h1": dict(view="dan", units=[("I close my eyes,", ""), ("the only thing I see is", "")], giant="CHAOS"), "h2": dict(view="two", units=[("the mind or meditation", ""), ("first reveals", "chaos"), ("in order to", "dissolve it.")], giant=None), "h3": dict(view="lp", units=[("whatever drug out there,", ""), ("whatever other experience out there,", ""), ("it does not", "")], giant="COMPARE")}
spec = []; FX = {}
for s in S:
    a_raw = s["a"] + 1036; b_raw = s["b"] + 1036; ws = [w for w in RW if a_raw - .02 <= w["s"] < b_raw]; i = 0; units = []; pl = PLAN[s["id"]]; dur = round((s["b"] - s["a"]) * 30) / 30
    tt = lambda w: round(max(.03, w["s"] - a_raw - .04), 3)
    for line, emph in pl["units"]:
        L, E = [], []
        for t in line.split():
            assert norm(ws[i]["w"]) == norm(t), (s["id"], t, ws[i]["w"]); L.append(dict(t=t[0].upper() + t[1:] if not L else t, at=tt(ws[i]))); i += 1
        for t in emph.split():
            assert norm(ws[i]["w"]) == norm(t), (s["id"], t, ws[i]["w"]); E.append(dict(t=(t[0].upper() + t[1:]).rstrip("."), at=tt(ws[i]))); i += 1
        units.append(dict(line=L, emph=E))
    gat = None
    if pl["giant"]:
        assert norm(ws[i]["w"]) == norm(pl["giant"]), (ws[i]["w"]); gat = tt(ws[i]); spec.append(dict(id=s["id"] + "b", type="hookback", dur=dur, word=pl["giant"], at=gat))
    spec.append(dict(id=s["id"] + "f", type="hookfront", dur=dur, units=units)); FX[s["id"]] = dict(giant=gat, t0=s["t0"], dur=dur, units=[(u["line"] or u["emph"])[0]["at"] for u in units], emph=[e["at"] for u in units for e in u["emph"][:1]])
json.dump(spec, open("mg/spec_hook3.json", "w"), indent=0); json.dump(FX, open("hook_fx.json", "w"))
if "spec" in sys.argv: print("spec ok"); sys.exit()
import matte_tools as MT
W = "mix2"; WF = 3840; HF = 2160
sun = cv2.imread("mg/tex/sunset.png").astype(np.float32) if os.path.exists("mg/tex/sunset.png") else None
if sun is None:
    yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32); r = np.hypot((xx - 960) / 1100, (yy - 430) / 760); c = np.clip(1 - r, 0, 1)
    b = 20 + 150 * c ** 2.4; g = 60 + 190 * c ** 1.1; rr = 225 + 30 * c ** .6; band = np.exp(-((yy - 430) / 46) ** 2) * np.clip(1.05 - np.abs(xx - 960) / 1300, 0, 1) * 150
    sun = np.dstack([b + band * .6, g + band * .85, rr + band]).clip(0, 255).astype(np.float32); cv2.imwrite("mg/tex/sunset.png", sun.astype(np.uint8))
def screen(img, a): return 255 - (255 - img) * (255 - sun * a) / 255
FILM = "noise=alls=6:allf=t,vignette=PI/6"
KW, HW = MT.KILL_WIDE, MT.HEADS_WIDE
def to_full(x, y): return ((133 + x * 1.235) / 2560 * WF, (92.6 + y * 1.235) / 1440 * HF)
parts = []
for k, s in enumerate(S):
    n = round((s["b"] - s["a"]) * 30); a_raw = s["a"] + 1036; view = PLAN[s["id"]]["view"]; tmp = f"{W}/{s['id']}_4k.mp4"; base = f"{W}/{s['id']}_base.mp4"
    subprocess.run([FF, "-v", "error", "-y", "-ss", f"{a_raw:.4f}", "-t", f"{n/30+.2:.3f}", "-i", RAW, "-map", "0:v:0", "-vf", "fps=30,zscale=t=linear:npl=600,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,hue=h=8:s=0.88,eq=gamma=0.98", "-frames:v", str(n), "-an", *x264("-c:v", "libx264", "-crf", "13", "-preset", "veryfast", "-pix_fmt", "yuv420p"), tmp], check=True)
    def win(i):
        u = i / max(n - 1, 1); e = u * u * (3 - 2 * u)
        if view == "two": z = 1.12 + .1 * e; w = WF / z; h = HF / z; x0 = .515 * WF - w / 2; y0 = .99 * HF - h
        elif view == "dan": z = 1.82 + .13 * e; w = WF / z; h = HF / z; x0 = .337 * WF - .42 * w; y0 = .503 * HF - .37 * h
        else: z = 1.82 + .13 * e; w = WF / z; h = HF / z; x0 = .69 * WF - .58 * w; y0 = .51 * HF - .37 * h
        return min(max(x0, 0), WF - w), min(max(y0, 0), HF - h), w, h
    rd = subprocess.Popen([FF, "-v", "error", "-i", tmp, "-frames:v", str(n), "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", "30", "-i", "-", "-an", *x264("-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-pix_fmt", "yuv420p"), base], stdin=subprocess.PIPE); i = 0; last = None
    while i < n:
        b = rd.stdout.read(WF * HF * 3)
        if len(b) == WF * HF * 3: last = np.frombuffer(b, np.uint8).reshape(HF, WF, 3)
        x0, y0, w, h = win(i); sc = 1920 / w
        wr.stdin.write(cv2.warpAffine(last, np.array([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]], np.float32), (1920, 1080), flags=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC).tobytes()); i += 1
    wr.stdin.close(); wr.wait(); rd.kill()
    def map_rects(R):
        def f(i):
            x0, y0, w, h = win(i); out = []
            for a, b_, c, d in R:
                ax, ay = to_full(a, b_); cx, cy = to_full(c, d); sc = 1920 / w; out.append((int((ax - x0) * sc), int((ay - y0) * sc), int((cx - x0) * sc), int((cy - y0) * sc)))
            return out
        return f
    gi = PLAN[s["id"]]["giant"]; al = None
    if gi:
        gat = FX[s["id"]]["giant"]; al = MT.biref_alphas(base, n, max(0, round((gat - .3) * 30)), step=3, region=None)
    last_seg = k == len(S) - 1
    def post(i, img):
        a = 0.0
        if k > 0 and i < 5: a = [1, .72, .45, .22, .08][i]
        rem = n - 1 - i
        if not last_seg and rem < 3: a = max(a, [1, .7, .3][rem])
        if last_seg and rem < 33: a = max(a, ((32 - rem) / 32) ** 2.6)
        return screen(img, a) if a > 0 else img
    out = f"{W}/hook_{s['id']}.mp4"
    MT.composite(base, out, n, back=f"mg/{s['id']}b.mov" if gi else None, front=f"mg/{s['id']}f.mov", alphas=al, post=post, vf=FILM, enc=(*x264("-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-pix_fmt", "yuv420p"),))
    os.remove(tmp); parts.append(out); print(s["id"], "ok", flush=True)
open(f"{W}/hook_list.txt", "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in parts))
subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{W}/hook_list.txt", "-c", "copy", f"{W}/hook.mp4"], check=True); print("HOOK3-DONE")
