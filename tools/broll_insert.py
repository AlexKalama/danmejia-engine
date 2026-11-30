"""Lay B-roll into a base video (9:16 Short or 16:9 long-form), picture only (the speaker's audio is untouched).

Usage: python3 tools/broll_insert.py <base.mp4> <spec.json> <out.mp4>
spec.json: list of shots, each
  {"src": "<path, absolute or relative to the project>", "start": 6.7, "end": 10.2, "mode": "full"|"card"|"dim",
   "src_in": 0.0, "focus_x": 0.5, "focus_y": 0.5, "grade": "cinematic"|"none"}
- full: fills the frame (a subject-aware crop: the crop window centres on focus_x/focus_y, so the subject is never
        cut out of a 9:16 crop of 16:9 footage), with a slow drift.
- card: Dan's rounded card on black (Shorts): 96 % wide, top 21 %, 1060 px tall, 48 px radius (TEXT_BLUEPRINT.md),
        same subject-aware crop. Use it when the shot would lose its subject full-screen.
- dim:  no src. Dan's list look: the base footage goes dark grayscale (brightness -0.30, saturation 0) with a 0.4 s ramp
        in and out; pair it with a "list" block in overlay_text.py.
Every B-roll shot gets a subtle cinematic grade (contrast 1.06, saturation 0.9, a gentle warm cast in the highlights)
and 0.15 s fades, plus a soft darkening of the bottom 38 % so the subtitle always reads.
"""
import json, subprocess, sys
from pathlib import Path
import sys as _sys, os as _os; _sys.path.append(_os.path.dirname(_os.path.abspath(__file__))); from venc import x264  # DAN_VENC encoder switch (tools/venc.py); unset = libx264, args unchanged

ROOT = Path(__file__).resolve().parents[1]
FF = str(Path.home() / ".local/bin/ffmpeg"); FP = str(Path.home() / ".local/bin/ffprobe")
FPS = 30
CARD = dict(x=22, y=403, w=1036, h=1060, r=48)
base, spec, out = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]

def wh(path):
    o = subprocess.run([FP, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout.strip().strip(",").split(",")
    return int(o[0]), int(o[1])

W, H = wh(base)
GRADE = "eq=contrast=1.06:saturation=0.9,colorbalance=rh=0.03:gh=0.01:bh=-0.03"

def crop_chain(iw, ih, tw, th, fx, fy, k, d, zoom=1.07):
    """Scale to cover tw x th (with margin), then crop a window centred on the subject, drifting slowly."""
    sc = max(tw * zoom / iw, th * zoom / ih)
    sw, sh = int(round(iw * sc / 2) * 2), int(round(ih * sc / 2) * 2)
    x0 = min(max(fx * sw - tw / 2, 0), sw - tw); y0 = min(max(fy * sh - th / 2, 0), sh - th)
    n = max(int(round(d * FPS)), 1)
    dx = (sw - tw) * 0.5 * 0.0 + (0.012 * tw) * (1 if k % 2 == 0 else -1)   # subtle drift, never off the subject
    dy = 0.01 * th
    xe = f"clip({x0:.1f}+({dx:.1f})*n/{n}, 0, {sw - tw})"; ye = f"clip({y0:.1f}-({dy:.1f})*n/{n}, 0, {sh - th})"
    return f"scale={sw}:{sh}:flags=lanczos,crop={tw}:{th}:'{xe}':'{ye}'"

inputs = ["-i", base]
chains, last, idx = [], "[0:v]", 1
for k, s in enumerate(spec):
    a, b = s["start"], s["end"]; d = b - a
    if s["mode"] == "dim":
        r = f"clip(min((t-{a})/0.4,({b}-t)/0.4),0,1)"
        chains.append(f"{last}eq=brightness='-0.30*{r}':saturation='1-{r}':eval=frame[v{k}]")
        last = f"[v{k}]"; continue
    src = Path(s["src"]); src = src if src.is_absolute() else ROOT / src
    iw, ih = wh(src)
    inputs += ["-ss", str(s.get("src_in", 0)), "-t", f"{d + 0.3:.3f}", "-i", str(src)]
    i = idx; idx += 1
    fx, fy = s.get("focus_x", 0.5), s.get("focus_y", 0.5)
    grade = "" if s.get("grade") == "none" else GRADE + ","
    fades = f"fade=t=in:st=0:d=0.15,fade=t=out:st={max(d - 0.15, 0):.3f}:d=0.15"
    shift = f"setpts=PTS-STARTPTS+{a}/TB"
    if s["mode"] == "full":
        v = (f"[{i}:v]fps={FPS},{crop_chain(iw, ih, W, H, fx, fy, k, d)},{grade}format=yuv420p,"
             f"geq=lum='p(X,Y)*(1-0.40*max(0,(Y-H*0.62)/(H*0.38)))':cb='p(X,Y)':cr='p(X,Y)',{fades},{shift}[b{k}]")
        chains += [v, f"{last}[b{k}]overlay=0:0:enable='between(t,{a},{b})'[v{k}]"]
    else:  # card
        c = CARD
        v = (f"[{i}:v]fps={FPS},{crop_chain(iw, ih, c['w'], c['h'], fx, fy, k, d, 1.05)},{grade}format=yuva420p,"
             f"geq=lum='p(X,Y)':cb='p(X,Y)':cr='p(X,Y)':"
             f"a='if(gt(abs(X-{c['w']}/2),{c['w']}/2-{c['r']})*gt(abs(Y-{c['h']}/2),{c['h']}/2-{c['r']}),"
             f"if(lte(hypot(abs(X-{c['w']}/2)-({c['w']}/2-{c['r']}),abs(Y-{c['h']}/2)-({c['h']}/2-{c['r']})),{c['r']}),255,0),255)',"
             f"fade=t=in:st=0:d=0.15:alpha=1,fade=t=out:st={max(d - 0.15, 0):.3f}:d=0.15:alpha=1,{shift}[c{k}]")
        chains += [v, f"color=c=black:s={W}x{H}:r={FPS}:d={d + 0.3:.3f},{shift}[k{k}]",
                   f"{last}[k{k}]overlay=0:0:enable='between(t,{a},{b})'[m{k}]",
                   f"[m{k}][c{k}]overlay={c['x']}:{c['y']}:enable='between(t,{a},{b})'[v{k}]"]
    last = f"[v{k}]"
cmd = [FF, "-v", "error", "-y", *inputs, "-filter_complex", ";".join(chains), "-map", last, "-map", "0:a",
       *x264("-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p"), "-c:a", "copy", out]
subprocess.run(cmd, check=True)
print("broll ->", out, f"({len(spec)} shots)")
