"""qa_generic.py <video.mp4> --format 9x16|16x9 [--lufs -15] [--lufs-tol 1.5] [--min-dur 60] [--max-dur 90] [--tail 4] [--extra a.json ...]
The QA every render bundle writes to out/qa.json (deploy/CONTRACTS.md). Picture, playback and loudness checks that apply to every Dan
piece; a recipe's own QA (Shorts qa2.json, book-doc qa_sync, caption lint) is merged in with --extra. Prints the JSON; "pass" is false
when any check fails or any --extra file says "pass": false (the VPS then sets the piece to qa_failed).
Defaults are the Shorts rules: 60-90 s total, H.264 level <= 4.2, 1-s video bitrate peak <= 15 Mb/s (finals are capped at 14M),
-15 LUFS +-1.5, true peak <= -1 dBTP, no black run > 0.5 s or freeze > 2 s outside the last --tail seconds (the outro / end screen)."""
import json, re, subprocess, sys
from fractions import Fraction

FF = "ffmpeg"; FP = "ffprobe"


def arg(k, d=None, typ=float):
    return typ(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d


def main():
    v = sys.argv[1]; fmt = arg("--format", "9x16", str); short = fmt == "9x16"
    lufs_t = arg("--lufs", -15.0 if short else -16.0); tol = arg("--lufs-tol", 1.5)
    dmin = arg("--min-dur", 60.0 if short else 0.0); dmax = arg("--max-dur", 90.0 if short else 1e9); tail = arg("--tail", 4.0 if short else 14.0)
    extra = sys.argv[sys.argv.index("--extra") + 1:] if "--extra" in sys.argv else []
    rep = {"checks": {}, "fail": []}; C = rep["checks"]

    def ok(name, cond, val):
        C[name] = {"ok": bool(cond), "value": val}
        if not cond: rep["fail"].append(name)

    pr = json.loads(subprocess.run([FP, "-v", "error", "-show_streams", "-show_format", "-of", "json", v], capture_output=True, text=True).stdout or "{}")
    vs = next((s for s in pr.get("streams", []) if s["codec_type"] == "video"), {}); au = next((s for s in pr.get("streams", []) if s["codec_type"] == "audio"), None)
    dur = float(pr.get("format", {}).get("duration", 0)); rate = vs.get("avg_frame_rate", "0/1"); fps = float(Fraction(rate)) if rate not in ("0/0", "") else 0
    W, H = vs.get("width", 0), vs.get("height", 0)
    ok("size", (W, H) == (1080, 1920) if short else (W, H) in ((3840, 2160), (1920, 1080)), f"{W}x{H}")
    ok("fps", abs(fps - 30) < .01, round(fps, 3))
    ok("codec", vs.get("codec_name") == "h264", vs.get("codec_name"))
    ok("audio", au is not None and au.get("sample_rate") == "48000", au and au.get("sample_rate"))
    ok("duration", dmin <= dur <= dmax, round(dur, 2))
    lvl = int(vs.get("level", 0) or 0)
    if short: ok("level", 0 < lvl <= 42, lvl)
    pk = subprocess.run([FP, "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time,size", "-of", "csv=p=0", v], capture_output=True, text=True).stdout
    per = {}
    for ln in pk.splitlines():
        p = ln.split(",")
        if len(p) >= 2 and p[0] not in ("", "N/A"): per[int(float(p[0]))] = per.get(int(float(p[0])), 0) + int(p[1])
    peak = max(per.values()) * 8 / 1e6 if per else 0
    if short: ok("bitrate_peak_mbps", peak <= 15.0, round(peak, 2))
    else: C["bitrate_peak_mbps"] = {"ok": True, "value": round(peak, 2)}
    st = subprocess.run([FF, "-hide_banner", "-nostats", "-i", v, "-vf", "blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2", "-af", "ebur128=peak=true",
                         "-f", "null", "-"], capture_output=True, text=True).stderr
    end = dur - tail
    black = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", st)]
    fz_s = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", st)]; fz_d = [float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", st)]
    bad_black = [(round(a, 2), round(b - a, 2)) for a, b in black if b - a > .5 and a < end and a > .1]
    bad_freeze = [(round(a, 2), round(d, 2)) for a, d in zip(fz_s, fz_d) if d > 2.0 and a < end]
    ok("black_runs", not bad_black, bad_black); ok("freezes", not bad_freeze, bad_freeze)
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", st); TP = re.findall(r"Peak:\s+(-?[\d.inf]+) dBFS", st)
    li = float(I[-1]) if I else -99.0; tp = float(TP[-1]) if TP and TP[-1] not in ("-inf", "inf") else -99.0
    ok("loudness_lufs", abs(li - lufs_t) <= tol, li); ok("true_peak_dbtp", tp <= -1.0, tp)
    for x in extra:
        try: e = json.load(open(x))
        except Exception as ex: rep["fail"].append(f"extra:{x}"); C[f"extra:{x}"] = {"ok": False, "value": str(ex)}; continue
        C[f"extra:{x.split('/')[-1]}"] = {"ok": e.get("pass", True) is not False, "value": e}
        if e.get("pass", True) is False: rep["fail"].append(f"extra:{x.split('/')[-1]}")
    rep["pass"] = not rep["fail"]; rep["duration_s"] = round(dur, 3)
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
