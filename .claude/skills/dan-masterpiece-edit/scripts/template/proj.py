"""Project paths for the masterpiece pipeline. Every script imports this instead of hard-coding absolute paths.

Reads project.json from the folder this file sits in (the project's work folder). Missing keys fall back to DEFAULTS,
which are the Shanghai Wisdom values, so a work folder without project.json behaves exactly like the Shanghai run.
Relative paths in project.json are resolved against the work folder; "~" is expanded.

python:  import proj; proj.ffmpeg, proj.export_360, proj.path("music_dir", "MOONLIGHT.mp3"), proj.get("key")
shell:   eval "$(python3 proj.py --sh)"   -> PJ_FFMPEG, PJ_PYTHON, PJ_WORK, ... (one PJ_<KEY> per key, shell-quoted)
check:   python3 proj.py            prints every key and whether the path exists
"""
import json, os, shlex, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = "/Users/aktorking/Downloads/danmejia-engine"
HUB = "/Users/aktorking/Documents/DAN FREE MIND HUB"
_SH_RAW = HUB + "/CLAUDE EDIT RAW FILES/Shanghai Wisdom - Yuyuan Garden and The Bund"

DEFAULTS = {
    "name": "shanghai-wisdom",
    "work": ENGINE + "/edits/shanghai-wisdom/work",               # the work folder (scripts run with this as cwd)
    "raw_dir": _SH_RAW + "/RAW 360 insv",                         # folder of the .insv clips (NN_*.insv, first 2 chars = clip id)
    "export_360": _SH_RAW + "/FLOWSTATE 360 MP4/SHANGHAI WISDOM 360.mp4",   # one FlowState-stitched 2:1 equirect export of all clips, in clip order
    "ref8k_dir": "ref8k",                                          # 8 kHz mono copies of each clip, for align_export.py (Shanghai used a scratch folder)
    "music_dir": HUB + "/DAN SOUNDTRAX",
    "essentials_dir": HUB + "/DAN ESSENTIALS",                    # welcome intro + THANKS FOR WATCHING end screen
    "broll_dir": HUB + "/DAN BROLL (Drive)",                      # Dan's own B-roll (full_plan.own)
    "broll_manifest": ENGINE + "/edits/shanghai-wisdom/broll/manifest.json",   # stock B-roll for this project: [{key, file, fps, usable_window_s}]
    "sfx_root": HUB,                                               # lib/sfx_paths.json paths are relative to this
    "sfx_paths": "lib/sfx_paths.json",
    "fonts_dir": ENGINE + "/library/fonts",
    "tex_dir": ENGINE + "/edits/lumpi-river/mg/tex",               # sunset.png flash, ink/paper textures (hook, title)
    "mg2_tex_dir": ENGINE + "/edits/lumpi-river/mg/chaos/tex",     # textures copied into every mg2 HyperFrames beat
    "models_dir": ENGINE + "/library/models",                      # rnnoise-bd.rnnn
    "matte_models_dir": ENGINE + "/edits/lumpi-river/models",      # birefnet-portrait.onnx (hook cut-outs)
    "face_py_dir": ENGINE + "/vendor/ai-video-editor/plugins/ai-editor/skills/style-edit/scripts",   # face.py (YuNet)
    "cinematic_tools": "lib",                                      # matte_tools / mg_build / sfx_tame (copied from tools/cinematic)
    "ffmpeg": "/Users/aktorking/.local/bin/ffmpeg",
    "ffprobe": "/Users/aktorking/.local/bin/ffprobe",
    "python": "/Users/aktorking/.ai-video-editor/venv/bin/python",
    "deliver_dir": ENGINE + "/out/2026-11-15/pending/SHANGHAI-WISDOM",
    "deliver_title": "Everything Has a Checkout Date - Shanghai",
}
PATH_KEYS = [k for k in DEFAULTS if k not in ("name", "deliver_title")]

CONFIG_FILE = os.environ.get("PROJ_JSON") or os.path.join(HERE, "project.json")   # PROJ_JSON: check another project (doctor.py)
_cfg = json.load(open(CONFIG_FILE)) if os.path.exists(CONFIG_FILE) else {}
_base = os.path.dirname(os.path.abspath(CONFIG_FILE)) if _cfg else DEFAULTS["work"]   # relative paths: the folder project.json sits in


def _resolve(key, val):
    if key not in PATH_KEYS or not isinstance(val, str) or not val: return val
    val = os.path.expanduser(val)
    if os.path.isabs(val): return val
    p = os.path.normpath(os.path.join(_base, val))
    if key in ("sfx_paths", "cinematic_tools") and not os.path.exists(p):   # code that ships with the template: next to this file
        p = os.path.normpath(os.path.join(HERE, val))
    return p


VALUES = {k: _resolve(k, _cfg.get(k, v)) for k, v in DEFAULTS.items()}
if _cfg and "work" not in _cfg: VALUES["work"] = _base
for k, v in _cfg.items():
    if k not in VALUES: VALUES[k] = v                # extra project keys pass through
globals().update(VALUES)


def get(key, default=None): return VALUES.get(key, default)
def path(key, *parts): return os.path.join(VALUES[key], *parts)
def work_path(*parts): return os.path.join(VALUES["work"], *parts)


if __name__ == "__main__":
    if "--sh" in sys.argv:
        for k, v in VALUES.items():
            if isinstance(v, (str, int, float)): print(f"PJ_{k.upper()}={shlex.quote(str(v))}")
    elif "--json" in sys.argv:
        print(json.dumps(VALUES, indent=1))
    else:
        print("project.json:", CONFIG_FILE if _cfg else "(none - Shanghai defaults)")
        for k, v in VALUES.items():
            mark = "" if k not in PATH_KEYS else ("  ok" if os.path.exists(v) else "  MISSING")
            print(f"  {k:18s} {v}{mark}")
