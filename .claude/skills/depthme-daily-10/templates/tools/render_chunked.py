"""render_chunked.py <template dir> <out.mp4> [fps]: low-disk fallback for `npx hyperframes render` (which refuses
under 1 GB free). Snapshots the composition 1 s of frames at a time, encodes each second, deletes the PNGs, joins
the chunks, then mixes every <audio id> of index.html (src, data-start, data-duration, data-volume) and muxes it.
Final encode: H.264 high, level 4.2, maxrate 14M (CONTRACTS). Use the real renderer whenever the disk allows."""
import glob, os, re, shutil, subprocess, sys, tempfile
d, out = sys.argv[1], os.path.abspath(sys.argv[2]); fps = int(sys.argv[3]) if len(sys.argv) > 3 else 30
html = open(os.path.join(d, "index.html")).read()
dur = float(re.search(r'data-composition-id="main"[^>]*data-duration="([\d.]+)"', html).group(1))
tmp = tempfile.mkdtemp(prefix="dmrender-", dir=os.path.dirname(out)); chunks = []
n = int(round(dur * fps)); step = int(os.environ.get("CHUNK_S", "2")) * fps
for c0 in range(0, n, step):
    ts = [i / fps for i in range(c0, min(n, c0 + step))]
    log = subprocess.run(["npx", "hyperframes", "snapshot", "--at", ",".join(f"{t:.4f}" for t in ts)], cwd=d, capture_output=True, text=True).stdout
    want = {round(t, 2) for t in ts}   # snapshot also returns the film's last frame: keep only the frames asked for
    pngs = sorted({p for p in re.findall(r"(/\S*frame-\d+-at-[\d.]+s\.png)", log) if round(float(re.search(r"-at-([\d.]+)s", p).group(1)), 2) in want},
                  key=lambda p: float(re.search(r"-at-([\d.]+)s", p).group(1)))
    assert len(pngs) == len(ts), f"expected {len(ts)} frames, got {len(pngs)}"
    cd = os.path.join(tmp, f"c{c0:06d}"); os.makedirs(cd)
    for i, p in enumerate(pngs): shutil.move(p, os.path.join(cd, f"{i:04d}.png"))
    shutil.rmtree(os.path.join(d, ".hyperframes"), ignore_errors=True)
    cm = os.path.join(tmp, f"c{c0:06d}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", os.path.join(cd, "%04d.png"), "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", cm], check=True)
    shutil.rmtree(cd); chunks.append(cm); print(f"{min(n, c0 + step) / fps:.1f}/{dur}s", flush=True)
lst = os.path.join(tmp, "list.txt"); open(lst, "w").write("".join(f"file '{c}'\n" for c in chunks))
silent = os.path.join(tmp, "v.mp4"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
A = []
for m in re.finditer(r"<audio\b([^>]*)>", html):
    at = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
    if "id" in at and "src" in at: A.append((os.path.join(d, at["src"]), float(at.get("data-start", 0)), float(at.get("data-volume", 1)), at.get("data-duration")))
args = ["ffmpeg", "-v", "error", "-y", "-i", silent]; fl = []
for i, (src, st, vol, du) in enumerate(A):
    args += ["-i", src]; trim = f"atrim=0:{du}," if du else ""
    fl.append(f"[{i + 1}:a]{trim}aformat=sample_rates=48000:channel_layouts=stereo,volume={vol},adelay={int(st * 1000)}|{int(st * 1000)}[a{i}]")
if A:
    fl.append("".join(f"[a{i}]" for i in range(len(A))) + f"amix=inputs={len(A)}:normalize=0:duration=longest,atrim=0:{dur},loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000[mix]")
    args += ["-filter_complex", ";".join(fl), "-map", "0:v", "-map", "[mix]", "-c:a", "aac", "-b:a", "192k"]
args += ["-c:v", "libx264", "-profile:v", "high", "-level", "4.2", "-crf", "18", "-maxrate", "14M", "-bufsize", "28M", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-t", str(dur), out]
subprocess.run(args, check=True); shutil.rmtree(tmp); print("->", out)
