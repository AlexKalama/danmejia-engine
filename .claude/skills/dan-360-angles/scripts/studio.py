"""Angle Studio: a content factory for 360 footage. Every project (one passage of one video) can be edited in up to
100 ways (recipes.py: pace x camera x cut); each way is a version with its own plan, picks, draft and HQ cut.
Previews are content-hashed, so versions that share a shot share the file.

  python3 studio.py serve   --root out/angle-lab [--port 8360]      the Studio (sidebar of projects and versions)
  python3 studio.py make    --lab out/angle-lab/<project> --recipes calm-reveal-full,lively-dynamic-best30 [--aspect 9:16] [--render]
  python3 studio.py make    --lab ... --recipes all                  all 100 plans (instant; previews render on demand)
  python3 studio.py recipes                                          the catalog

A project folder is what `angle_lab.py init` writes (context.json with work, segments, story, pois; sphere/).
Layout:  <lab>/prev/<hash>.mp4|.jpg (shared previews)   <lab>/hq/<hash>_<W>.mp4   <lab>/versions/<vid>/{plan,choices}.json, cut_draft.mp4, cut_hq.mp4
"""
import argparse, collections, hashlib, importlib.util, json, os, shutil, subprocess, sys, threading, time, traceback
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import angles as A  # noqa: E402
import recipes as RC  # noqa: E402
from angle_lab import FPS, PREV, split_beats, cues, poi_for, ff, venc_args, load, save  # noqa: E402

MOVES = {"PULL", "PUSH", "SWING", "LOOK", "WHIP", "PLANET", "REVERSE", "HERO", "THIRDS", "AHEAD"}
NEEDS_POI = {"SWING", "LOOK", "WHIP", "THIRDS"}
HQ_SIZE = {"16:9": (1920, 1080), "9:16": (1080, 1920)}


# ------------------------------------------------------------------ project context (one reframe module per work folder)
_REFRAME, _CTX = {}, {}


def load_reframe(work):
    work = Path(work).resolve()
    if work in _REFRAME:
        return _REFRAME[work]
    name = "reframe_" + hashlib.md5(str(work).encode()).hexdigest()[:8]
    sys.modules.pop("proj", None)                       # each project's reframe imports its own proj.py
    sys.path.insert(0, str(work)); cwd = os.getcwd(); os.chdir(work)
    try:
        spec = importlib.util.spec_from_file_location(name, work / "reframe.py")
        m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m)
    finally:
        os.chdir(cwd); sys.path.remove(str(work))
    _REFRAME[work] = m
    return m


class Ctx:
    def __init__(self, lab):
        self.lab = Path(lab).resolve(); self.C = load(self.lab / "context.json")
        self.work = Path(self.C["work"]); self.R = load_reframe(self.work)
        self.words = {}

    def dan_yaw(self, clip, t):
        import numpy as np
        tg, Y, P, FW = self.R.camera_path(clip)
        return float(A.wrap(Y[int(np.clip(round((t + 1) / 0.01), 0, len(tg) - 1))]))

    def export_time(self, clip, t):
        return self.R.OFF[clip]["start"] + t

    def clip_words(self, clip):
        if clip not in self.words:
            self.words[clip] = [w for s in load(self.work / "tx2" / f"{clip}.json") for w in s["w"]]
        return self.words[clip]


def ctx_for(lab):
    lab = Path(lab).resolve()
    c = _CTX.get(lab)
    if c is None or (lab / "context.json").stat().st_mtime > c.mtime:
        c = Ctx(lab); c.mtime = (lab / "context.json").stat().st_mtime; _CTX[lab] = c
    return c


# ------------------------------------------------------------------ plan one version
def shot_hash(shot, W, H):
    core = {k: v for k, v in shot.items() if k not in ("angle", "poi", "beat", "t_text")}
    return hashlib.md5((json.dumps(core, sort_keys=True) + f"|{W}x{H}").encode()).hexdigest()[:14]


def make_beats(ctx, pace):
    P = RC.PACE[pace]; beats = []
    for seg in ctx.C["segments"]:
        for k, (bs, be, txt) in enumerate(split_beats(ctx.clip_words(seg["clip"]), seg["a"], seg["b"], P["lo"], P["hi"])):
            n = int(round((be - bs) * FPS)); dur = n / FPS
            b = {"clip": seg["clip"], "a": bs, "n": n, "dur": round(dur, 2), "text": txt,
                 "cues": (["opener"] if k == 0 else []) + cues(txt)}
            b["poi"] = poi_for(b, ctx.C.get("pois", []))
            wps = len(txt.split()) / max(dur, .1)
            b["score"] = round(3 * ("look" in b["cues"] and bool(b["poi"])) + 2 * ("insight" in b["cues"]) + 1.5 * ("opener" in b["cues"])
                               + 1 * ("look" in b["cues"]) + min(1.0, wps / 3.5), 2)
            beats.append(b)
    for i, b in enumerate(beats):
        b["id"] = f"b{i:02d}"
    return beats


def select(beats, cut):
    if cut == "hook" and len(beats) > 2:
        h = max(beats, key=lambda b: (b["score"], -beats.index(b)))
        return [h] + [b for b in beats if b is not h]
    if cut in ("best60", "best30"):
        cap, tot, keep = (60 if cut == "best60" else 30), 0.0, []
        for b in sorted(beats, key=lambda b: -b["score"]):
            if tot + b["dur"] <= cap + .5:
                keep.append(b); tot += b["dur"]
        keep = keep or beats[:1]
        return [b for b in beats if b in keep]
    if cut == "places":
        keep = [b for b in beats if "look" in b["cues"] or "opener" in b["cues"]]
        return keep if len(keep) >= 2 else beats
    return list(beats)


def options(b, opener, planet_ok):
    poi = b["poi"]
    if opener:
        o = ["PULL", "HERO", "FULL"] + (["PLANET"] if planet_ok else [])
        if poi: o.insert(1, "WHIP")
    elif "look" in b["cues"]:
        o = ["SWING", "LOOK", "WHIP", "REVERSE"] if poi else ["REVERSE", "SWING", "HERO", "FULL"]
    elif "insight" in b["cues"]:
        o = ["PUSH", "MEDIUM", "FULL2", "HERO"]
    else:
        o = ["FULL", "FULL2", "WIDE", "THIRDS" if poi else "HERO"]
    if b["dur"] < 2.0:
        o = [x for x in o if x not in ("SWING", "PLANET", "PULL")] or ["FULL"]
    return o


def move_fits(m, b, opener):
    cs = b["cues"]
    if m in NEEDS_POI and not b["poi"]: return False
    if m == "SWING" and b["dur"] < 3.5: return False
    if m in ("PULL", "PLANET") and not opener: return False
    if m == "PUSH" and "insight" not in cs: return False
    if m in ("LOOK", "REVERSE", "HERO", "WHIP") and "look" not in cs and not opener: return False
    return True


def plan_version(lab, rid, aspect=None):
    ctx = ctx_for(lab); pace, cam, cut = RC.parse(rid)
    aspect = aspect or ctx.C.get("aspect", "16:9"); W, H = PREV[aspect]
    vid = rid + ("-v" if aspect == "9:16" else "")
    beats = make_beats(ctx, pace); order = select(beats, cut)
    gap, moves = RC.PACE[pace]["gap"], RC.CAMERA[cam]["moves"]
    prev_size = prev_rec = None; t = 0.0; last_move = last_med = -1e9; quiet_n = 0; planets = []
    for i, b in enumerate(order):
        opener = i == 0 or "opener" in b["cues"]
        planet_ok = not planets or t - planets[-1] > 120
        fits = lambda o: A.size_of(o) != prev_size and o != prev_rec and not (prev_size == "VIEW" and A.size_of(o) == "VIEW")
        rec = None
        if moves and t - last_move >= gap and prev_rec not in MOVES:
            for m in moves:
                if fits(m) and move_fits(m, b, opener) and (m != "PLANET" or planet_ok):
                    rec = m; last_move = t; break
        if rec is None:
            quiet_n += 1
            nxt = order[i + 1] if i + 1 < len(order) else None
            wide_ok = not (nxt and "opener" in nxt["cues"])
            cand = (["MEDIUM"] if "insight" in b["cues"] and t - last_med >= 15 else []) + \
                   (["WIDE"] if quiet_n % 3 == 0 and wide_ok else []) + ["FULL", "FULL2"] + (["WIDE"] if wide_ok else [])
            rec = next((o for o in cand if fits(o)), cand[0])
            if rec == "MEDIUM": last_med = t
        if rec == "PLANET": planets.append(t)
        opts = options(b, opener, planet_ok)
        if rec not in opts: opts = [rec] + opts
        b["variants"] = []
        for o in dict.fromkeys(opts):
            sh = A.build(o, b, ctx, b["poi"] if o in NEEDS_POI else None)
            h = shot_hash(sh, W, H)
            b["variants"].append({"angle": o, "label": A.ANGLES[o][0], "why": A.ANGLES[o][1], "rule": A.ANGLES[o][2],
                                  "shot": sh, "file": f"prev/{h}.mp4", "poster": f"prev/{h}.jpg"})
        b["recommended"] = rec; b["opener"] = opener
        prev_size, prev_rec = A.size_of(rec), rec; t += b["dur"]
    vd = Path(lab) / "versions" / vid; vd.mkdir(parents=True, exist_ok=True)
    plan = {"vid": vid, "recipe": rid, "label": RC.label(rid), "describe": RC.describe(rid), "aspect": aspect,
            "pace": pace, "camera": cam, "cut": cut, "order": [b["id"] for b in order],
            "beats": {b["id"]: b for b in order}, "created": time.time()}
    save(vd / "plan.json", plan)
    save(vd / "choices.json", {b["id"]: b["recommended"] for b in order})
    return plan


# ------------------------------------------------------------------ stats
def chosen(lab, vid):
    vd = Path(lab) / "versions" / vid; P = load(vd / "plan.json")
    ch = load(vd / "choices.json") if (vd / "choices.json").exists() else {}
    sel = []
    for bid in P["order"]:
        b = P["beats"][bid]; a = ch.get(bid, b["recommended"])
        if a == "CUT": continue
        sel.append((b, next((v for v in b["variants"] if v["angle"] == a), b["variants"][0])))
    return P, sel


def stats_of(sel):
    tot = sum(b["n"] for b, _ in sel) / FPS
    changes = sum(1 for (_, v1), (_, v2) in zip(sel, sel[1:]) if v1["angle"] != v2["angle"])
    return {"seconds": round(tot, 1), "shots": len(sel),
            "angle_changes_per_min": round(changes / max(tot / 60, 1e-6), 1),
            "avg_shot_s": round(tot / max(len(sel), 1), 2),
            "longest_shot_s": round(max((b["n"] / FPS for b, _ in sel), default=0), 2),
            "same_size_splices": sum(1 for (_, v1), (_, v2) in zip(sel, sel[1:]) if A.size_of(v1["angle"]) == A.size_of(v2["angle"])),
            "moves": sum(1 for _, v in sel if v["angle"] in MOVES),
            "full_share": round(sum(b["n"] for b, v in sel if A.size_of(v["angle"]).startswith("FULL")) / FPS / max(tot, 1e-6), 2),
            "mix": dict(collections.Counter(v["angle"] for _, v in sel))}


def version_summary(lab, vid):
    P, sel = chosen(lab, vid); lab = Path(lab)
    allv = [v for b in P["beats"].values() for v in b["variants"]]
    vd = lab / "versions" / vid
    return {"vid": vid, "recipe": P["recipe"], "label": P["label"], "aspect": P["aspect"], "stats": stats_of(sel),
            "ready_picks": sum((lab / v["file"]).exists() for _, v in sel), "picks": len(sel),
            "ready_all": sum((lab / v["file"]).exists() for v in allv), "all": len(allv),
            "draft": (vd / "cut_draft.mp4").exists(), "hq": (vd / "cut_hq.mp4").exists(), "created": P.get("created", 0)}


# ------------------------------------------------------------------ rendering
def render_group(ctx, items, W, H, scale=2):
    """items: variants that share one beat (clip, a, n): one half-res decode, every shot rendered from it"""
    import numpy as np, cv2
    R = ctx.R; lab = ctx.lab
    todo = [v for v in items if not (lab / v["file"]).exists()]
    if not todo: return 0
    sh0 = todo[0]["shot"]; n = sh0["n"]; st = ctx.export_time(sh0["clip"], sh0["a"])
    EW, EH = R.EW // scale, R.EH // scale; old = (R.EW, R.EH); R.EW, R.EH = EW, EH
    dec = subprocess.Popen([ff(), "-v", "error", "-hwaccel", "videotoolbox", "-ss", f"{st:.4f}", "-i", R.X,
                            "-vf", f"fps=30,scale={EW}:{EH}", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                           stdout=subprocess.PIPE, bufsize=EW * EH * 3)
    (lab / "prev").mkdir(exist_ok=True); encs = []
    for v in todo:
        tmp = lab / (v["file"] + ".part.mp4")
        encs.append((v, tmp, subprocess.Popen([ff(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                                               "-ss", f"{st:.4f}", "-t", f"{n / FPS:.4f}", "-i", R.X, "-map", "0:v", "-map", "1:a",
                                               *venc_args("draft"), "-g", "15", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
                                               "-frames:v", str(n), "-shortest", "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)))
    last = None
    try:
        for k in range(n):
            b = dec.stdout.read(EW * EH * 3)
            if len(b) == EW * EH * 3: last = np.frombuffer(b, np.uint8).reshape(EH, EW, 3)
            for v, tmp, e in encs:
                sh = v["shot"]; yaw, pitch, fov = R.params(sh, k)
                vel = (R.params(sh, min(k + 1, n - 1))[0] - R.params(sh, max(k - 1, 0))[0]) / 2
                img = R.remap(last, W, H, fov, yaw, pitch, sh.get("proj", "rect"))
                L = int(round(abs(vel) * (W / (fov if not isinstance(fov, tuple) else 150.0)) * .5))
                if L >= 3:
                    L = min(L, 40); img = cv2.filter2D(img, -1, np.full((1, L), 1.0 / L, np.float32), borderType=cv2.BORDER_REPLICATE)
                if k == n // 2: cv2.imwrite(str(lab / v["poster"]), img, [cv2.IMWRITE_JPEG_QUALITY, 80])
                e.stdin.write(img.tobytes())
    finally:
        for v, tmp, e in encs:
            e.stdin.close(); e.wait()
            if e.returncode == 0 and tmp.exists(): os.replace(tmp, lab / v["file"])
        dec.kill(); R.EW, R.EH = old
    return len(todo)


def render_version(lab, vid, scope="picks", log=print, only=None):
    """scope picks = the chosen shots first (playback works), all = every alternative too"""
    ctx = ctx_for(lab); P, sel = chosen(lab, vid); W, H = PREV[P["aspect"]]
    picks = [v for _, v in sel]
    rest = [v for bid in P["order"] for v in P["beats"][bid]["variants"]] if scope == "all" else []
    if only: picks = [v for bid in P["order"] for v in P["beats"][bid]["variants"] if v["file"] in only]
    groups = collections.OrderedDict()
    for v in picks + rest:
        if (Path(lab) / v["file"]).exists(): continue
        groups.setdefault((v["shot"]["clip"], v["shot"]["a"], v["shot"]["n"]), {})[v["file"]] = v
    done = 0
    for key, g in groups.items():
        done += render_group(ctx, list(g.values()), W, H); log(f"{vid}: {done} previews")
    return done


def audio_for(ctx, beats, out, codec=("-c:a", "pcm_s16le")):
    """ONE continuous soundtrack for a list of beats. Beats that follow each other in the source share one read, so
    an angle change never touches the sound. Real splices (a cut beat, a reordered hook) get 12 ms fades out/in,
    no overlap, so the track is exactly as long as the picture (sum of beat frames / 30)."""
    runs = []
    for b in beats:
        st = ctx.export_time(b["clip"], b["a"])
        if runs and abs(runs[-1][1] - st) < 0.02: runs[-1][1] = st + b["n"] / FPS
        else: runs.append([st, st + b["n"] / FPS])
    ins, fc = [], []
    for i, (a0, a1) in enumerate(runs):
        d = a1 - a0; ins += ["-ss", f"{a0:.4f}", "-t", f"{d:.4f}", "-i", ctx.R.X]
        f = [f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{d:.4f}"]
        if i > 0: f.append("afade=t=in:d=0.012")
        if i < len(runs) - 1: f.append(f"afade=t=out:st={d - 0.012:.4f}:d=0.012")
        fc.append(",".join(f) + f"[r{i}]")
    fc.append("".join(f"[r{i}]" for i in range(len(runs))) + f"concat=n={len(runs)}:v=0:a=1[a]")
    tmp = out.with_name(out.stem + f".part{os.getpid()}_{threading.get_ident()}" + out.suffix)
    subprocess.run([ff(), "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[a]", "-vn", *codec, str(tmp)], check=True)
    os.replace(tmp, out)


_AUDIO_LOCK = threading.Lock()


def version_audio(lab, vid):
    """the player's soundtrack for the kept beats of a version (cached by the kept list; angle changes reuse it)"""
    lab = Path(lab); P, sel = chosen(lab, vid); vd = lab / "versions" / vid
    kept = [b for b, _ in sel]
    key = hashlib.md5(json.dumps([(b["clip"], b["a"], b["n"]) for b in kept]).encode()).hexdigest()[:10]
    out = vd / f"aud_{key}.m4a"
    with _AUDIO_LOCK:
        if not out.exists() and kept:
            for old in vd.glob("aud_*.m4a"): old.unlink(missing_ok=True)
            audio_for(ctx_for(lab), kept, out, codec=("-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"))
    return {"audio": f"versions/{vid}/{out.name}" if kept else None, "kept": [b["id"] for b in kept]}


def stitch(lab, vid, hq=False, log=print):
    lab = Path(lab); ctx = ctx_for(lab); P, sel = chosen(lab, vid); vd = lab / "versions" / vid
    save(vd / "shots_chosen.json", [{**v["shot"], "beat": b["id"], "t_text": b["text"]} for b, v in sel])
    tag = f"{os.getpid()}_{threading.get_ident()}"
    audio = vd / f".audio_{tag}.wav"; audio_for(ctx, [b for b, _ in sel], audio)
    if not hq:
        render_version(lab, vid, "picks", log)
        parts = [lab / v["file"] for _, v in sel]; vcodec = ["-c:v", "copy"]; out = vd / "cut_draft.mp4"
    else:
        W, H = HQ_SIZE[P["aspect"]]; (lab / "hq").mkdir(exist_ok=True); parts = []
        for i, (b, v) in enumerate(sel):
            f = lab / "hq" / f"{shot_hash(v['shot'], W, H)}_{W}.mp4"
            if not f.exists():
                ctx.R.render_shot(v["shot"], str(f) + ".part.mp4", W=W, H=H); os.replace(str(f) + ".part.mp4", f)
            parts.append(f); log(f"{vid}: hq {i + 1}/{len(sel)}")
        vcodec = venc_args("master"); out = vd / "cut_hq.mp4"
    lst = vd / f".list_{tag}.txt"; lst.write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
    tmp = out.with_suffix(".part.mp4")
    subprocess.run([ff(), "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(audio), "-map", "0:v", "-map", "1:a",
                    *vcodec, "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(tmp)], check=True)
    os.replace(tmp, out); audio.unlink(missing_ok=True); lst.unlink(missing_ok=True)
    return out


# ------------------------------------------------------------------ the server
class Worker:
    """one background thread: every render and stitch goes through it, in order (urgent work jumps the queue)"""
    def __init__(self):
        self.q = collections.deque(); self.cv = threading.Condition(); self.cur = None; self.log = collections.deque(maxlen=60)
        self.done = {}
        threading.Thread(target=self.run, daemon=True).start()

    def add(self, job, urgent=False):
        with self.cv:
            key = json.dumps(job, sort_keys=True)
            if any(json.dumps(j, sort_keys=True) == key for j in self.q) or (self.cur and json.dumps(self.cur, sort_keys=True) == key):
                return
            (self.q.appendleft if urgent else self.q.append)(job); self.cv.notify()

    def note(self, m):
        self.log.append(f"{time.strftime('%H:%M:%S')} {m}")

    def run(self):
        while True:
            with self.cv:
                while not self.q: self.cv.wait()
                self.cur = self.q.popleft()
            j = self.cur
            try:
                if j["kind"] == "render":
                    render_version(j["lab"], j["vid"], j.get("scope", "picks"), self.note, set(j.get("only") or []) or None)
                elif j["kind"] == "stitch":
                    out = stitch(j["lab"], j["vid"], j.get("hq", False), self.note)
                    self.done[(j["lab"], j["vid"], "hq" if j.get("hq") else "draft")] = time.time(); self.note(f"ready: {out.name}")
            except Exception as e:  # keep the worker alive
                self.note(f"ERROR {j['kind']} {j.get('vid')}: {e}"); traceback.print_exc()
            self.cur = None


def projects(root):
    out = []
    for d in sorted(Path(root).iterdir()):
        if (d / "context.json").exists():
            C = load(d / "context.json"); vs = []
            for vd in sorted((d / "versions").glob("*/plan.json")) if (d / "versions").exists() else []:
                try: vs.append(version_summary(d, vd.parent.name))
                except Exception as e: vs.append({"vid": vd.parent.name, "error": str(e)})
            vs.sort(key=lambda v: v.get("created", 0))
            out.append({"id": d.name, "story": C.get("story", ""), "aspect": C.get("aspect", "16:9"),
                        "segments": C.get("segments", []), "pois": C.get("pois", []), "versions": vs,
                        "sphere": sorted(f"sphere/{p.name}" for p in (d / "sphere").glob("*.jpg"))})
    return out


def cmd_serve(a):
    from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
    from urllib.parse import urlparse, parse_qs, unquote
    root = Path(a.root).resolve(); W = Worker()

    def lab_of(p):
        d = (root / p).resolve()
        if d.parent != root or not (d / "context.json").exists(): raise ValueError(f"no project {p}")
        return d

    class H(SimpleHTTPRequestHandler):
        def __init__(self, *k, **kw): super().__init__(*k, directory=str(root), **kw)
        def log_message(self, *k): pass

        def end_headers(self):
            media = self.path.split("?")[0].endswith((".mp4", ".jpg"))   # content-hashed: safe to cache; pages and data never
            self.send_header("Cache-Control", "max-age=3600" if media else "no-store")
            super().end_headers()

        def _json(self, d, code=200):
            b = json.dumps(d).encode(); self.send_response(code)
            self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

        def do_GET(self):
            u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
            try:
                if u.path in ("/", "/index.html"):
                    b = (HERE / "studio.html").read_bytes(); self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b); return
                if u.path == "/api/projects": return self._json({"projects": projects(root), "catalog": RC.catalog()})
                if u.path == "/api/version":
                    lab = lab_of(q["p"]); vd = lab / "versions" / q["v"]
                    P = load(vd / "plan.json"); ch = load(vd / "choices.json")
                    for b in P["beats"].values():
                        for v in b["variants"]: v["ready"] = (lab / v["file"]).exists()
                    return self._json({"plan": P, "choices": ch, "summary": version_summary(lab, q["v"]), **version_audio(lab, q["v"])})
                if u.path == "/api/status":
                    return self._json({"current": W.cur, "queue": list(W.q), "log": list(W.log),
                                       "done": {f"{k[0].split('/')[-1]}|{k[1]}|{k[2]}": t for k, t in W.done.items()}})
            except Exception as e:
                return self._json({"error": str(e)}, 400)
            path = unquote(u.path)
            f = (root / path.lstrip("/")).resolve()
            if f.suffix == ".mp4" and f.is_file() and root in f.parents:
                return self._video(f)
            self.path = path; return super().do_GET()

        def _video(self, f):
            """mp4 with HTTP Range, so the player can seek (live angle swaps keep the time position)"""
            size = f.stat().st_size; rng = self.headers.get("Range"); a0, a1 = 0, size - 1
            if rng and rng.startswith("bytes="):
                x, _, y = rng[6:].partition("-"); a0 = int(x) if x else max(0, size - int(y)); a1 = int(y) if x and y else size - 1
                self.send_response(206); self.send_header("Content-Range", f"bytes {a0}-{a1}/{size}")
            else:
                self.send_response(200)
            self.send_header("Content-Type", "video/mp4"); self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(a1 - a0 + 1)); self.end_headers()
            try:
                with open(f, "rb") as fh:
                    fh.seek(a0); left = a1 - a0 + 1
                    while left > 0:
                        chunk = fh.read(min(1 << 16, left))
                        if not chunk: break
                        self.wfile.write(chunk); left -= len(chunk)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def do_POST(self):
            u = urlparse(self.path); body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0)) or 0) or b"{}")
            try:
                lab = lab_of(body["p"]) if "p" in body else None
                if u.path == "/api/versions/create":
                    ids = RC.all_ids() if body.get("recipes") == "all" else body["recipes"]
                    made = [plan_version(lab, r, body.get("aspect"))["vid"] for r in ids]
                    if body.get("render", True) and made:
                        W.add({"kind": "render", "lab": str(lab), "vid": made[0]}, urgent=True)
                    return self._json({"ok": True, "made": made})
                if u.path == "/api/choices":
                    save(lab / "versions" / body["v"] / "choices.json", body["choices"])
                    return self._json({"ok": True, "summary": version_summary(lab, body["v"]), **version_audio(lab, body["v"])})
                if u.path == "/api/reset":
                    P = load(lab / "versions" / body["v"] / "plan.json")
                    save(lab / "versions" / body["v"] / "choices.json", {bid: P["beats"][bid]["recommended"] for bid in P["order"]})
                    return self._json({"ok": True})
                if u.path == "/api/render":
                    W.add({"kind": "render", "lab": str(lab), "vid": body["v"], "scope": body.get("scope", "picks"),
                           "only": body.get("only")}, urgent=body.get("urgent", False)); return self._json({"ok": True})
                if u.path == "/api/stitch":
                    W.add({"kind": "stitch", "lab": str(lab), "vid": body["v"], "hq": bool(body.get("hq"))}, urgent=True); return self._json({"ok": True})
                if u.path == "/api/version/delete":
                    vd = (lab / "versions" / body["v"]).resolve()
                    if vd.parent == (lab / "versions").resolve(): shutil.rmtree(vd)
                    return self._json({"ok": True})
            except Exception as e:
                traceback.print_exc(); return self._json({"ok": False, "error": str(e)}, 400)
            self._json({"error": "unknown"}, 404)

    srv = ThreadingHTTPServer(("127.0.0.1", a.port), H)
    print(f"Angle Studio: http://localhost:{a.port}  (projects in {root})", flush=True)
    srv.serve_forever()


def cmd_make(a):
    ids = RC.all_ids() if a.recipes == "all" else a.recipes.split(",")
    for r in ids:
        P = plan_version(a.lab, r, a.aspect); s = version_summary(a.lab, P["vid"])["stats"]
        print(f"{P['vid']:28s} {s['seconds']:5.1f}s {s['shots']:3d} shots {s['angle_changes_per_min']:5.1f}/min moves {s['moves']} full {int(100 * s['full_share'])}%")
        if a.render: render_version(a.lab, P["vid"], "picks")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("serve"); p.add_argument("--root", required=True); p.add_argument("--port", type=int, default=8360)
    p = sp.add_parser("make"); p.add_argument("--lab", required=True); p.add_argument("--recipes", default=RC.DEFAULT)
    p.add_argument("--aspect", choices=list(PREV)); p.add_argument("--render", action="store_true")
    sp.add_parser("recipes")
    a = ap.parse_args()
    if a.cmd == "recipes":
        for r in RC.all_ids(): print(f"{r:24s} {RC.label(r)}")
        return
    {"serve": cmd_serve, "make": cmd_make}[a.cmd](a)


if __name__ == "__main__":
    main()
