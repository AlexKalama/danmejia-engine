"""Render every shot of shots.json to a 1920x1080 30 fps piece. Talk shots: bottom-anchored centred crop of the tone-mapped proxy (static = ffmpeg lanczos, slow zoom = cv2 sub-pixel warp).
B-roll shots: cover-crop stock (manifest) with framerate blending.  usage: render_body.py talk|broll|concat"""
import json, subprocess, sys, os
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
FF = "/Users/aktorking/.local/bin/ffmpeg"; FPS = 30
S = json.load(open("shots.json")); shots = S["shots"]; NF = S["nf"]
C = json.load(open("cut.json")); spans = C["spans"]
PW, PH = 2560, 1440; CX = 0.515; BOT = 0.99
# body frame -> proxy frame
pf = np.zeros(NF, dtype=np.int64)
for sp in spans:
    k0 = round(sp["t0"] * FPS)
    for j in range(sp["bf"] - sp["af"]):
        if k0 + j < NF: pf[k0 + j] = sp["af"] + j
def ranges(f0, f1):
    idx = pf[f0:f1]; out = []; a = idx[0]; p = idx[0]
    for v in idx[1:]:
        if v != p + 1: out.append((int(a), int(p) + 1)); a = v
        p = v
    out.append((int(a), int(p) + 1)); return out
def src_cmd(f0, f1):
    """ffmpeg input args + filter producing exactly f1-f0 frames of the proxy at body frames f0..f1 (label [v])"""
    rg = ranges(f0, f1); base = max(0, rg[0][0] - 30)
    fc = []
    for q, (a, b) in enumerate(rg): fc.append(f"[0:v]trim=start_frame={a-base}:end_frame={b-base},setpts=PTS-STARTPTS[t{q}]")
    fc.append("".join(f"[t{q}]" for q in range(len(rg))) + f"concat=n={len(rg)}:v=1:a=0[v]" if len(rg) > 1 else "[t0]null[v]")
    return ["-ss", f"{base / FPS:.5f}", "-i", "proxy.mp4"], ";".join(fc)
def window(z):
    w = PW / z; h = PH / z; x0 = min(max(CX * PW - w / 2, 0), PW - w); y0 = min(max(BOT * PH - h, 0), PH - h); return x0, y0, w, h
ENC = ["-an", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS)]
def talk_piece(s):
    n = s["f1"] - s["f0"]; out = f"pieces/p{s['i']:03d}.mp4"
    if Path(out).exists() and Path(out).stat().st_size > 1000: return out
    inp, fc = src_cmd(s["f0"], s["f1"])
    if abs(s["z0"] - s["z1"]) < 1e-3:
        x0, y0, w, h = window(s["z0"])
        fc2 = fc.replace("[v]", "[vv]") + f";[vv]crop={w:.2f}:{h:.2f}:{x0:.2f}:{y0:.2f},scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p[o]"
        subprocess.run([FF, "-v", "error", "-y", *inp, "-filter_complex", fc2, "-map", "[o]", "-frames:v", str(n), *ENC, out], check=True); return out
    import cv2
    rd = subprocess.Popen([FF, "-v", "error", *inp, "-filter_complex", fc, "-map", "[v]", "-frames:v", str(n), "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", str(FPS), "-i", "-", *ENC, out], stdin=subprocess.PIPE)
    sz = PW * PH * 3; k = 0
    while True:
        buf = rd.stdout.read(sz)
        if len(buf) < sz: break
        f = np.frombuffer(buf, dtype=np.uint8).reshape(PH, PW, 3)
        u = k / max(n - 1, 1); e = u * u * (3 - 2 * u); z = s["z0"] + (s["z1"] - s["z0"]) * e
        x0, y0, w, h = window(z); sc = 1920 / w
        M = np.array([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]], dtype=np.float32)
        wr.stdin.write(cv2.warpAffine(f, M, (1920, 1080), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).tobytes()); k += 1
    wr.stdin.close(); wr.wait(); rd.wait(); return out
OPT = {"s20_buddha": dict(zoom=1.2), "s27_phone": dict(reverse=True)}
def broll_piece(s, man):
    n = s["f1"] - s["f0"]; out = f"pieces/p{s['i']:03d}.mp4"
    if Path(out).exists() and Path(out).stat().st_size > 1000: return out
    m = man[s["key"]]; need = n / FPS; off = 0.3 if m["duration"] >= need + 0.8 else 0.0
    sx = m.get("subject_x", 0.5); fr_ = m.get("fps", 30.0)
    conv = f"fps={FPS}" if abs(fr_ - 30) < 0.1 or fr_ > 45 else f"framerate=fps={FPS}:interp_start=0:interp_end=255:scene=100"
    opt = OPT.get(s["key"], {})
    if opt.get("zoom"):    # crop in (keeps the top, drops the bottom edge)
        z = opt["zoom"]; sc = f"scale={round(1920 * z)}:-2:flags=lanczos,crop=1920:1080:'(iw-1920)/2':0"
    else: sc = f"scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080:'clip({sx:.3f}*iw-960,0,iw-1920)':'(ih-1080)/2'"
    if opt.get("reverse"):
        vf = f"{conv},{sc},setsar=1,trim=duration={need:.4f},setpts=PTS-STARTPTS,reverse,setpts=PTS-STARTPTS,format=yuv420p"
    else:
        vf = f"{conv},{sc},setsar=1,tpad=stop_mode=clone:stop_duration=2,format=yuv420p"
    subprocess.run([FF, "-v", "error", "-y", "-ss", f"{off}", "-i", m["file"], "-vf", vf, "-frames:v", str(n), *ENC, out], check=True); return out
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "talk":
        with ThreadPoolExecutor(3) as ex: list(ex.map(talk_piece, [s for s in shots if s["type"] == "talk"]))
        print("TALK-DONE")
    elif mode == "broll":
        man = {m["key"]: m for m in json.load(open("broll/manifest.json"))}
        with ThreadPoolExecutor(3) as ex: list(ex.map(lambda s: broll_piece(s, man), [s for s in shots if s["type"] == "broll"]))
        print("BROLL-DONE")
    else:
        outs = [f"pieces/p{s['i']:03d}.mp4" for s in shots]
        open("pieces/list.txt", "w").write("".join(f"file '{Path(o).name}'\n" for o in outs))
        subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "pieces/list.txt", "-c", "copy", "body_plain.mp4"], check=True)
        print("body_plain.mp4", NF / FPS, "s")
