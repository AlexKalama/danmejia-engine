"""Re-burn the word captions on finished Come to Awareness Shorts, one text size, pairs side by side. Picture, cards, CTA, outro and sound are the approved ones. BLUE: frame windows where the negative text is unreadable (mid-grey water) and becomes see-through blue. Usage: python shorts_recap.py s1 [s2 ...]"""
import re, subprocess, sys
from pathlib import Path
import shorts_build as M
FF = M.FF; FD = M.FD
BLUE_G = "hue=s=0,curves=all='0/0 0.35/0.22 0.7/0.72 1/1',colorlevels=romin=0.01:romax=0.36:gomin=0.06:gomax=0.62:bomin=0.36:bomax=1.0"
BLUE = dict(s3=(357, 614))     # cherry-blossom river shot: "collecting" ... "the time"
def recap(key):
    sp = M.SPEC[key]; runs, NF, ws = M.plan(sp); T = NF / M.FPS; segs = M.segments(runs, sp.get("over", ()))
    print(key, "units/cards", M.captions(key, runs, ws, segs), "frames", NF, flush=True)
    cta_t0 = None
    if sp.get("cta"):
        P = ["put", "it", "in", "your", "comments"]; nm = lambda x: re.sub(r"[^a-z']", "", x.lower())
        tp = next(ws[i]["start"] for i in range(len(ws) - 4) if [nm(ws[i + k]["text"]) for k in range(5)] == P)
        r0 = next(r for r in runs if r["s"] - 1e-6 <= tp < r["s"] + r["nf"] / M.FPS)
        cta_t0 = (r0["of"] + (tp - r0["s"]) * M.FPS) / M.FPS - 0.56
    pre = "[0:v]format=rgb24[v0];" if cta_t0 is None else "[0:v]format=rgb24[v1];[v1][2:v]overlay=0:0:format=auto:eof_action=pass,format=rgb24[v0];"
    if key in BLUE:
        A, B = BLUE[key]; neg = f"[v0]split=3[a][b][c];[b]negate[n1];[c]{BLUE_G}[n2];[n1][n2]overlay=0:0:format=auto:enable='between(n,{A},{B})',format=rgb24[n];"
    else: neg = "[v0]split[a][b];[b]negate[n];"
    fc = pre + neg + f"[1:v]ass=shorts/{key}_mask.ass:fontsdir={FD},format=gray[m];[n][m]alphamerge[t];[a][t]overlay=0:0:format=auto,format=yuv420p,ass=shorts/{key}_cards.ass:fontsdir={FD}[v]"
    extra = [] if cta_t0 is None else ["-itsoffset", f"{cta_t0:.3f}", "-i", "cta_vertical.mov"]
    M.sh(FF, "-v", "error", "-y", "-i", f"shorts/{key}_plain.mp4", "-f", "lavfi", "-i", f"color=c=black:s=1080x1920:r=30:d={T:.3f}", *extra, "-filter_complex_threads", 1, "-filter_complex", fc, "-map", "[v]",
         "-frames:v", NF, "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30", f"shorts/{key}r_cap.mp4")
    Path(f"shorts/{key}r_list.txt").write_text(f"file '{key}r_cap.mp4'\nfile 'outro_v.mp4'\n")
    M.sh(FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"shorts/{key}r_list.txt", "-c", "copy", f"shorts/{key}r_v.mp4")
    M.sh(FF, "-v", "error", "-y", "-i", f"shorts/{key}r_v.mp4", "-i", f"shorts/{key}_final.mp4", "-map", "0:v", "-map", "1:a", "-c", "copy", f"shorts/{key}r_final.mp4")
    print(key, "built", flush=True)
for k in sys.argv[1:]: recap(k)
