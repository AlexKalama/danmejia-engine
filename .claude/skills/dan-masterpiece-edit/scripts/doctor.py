"""Check that a masterpiece project can run: tools, Python packages, models, fonts, every project.json path, free disk.
usage: python3 doctor.py [path/to/project.json | work_folder]     (no argument: the template defaults = Shanghai paths)
Prints one OK / WARN / FIX line per check; exit code 1 when any FIX is left."""
import glob, json, os, re, shutil, subprocess, sys, importlib.util

SK = os.path.dirname(os.path.abspath(__file__)); TPL = os.path.join(SK, "template")
arg = sys.argv[1] if len(sys.argv) > 1 else None
if arg and os.path.isdir(arg): arg = os.path.join(arg, "project.json")
if arg:
    if not os.path.exists(arg): sys.exit(f"no project.json at {arg}")
    os.environ["PROJ_JSON"] = os.path.abspath(arg)
# the project's own proj.py when it has one (same resolution rules the scripts use), else the template's
pp = os.path.join(os.path.dirname(os.path.abspath(arg)), "proj.py") if arg else ""
spec = importlib.util.spec_from_file_location("proj", pp if os.path.exists(pp) else os.path.join(TPL, "proj.py"))
proj = importlib.util.module_from_spec(spec); spec.loader.exec_module(proj); V = proj.VALUES
WORK = V["work"]; SRC = WORK if os.path.exists(os.path.join(WORK, "full_audio.py")) else TPL     # scripts to scan for asset names
fails = []
def ok(m): print("OK   " + m)
def warn(m): print("WARN " + m)
def fix(m): print("FIX  " + m); fails.append(m)
def run(cmd, timeout=60):
    try: r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout); return r.returncode, r.stdout + r.stderr
    except Exception as e: return -1, str(e)

print(f"project.json: {proj.CONFIG_FILE if os.path.exists(proj.CONFIG_FILE) else '(none: Shanghai defaults)'}\nwork: {WORK}\n")

# ---------------------------------------------------------------- tools
for k in ("ffmpeg", "ffprobe"):
    rc, out = run([V[k], "-version"])
    (ok if rc == 0 else fix)(f"{k} {V[k]}" + (" " + out.split()[2] if rc == 0 else " does not run"))
rc, filt = run([V["ffmpeg"], "-hide_banner", "-filters"])
for f, why in (("arnndn", "clean.py RNNoise"), ("loudnorm", "voice + mix"), ("ass", "captions (libass)"), ("drawtext", "QA sheets"), ("alimiter", "mix"), ("afftdn", "clean.py")):
    (ok if re.search(rf"\s{f}\s", filt) else fix)(f"ffmpeg filter {f} ({why})")
rc, hw = run([V["ffmpeg"], "-hide_banner", "-hwaccels"])
(ok if "videotoolbox" in hw else fix)("ffmpeg -hwaccel videotoolbox (track.py, reframe.py decode the 5.7K export with it; macOS only)")
rc, out = run([V["python"], "--version"])
(ok if rc == 0 else fix)(f"python {V['python']} {out.strip() if rc == 0 else 'does not run'}")
code = ("import importlib\nfor m in ('numpy','cv2','faster_whisper','PIL','onnxruntime'):\n"
        "    try: x=importlib.import_module(m); print(m, getattr(x,'__version__','?'))\n    except Exception as e: print(m, 'MISSING', type(e).__name__)")
rc, out = run([V["python"], "-c", code], 120)
for line in out.strip().splitlines():
    if not line.split() or line.split()[0] not in ("numpy", "cv2", "faster_whisper", "PIL", "onnxruntime"): continue     # skip library warnings (objc ...)
    m = line.split()[0]; why = {"onnxruntime": "hook4 BiRefNet cut-outs", "faster_whisper": "all transcription"}.get(m, "")
    (fix if "MISSING" in line else ok)(f"python package {line}" + (f" ({why})" if why else ""))
if os.path.isdir(os.path.expanduser("~/.cache/huggingface/hub/models--Systran--faster-whisper-large-v3")): ok("Whisper large-v3 model cached")
else: warn("Whisper large-v3 not cached: the first tx2.py run downloads ~3 GB")
yn = os.path.expanduser(os.environ.get("AI_EDITOR_HOME", "~/.ai-video-editor") + "/models/yunet.onnx")
(ok if os.path.exists(yn) else fix)(f"YuNet face model {yn} (track.py via face.py)")
node, npx = shutil.which("node"), shutil.which("npx")
if not npx: fix("npx not on PATH (mg2_build.py and hook4.py render HyperFrames with `npx --yes hyperframes`); add ~/.local/bin or the node folder to PATH")
else:
    rc, out = run([npx, "--no-install", "hyperframes", "--version"], 120)
    (ok if rc == 0 else warn)(f"node {node}, hyperframes {out.strip().splitlines()[-1] if rc == 0 else 'not cached: npx --yes downloads it on first render (needs network)'}")
    rc, out = run([npx, "--no-install", "hyperframes", "doctor"], 120) if rc == 0 else (1, "")
    if rc == 0: ok("hyperframes doctor passed (headless Chrome for renders)")
    elif out: warn("hyperframes doctor: " + " | ".join(l.strip() for l in out.splitlines() if re.search(r"fail|missing|error|✗", l, re.I))[:300])

# ---------------------------------------------------------------- project paths
print()
for k in proj.PATH_KEYS:
    p = V[k]
    if k == "deliver_dir":
        par = p
        while par and not os.path.exists(par): par = os.path.dirname(par)
        (ok if os.access(par, os.W_OK) else fix)(f"{k} {p} ({'exists' if os.path.exists(p) else 'created on delivery'})"); continue
    if k in ("ref8k_dir",) and not os.path.exists(p): warn(f"{k} {p} missing (prep_audio.sh creates it)"); continue
    (ok if os.path.exists(p) else fix)(f"{k} {p}" + ("" if os.path.exists(p) else "  MISSING"))
raw = sorted(glob.glob(os.path.join(V["raw_dir"], "*.insv")))
if raw:
    badn = [os.path.basename(f) for f in raw if not re.match(r"^\d\d", os.path.basename(f))]
    (fix if badn else ok)(f"raw_dir holds {len(raw)} .insv" + (f"; not named NN_...: {badn[:3]}" if badn else ", all named NN_..."))
elif os.path.isdir(V["raw_dir"]): fix("raw_dir has no .insv files")
if os.path.exists(V["export_360"]):
    rc, out = run([V["ffprobe"], "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", V["export_360"]])
    try:
        w, h, r = out.strip().split(",")[:3]; w, h = int(w), int(h)
        ew = re.search(r"EW, EH = (\d+), (\d+)", open(os.path.join(SRC, "reframe.py")).read())
        same = ew and (int(ew.group(1)), int(ew.group(2))) == (w, h)
        (ok if w == 2 * h and same else fix)(f"export_360 {w}x{h} @ {r}" + ("" if w == 2 * h else " is not 2:1 equirect") + ("" if same else f"; reframe.py EW, EH = {ew.groups() if ew else '?'} must match"))
    except Exception: fix(f"export_360 unreadable by ffprobe: {out[:200]}")

# fonts, textures, models the scripts open by name
FONTS = ["Archivo.ttf", "BodoniHBoldItalic.ttf", "YUHelveticaBold.ttf", "Metropolis-ExtraBold.otf", "Metropolis-Medium.otf", "PublicSansItalic.otf", "BodoniModaVF.ttf", "Bodoni72BookItalic.ttf"]
miss = [f for f in FONTS if not os.path.exists(os.path.join(V["fonts_dir"], f))]
(fix if miss else ok)(f"fonts ({len(FONTS)}) in fonts_dir" + (f": missing {miss}" if miss else ""))
for key, names in (("tex_dir", ["sunset.png", "ink.png", "paper_k.jpg", "paper_y.jpg", "filmedge.png"]), ("mg2_tex_dir", ["ink.png", "paper_k.jpg", "paper_y.jpg"]),
                   ("models_dir", ["rnnoise-bd.rnnn"]), ("matte_models_dir", ["birefnet-portrait.onnx"]), ("face_py_dir", ["face.py"]),
                   ("cinematic_tools", ["matte_tools.py", "mg_build.py", "sfx_tame.py"])):
    miss = [n for n in names if not os.path.exists(os.path.join(V[key], n))]
    (fix if miss else ok)(f"{key}: {', '.join(names)}" + (f"  missing {miss}" if miss else ""))
if os.path.exists(V["sfx_paths"]):
    S = json.load(open(V["sfx_paths"])); miss = [k for k, v in S.items() if not os.path.exists(os.path.join(V["sfx_root"], v))]
    (fix if miss else ok)(f"SFX {len(S) - len(miss)}/{len(S)} found under sfx_root" + (f"; missing {miss[:4]}" if miss else ""))
src = open(os.path.join(SRC, "full_audio.py")).read()
tracks = sorted(set(t for t in re.findall(r'"([^"/]+\.(?:mp3|wav|m4a))"', src) if not t.startswith("_")))   # "_i.wav" etc. are temp files
miss = [t for t in tracks if not os.path.exists(os.path.join(V["music_dir"], t))]
(fix if miss else ok)(f"music named in full_audio.py ({len(tracks)}) in music_dir" + (f": missing {miss}" if miss else ""))
src = open(os.path.join(SRC, "full_assemble.py")).read()
ess = sorted(set(re.findall(r'ESS \+ "([^"]+)"', src)))
miss = [t for t in ess if not os.path.exists(os.path.join(V["essentials_dir"], t))]
(fix if miss else ok)(f"welcome / end clips {ess}" + (f": missing {miss}" if miss else ""))
if os.path.exists(V["broll_manifest"]):
    M = json.load(open(V["broll_manifest"])); miss = [m.get("key") for m in M if not os.path.exists(m.get("file", ""))]
    (fix if miss else ok)(f"broll_manifest: {len(M) - len(miss)}/{len(M)} files present" + (f"; missing {miss[:5]}" if miss else ""))
for f in ("mesh_bg.png", "card_mask.png"):
    p = os.path.join(WORK, "full", "mg2", f)
    if not os.path.exists(p): warn(f"{p} missing (only 'card' cutaways need it; copy from scripts/template/assets)")

# ---------------------------------------------------------------- disk
d = WORK
while d and not os.path.exists(d): d = os.path.dirname(d)
free = shutil.disk_usage(d).free / 1e9
(ok if free >= 40 else fix)(f"free disk {free:.0f} GB on the work volume (a full 4K run used ~38 GB in Shanghai; need >= 40)")

print(f"\n{'ALL OK' if not fails else str(len(fails)) + ' to fix'}")
sys.exit(1 if fails else 0)
