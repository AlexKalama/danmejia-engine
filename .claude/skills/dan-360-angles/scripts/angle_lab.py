"""Angle Lab: multi-angle editing of Insta360 footage on top of the masterpiece pipeline's virtual camera.

  python3 angle_lab.py init     --work <project work folder> --lab <lab folder> --seg 02:5.3-31.7 [--seg 03:0.4-9.9] [--aspect 16:9|9:16]
        beats from the word-timed transcript (tx2/<clip>.json), cue words, Dan's yaw, sphere sheets -> context.json
  (Claude looks at lab/sphere/*.jpg and writes points of interest into context.json "pois")
  python3 angle_lab.py suggest  --lab <lab> [--style calm|lively] [--reset]
        3-5 angle variants per beat + a suggested path -> plan.json. calm (default): still, composed, one
        motivated move per ~20 s, because the engine adds captions/graphics/B-roll on top. lively: a move per cue.
  python3 angle_lab.py previews --lab <lab>      one decode per beat, every variant rendered from it (640x360 + audio)
  python3 angle_lab.py serve    --lab <lab>      the live board on http://localhost:8360 (pick, play, swap live, save, stitch)
  python3 angle_lab.py stitch   --lab <lab> [--hq] [--4k]   choices.json -> cut_draft.mp4 (instant) or cut_hq.mp4 (re-rendered)
        and shots_chosen.json in reframe.py format, ready to merge into the project's full/shots.json
  python3 angle_lab.py stats    --lab <lab>      liveliness of the chosen cut (changes/min, angle mix, longest hold)
  python3 angle_lab.py sheet    --lab <lab>      QA contact sheet: every variant's middle frame per beat, the pick boxed

The work folder must hold reframe.py (+ proj.py), export_offsets.json, track_all.json, tx2/<clip>.json and the
FlowState export it points to. Nothing is written in the work folder (no bytecode either): all output goes to --lab.
"""
import argparse, json, os, shutil, subprocess, sys, threading, time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ENGINE = HERE.parents[3]
sys.path.insert(0, str(HERE))
import angles as A  # noqa: E402

FPS = 30
# a cue fires on a word that points the viewer somewhere ("look", "see", "check out") or names a thing in view
LOOK_WORDS = {"look", "see", "check", "view", "wow", "behind", "lights", "moon", "street", "streets", "garden",
              "building", "buildings", "river", "temple", "sky", "bridge", "lake", "tower", "pagoda"}
INSIGHT_WORDS = {"realize", "perspective", "mind", "life", "truth", "why", "never", "always", "best", "important",
                 "society", "understand", "questioning", "learn", "perfectly", "great"}
PREV = {"16:9": (640, 360), "9:16": (360, 640)}
# calm (default): the engine adds captions, graphics, B-roll and zooms on top, so the camera stays still and
# composed: longer holds, quiet FULL/WIDE alternation, one motivated move at most every ~20 s.
# lively: shorter beats and a move on every cue (for hooks, montages, fast Shorts).
STYLE = {"calm": {"lo": 4.0, "hi": 8.0, "gap": 20.0}, "lively": {"lo": 2.4, "hi": 6.0, "gap": 0.0}}
QUIET = ("FULL", "FULL2", "WIDE", "MEDIUM", "HERO")
CALM_MOVES = ("PULL", "SWING", "LOOK", "PUSH")   # what calm may recommend, under the budget; the rest stay options


def load(p):
    return json.loads(Path(p).read_text())


def save(p, d):
    Path(p).write_text(json.dumps(d, indent=1, ensure_ascii=False))


def ff():
    return shutil.which("ffmpeg") or "/Users/aktorking/.local/bin/ffmpeg"


def venc_args(q):
    sys.path.insert(0, str(ENGINE / "tools"))
    from venc import venc_args as v
    return v(q)


class Context:
    def __init__(self, work):
        self.work = Path(work).resolve()
        sys.path.insert(0, str(self.work))
        os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
        cwd = os.getcwd(); os.chdir(self.work)
        try:
            import reframe  # the project's own virtual camera (read-only)
        finally:
            os.chdir(cwd)
        self.R = reframe

    def dan_yaw(self, clip, t):
        import numpy as np
        tg, Y, P, FW = self.R.camera_path(clip)
        i = int(np.clip(round((t + 1) / 0.01), 0, len(tg) - 1))
        return float(A.wrap(Y[i]))

    def export_time(self, clip, t):
        return self.R.OFF[clip]["start"] + t


# ------------------------------------------------------------------ init: beats + cues + sphere sheets
def split_beats(words, a, b, lo=2.4, hi=6.0):
    """beats of lo-hi s covering [a, b], cut in the middle of word gaps (sentence ends preferred)"""
    W = [w for w in words if w[0] >= a - .05 and w[1] <= b + .05]
    cuts, start = [a], a
    for i in range(len(W) - 1):
        gap0, gap1 = W[i][1], W[i + 1][0]; L = gap1 - start
        end_sent = W[i][2].strip().endswith((".", "?", "!", ","))
        if L >= lo and (gap1 - gap0 >= .22 or (end_sent and gap1 - gap0 >= .08)) or L >= hi:
            c = (gap0 + gap1) / 2
            if c - start >= 1.2 and b - c >= 1.2:
                cuts.append(c); start = c
    cuts.append(b)
    if len(cuts) > 2 and cuts[-1] - cuts[-2] < lo * .6:   # a short tail joins the beat before it
        cuts.pop(-2)
    beats = []
    for s, e in zip(cuts, cuts[1:]):
        txt = "".join(w[2] for w in W if s - .05 <= w[0] < e).strip()
        beats.append((round(s, 3), round(e, 3), txt))
    return beats


def cues(text):
    ws = {w.strip(".,!?\"'").lower() for w in text.split()}
    c = []
    if ws & LOOK_WORDS: c.append("look")
    if ws & INSIGHT_WORDS or "?" in text: c.append("insight")
    return c


def cmd_init(a):
    lab = Path(a.lab); lab.mkdir(parents=True, exist_ok=True); (lab / "sphere").mkdir(exist_ok=True)
    ctx = Context(a.work)
    beats, segs = [], []
    for s in a.seg:
        clip, rng = s.split(":"); t0, t1 = (float(x) for x in rng.split("-"))
        segs.append({"clip": clip, "a": t0, "b": t1})
        words = [w for seg in load(Path(a.work) / "tx2" / f"{clip}.json") for w in seg["w"]]
        st = STYLE[a.style]
        for k, (bs, be, txt) in enumerate(split_beats(words, t0, t1, st["lo"], st["hi"])):
            n = int(round((be - bs) * FPS))
            beats.append({"id": f"b{len(beats):02d}", "clip": clip, "a": bs, "n": n, "dur": round(n / FPS, 2), "text": txt,
                          "cues": (["opener"] if k == 0 else []) + cues(txt),
                          "dan_yaw": round(ctx.dan_yaw(clip, bs + n / 60), 1)})
        # sphere sheets at the start and middle of the segment: Claude reads them to name points of interest
        for tt in (t0 + .5, (t0 + t1) / 2):
            sphere_sheet(ctx, clip, tt, lab / "sphere" / f"{clip}_{tt:06.1f}.jpg")
    old = load(lab / "context.json") if (lab / "context.json").exists() else {}
    save(lab / "context.json", {"work": str(Path(a.work).resolve()), "aspect": a.aspect, "style": a.style, "segments": segs, "beats": beats,
                                "story": old.get("story", "(Claude: one paragraph on what happens, where he is, the mood)"),
                                "pois": old.get("pois", [])})
    print(f"{len(beats)} beats over {sum(b['dur'] for b in beats):.1f} s; sphere sheets in {lab / 'sphere'}")
    print("next: look at the sheets, fill context.json story + pois [{name, clip, t0, t1, yaw, pitch}], then suggest")


def sphere_sheet(ctx, clip, t, out):
    """the whole 360 frame (equirect) with a yaw/pitch grid and Dan's direction marked"""
    import numpy as np, cv2
    W, H = 1600, 800
    p = subprocess.run([ff(), "-v", "error", "-ss", f"{ctx.export_time(clip, t):.3f}", "-i", ctx.R.X, "-frames:v", "1",
                        "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True)
    img = np.frombuffer(p.stdout, np.uint8).reshape(H, W, 3).copy()
    for yaw in range(-180, 181, 30):
        x = int((yaw / 360 + .5) * (W - 1)); cv2.line(img, (x, 0), (x, H), (0, 255, 255), 1)
        cv2.putText(img, f"{yaw}", (x + 3, 18), cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 255, 255), 1)
    for pit in (-60, -30, 0, 30, 60):
        y = int((.5 - pit / 180) * (H - 1)); cv2.line(img, (0, y), (W, y), (255, 200, 0), 1)
        cv2.putText(img, f"{pit:+d}", (3, y - 3), cv2.FONT_HERSHEY_SIMPLEX, .45, (255, 200, 0), 1)
    dy = ctx.dan_yaw(clip, t); x = int((dy / 360 + .5) * (W - 1))
    cv2.line(img, (x, 0), (x, H), (0, 0, 255), 2); cv2.putText(img, f"DAN {dy:.0f}", (x + 4, 40), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 0, 255), 2)
    cv2.putText(img, f"clip {clip} t={t:.1f}s  (yaw grid every 30, pitch every 30)", (10, H - 12), cv2.FONT_HERSHEY_SIMPLEX, .6, (255, 255, 255), 2)
    cv2.imwrite(str(out), img, [cv2.IMWRITE_JPEG_QUALITY, 85])


# ------------------------------------------------------------------ suggest: variants + lively path
def poi_for(beat, pois):
    t = beat["a"] + beat["dur"] / 2
    c = [p for p in pois if p.get("clip") == beat["clip"] and p.get("t0", -1e9) - 2 <= t <= p.get("t1", 1e9) + 2]
    return c[0] if c else None


def cmd_suggest(a):
    lab = Path(a.lab); C = load(lab / "context.json"); ctx = Context(C["work"])
    style = a.style or C.get("style", "calm"); gap = STYLE[style]["gap"]
    pois, beats = C.get("pois", []), C["beats"]
    planets_at, prev_size, prev_rec, plan, last_move, quiet_n = [], None, None, [], -1e9, 0
    for i, b in enumerate(beats):
        poi, cs, t = poi_for(b, pois), b["cues"], sum(x["dur"] for x in beats[:i])
        if "opener" in cs:
            opts = ["PULL", "HERO", "FULL"] + (["PLANET"] if not planets_at or t - planets_at[-1] > 120 else [])
            if poi: opts.insert(1, "WHIP")
        elif "look" in cs:
            opts = (["SWING", "LOOK", "WHIP", "REVERSE"] if poi else ["REVERSE", "SWING", "HERO", "FULL"])
        elif "insight" in cs:
            opts = ["PUSH", "MEDIUM", "FULL2", "HERO"]
        else:
            opts = ["FULL", "FULL2", "WIDE", "THIRDS" if poi else "HERO"]
        if b["dur"] < 2.0:  # moves need time
            opts = [o for o in opts if o not in ("SWING", "PLANET", "PULL")] or ["FULL"]
        # every splice changes size; never two views without Dan in a row
        fits = lambda o: A.size_of(o) != prev_size and o != prev_rec and not (prev_size == "VIEW" and A.size_of(o) == "VIEW")
        if style == "calm":
            move_ok = t - last_move >= gap and (prev_rec in QUIET or prev_rec is None)
            moves = [o for o in opts if o in CALM_MOVES and fits(o) and (o != "LOOK" or "SWING" not in opts)]
            if move_ok and moves and (poi or "opener" in cs or "insight" in cs):
                rec = moves[0]; last_move = t
            else:  # quiet hold: FULL / FULL2 alternate, a WIDE every third quiet shot
                quiet_n += 1
                nxt = beats[i + 1] if i + 1 < len(beats) else None
                wide_ok = not (nxt and "opener" in nxt["cues"])   # leave the size free for the next scene's reveal
                cand = (["WIDE"] if quiet_n % 3 == 0 and wide_ok else []) + ["FULL", "FULL2"] + (["WIDE"] if wide_ok else [])
                rec = next((o for o in cand if fits(o)), cand[0])
        else:
            ok = [o for o in opts if fits(o)]
            rec = (ok or [o for o in opts if A.size_of(o) != "VIEW"] or opts)[0]
        if rec not in opts:
            opts = [rec] + opts
        if rec == "PLANET": planets_at.append(t)
        variants = []
        for o in dict.fromkeys(opts):
            sh = A.build(o, b, ctx, poi if o in ("LOOK", "SWING", "WHIP", "THIRDS") else None)
            variants.append({"angle": o, "label": A.ANGLES[o][0], "why": A.ANGLES[o][1], "rule": A.ANGLES[o][2],
                             "shot": sh, "file": f"prev/{b['id']}_{o}.mp4", "poster": f"prev/{b['id']}_{o}.jpg"})
        plan.append({**b, "poi": poi, "recommended": rec, "variants": variants})
        prev_size, prev_rec = A.size_of(rec), rec
    save(lab / "plan.json", {"aspect": C["aspect"], "style": style, "beats": plan})
    if a.reset or not (lab / "choices.json").exists():
        save(lab / "choices.json", {b["id"]: b["recommended"] for b in plan})
    for b in plan:
        print(f"{b['id']} {b['clip']}@{b['a']:6.2f} {b['dur']:4.1f}s {','.join(b['cues']) or '-':14s} -> {b['recommended']:8s} "
              f"[{' '.join(v['angle'] for v in b['variants'])}]  {b['text'][:60]}")


# ------------------------------------------------------------------ previews: decode once, render every variant
def render_beat(ctx, beat, lab, W, H, scale=2, force=False):
    import numpy as np, cv2
    R = ctx.R
    todo = [v for v in beat["variants"] if force or not (lab / v["file"]).exists()]
    if not todo:
        return 0
    EW, EH = R.EW // scale, R.EH // scale
    old = (R.EW, R.EH); R.EW, R.EH = EW, EH
    st = ctx.export_time(beat["clip"], beat["a"]); n = beat["n"]
    dec = subprocess.Popen([ff(), "-v", "error", "-hwaccel", "videotoolbox", "-ss", f"{st:.4f}", "-i", R.X,
                            "-vf", f"fps=30,scale={EW}:{EH}", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                           stdout=subprocess.PIPE, bufsize=EW * EH * 3)
    encs = []
    for v in todo:
        out = lab / v["file"]; out.parent.mkdir(parents=True, exist_ok=True)
        encs.append(subprocess.Popen([ff(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                                      "-ss", f"{st:.4f}", "-t", f"{n / FPS:.4f}", "-i", R.X, "-map", "0:v", "-map", "1:a",
                                      *venc_args("draft"), "-g", "15", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
                                      "-frames:v", str(n), "-shortest", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE))
    last = None
    try:
        for k in range(n):
            b = dec.stdout.read(EW * EH * 3)
            if len(b) == EW * EH * 3:
                last = np.frombuffer(b, np.uint8).reshape(EH, EW, 3)
            for v, e in zip(todo, encs):
                sh = v["shot"]; yaw, pitch, fov = R.params(sh, k)
                y2 = R.params(sh, min(k + 1, n - 1))[0]; y0 = R.params(sh, max(k - 1, 0))[0]; vel = (y2 - y0) / 2
                img = R.remap(last, W, H, fov, yaw, pitch, sh.get("proj", "rect"))
                L = int(round(abs(vel) * (W / (fov if not isinstance(fov, tuple) else 150.0)) * .5))
                if L >= 3:  # directional pan blur, half the frame-to-frame travel (same rule as reframe.render_shot)
                    L = min(L, 40); ker = np.full((1, L), 1.0 / L, np.float32)
                    img = cv2.filter2D(img, -1, ker, borderType=cv2.BORDER_REPLICATE)
                if k == n // 2:
                    cv2.imwrite(str(lab / v["poster"]), img, [cv2.IMWRITE_JPEG_QUALITY, 80])
                e.stdin.write(img.tobytes())
    finally:
        for e in encs:
            e.stdin.close(); e.wait()
        dec.kill(); R.EW, R.EH = old
    return len(todo)


def cmd_previews(a):
    lab = Path(a.lab); P = load(lab / "plan.json"); C = load(lab / "context.json"); ctx = Context(C["work"])
    W, H = PREV[P["aspect"]]; t0 = time.time(); tot = 0
    for b in P["beats"]:
        if a.only and b["id"] not in a.only.split(","):
            continue
        t = time.time(); k = render_beat(ctx, b, lab, W, H, force=a.force); tot += k
        print(f"{b['id']} {k} variants {time.time() - t:5.1f}s", flush=True)
    print(f"{tot} previews in {time.time() - t0:.0f}s")


# ------------------------------------------------------------------ stitch
def segment_audio(ctx, P, ids, out):
    """continuous audio of the chosen beats: contiguous beats share one cut, 30 ms crossfades only at real splices"""
    runs = []
    for b in [x for x in P["beats"] if x["id"] in ids]:
        st = ctx.export_time(b["clip"], b["a"])
        if runs and abs(runs[-1][1] - st) < 0.02:
            runs[-1][1] = st + b["n"] / FPS
        else:
            runs.append([st, st + b["n"] / FPS])
    tmp = []
    for i, (s, e) in enumerate(runs):
        f = out.parent / f".a{os.getpid()}_{i}.wav"; tmp.append(f)
        subprocess.run([ff(), "-v", "error", "-y", "-ss", f"{s:.4f}", "-t", f"{e - s:.4f}", "-i", ctx.R.X, "-vn", "-ac", "2", "-ar", "48000", str(f)], check=True)
    if len(tmp) == 1:
        shutil.move(tmp[0], out); return
    ins = sum([["-i", str(f)] for f in tmp], [])
    fc, cur = [], "[0:a]"
    for i in range(1, len(tmp)):
        fc.append(f"{cur}[{i}:a]acrossfade=d=0.03:c1=qsin:c2=qsin[x{i}]"); cur = f"[x{i}]"
    subprocess.run([ff(), "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", cur, str(out)], check=True)
    for f in tmp:
        f.unlink(missing_ok=True)


def chosen(lab, P):
    ch = load(lab / "choices.json")
    out = []
    for b in P["beats"]:
        ang = ch.get(b["id"], b["recommended"])
        if ang == "CUT":  # the beat is dropped from the cut
            continue
        v = next((x for x in b["variants"] if x["angle"] == ang), b["variants"][0])
        out.append((b, v))
    return out


def cmd_stitch(a):
    lab = Path(a.lab); P = load(lab / "plan.json"); C = load(lab / "context.json"); ctx = Context(C["work"])
    sel = chosen(lab, P)
    shots = [{**v["shot"], "beat": b["id"], "t_text": b["text"]} for b, v in sel]
    save(lab / "shots_chosen.json", shots)
    audio = lab / f".cut_audio_{os.getpid()}.wav"; segment_audio(ctx, P, {b["id"] for b, _ in sel}, audio)
    if not a.hq:
        lst = lab / f".concat_{os.getpid()}.txt"
        lst.write_text("".join(f"file '{(lab / v['file']).resolve()}'\n" for _, v in sel))
        out = lab / "cut_draft.mp4"
        subprocess.run([ff(), "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(audio), "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    else:
        W, H = ((3840, 2160) if a.k4 else (1920, 1080)) if P["aspect"] == "16:9" else ((2160, 3840) if a.k4 else (1080, 1920))
        parts = []
        for i, (b, v) in enumerate(sel):
            f = lab / "hq" / f"{b['id']}_{v['angle']}_{W}.mp4"; f.parent.mkdir(exist_ok=True)
            if not f.exists():
                ctx.R.render_shot(v["shot"], str(f), W=W, H=H)
            parts.append(f); print(f"hq {i + 1}/{len(sel)} {f.name}", flush=True)
        lst = lab / f".concat_hq_{os.getpid()}.txt"; lst.write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
        out = lab / ("cut_hq_4k.mp4" if a.k4 else "cut_hq.mp4")
        subprocess.run([ff(), "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(audio), "-map", "0:v", "-map", "1:a",
                        *venc_args("master"), "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    audio.unlink(missing_ok=True); lst.unlink(missing_ok=True)
    st = stats(P, sel); print(json.dumps(st)); save(lab / "stats.json", st)
    print(out)


def stats(P, sel):
    tot = sum(b["n"] for b, _ in sel) / FPS
    from collections import Counter
    c = Counter(v["angle"] for _, v in sel)
    changes = sum(1 for (b1, v1), (b2, v2) in zip(sel, sel[1:]) if v1["angle"] != v2["angle"])
    same_size = sum(1 for (b1, v1), (b2, v2) in zip(sel, sel[1:]) if A.size_of(v1["angle"]) == A.size_of(v2["angle"]))
    return {"seconds": round(tot, 1), "shots": len(sel), "angle_changes_per_min": round(changes / max(tot / 60, 1e-6), 1),
            "avg_shot_s": round(tot / max(len(sel), 1), 2), "longest_shot_s": round(max((b["n"] / FPS for b, _ in sel), default=0), 2),
            "same_size_splices": same_size, "mix": dict(c),
            "full_share": round(sum(b["n"] for b, v in sel if A.size_of(v["angle"]).startswith("FULL")) / FPS / max(tot, 1e-6), 2)}


def cmd_sheet(a):
    """QA contact sheet: one row per beat, every variant's middle frame, the chosen one boxed in yellow"""
    import numpy as np, cv2
    lab = Path(a.lab); P = load(lab / "plan.json"); ch = load(lab / "choices.json") if (lab / "choices.json").exists() else {}
    tw = 320; rows = []
    for b in P["beats"]:
        if a.only and b["id"] not in a.only.split(","):
            continue
        tiles = []
        for v in b["variants"]:
            im = cv2.imread(str(lab / v["poster"]))
            if im is None:
                continue
            im = cv2.resize(im, (tw, int(im.shape[0] * tw / im.shape[1])))
            pick = ch.get(b["id"], b["recommended"]) == v["angle"]
            cv2.rectangle(im, (0, 0), (im.shape[1] - 1, im.shape[0] - 1), (0, 220, 255) if pick else (40, 40, 40), 6 if pick else 2)
            cv2.putText(im, v["angle"], (8, 26), cv2.FONT_HERSHEY_SIMPLEX, .8, (0, 0, 0), 4)
            cv2.putText(im, v["angle"], (8, 26), cv2.FONT_HERSHEY_SIMPLEX, .8, (0, 220, 255), 2)
            tiles.append(im)
        if not tiles:
            continue
        h = tiles[0].shape[0]; lbl = np.full((h, 260, 3), 18, np.uint8)
        cv2.putText(lbl, f"{b['id']} {b['dur']}s", (8, 24), cv2.FONT_HERSHEY_SIMPLEX, .6, (255, 255, 255), 1)
        for j, line in enumerate([b["text"][i:i + 30] for i in range(0, min(len(b["text"]), 150), 30)]):
            cv2.putText(lbl, line, (8, 50 + 20 * j), cv2.FONT_HERSHEY_SIMPLEX, .42, (200, 200, 200), 1)
        row = np.hstack([lbl] + tiles)
        rows.append(row)
    W = max(r.shape[1] for r in rows); rows = [np.hstack([r, np.zeros((r.shape[0], W - r.shape[1], 3), np.uint8)]) for r in rows]
    out = lab / "sheet.jpg"; cv2.imwrite(str(out), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 82]); print(out)


def cmd_stats(a):
    lab = Path(a.lab); P = load(lab / "plan.json"); print(json.dumps(stats(P, chosen(lab, P)), indent=1))


# ------------------------------------------------------------------ serve: the live board
def cmd_serve(a):
    from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
    lab = Path(a.lab).resolve(); job = {"state": "idle", "log": ""}

    def run_stitch(hq):
        job.update(state="running", log="", mode="hq" if hq else "draft")
        p = subprocess.run([sys.executable, __file__, "stitch", "--lab", str(lab)] + (["--hq"] if hq else []), capture_output=True, text=True)
        job.update(state="done" if p.returncode == 0 else "failed", log=(p.stdout + p.stderr)[-3000:], t=time.time())

    class H(SimpleHTTPRequestHandler):
        def __init__(self, *k, **kw):
            super().__init__(*k, directory=str(lab), **kw)

        def log_message(self, *k):
            pass

        def _json(self, d, code=200):
            b = json.dumps(d).encode(); self.send_response(code)
            self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

        def do_GET(self):
            if self.path in ("/", "/index.html"):
                b = (HERE / "board.html").read_bytes(); self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b); return
            if self.path.startswith("/api/status"):
                return self._json(job)
            return super().do_GET()

        def do_POST(self):
            body = self.rfile.read(int(self.headers.get("Content-Length", 0)) or 0)
            if self.path == "/api/choices":
                save(lab / "choices.json", json.loads(body)); P = load(lab / "plan.json")
                return self._json({"ok": True, "stats": stats(P, chosen(lab, P))})
            if self.path.startswith("/api/stitch"):
                if job["state"] == "running":
                    return self._json({"ok": False, "error": "a stitch is running"}, 409)
                threading.Thread(target=run_stitch, args=("hq" in self.path,), daemon=True).start()
                return self._json({"ok": True})
            self._json({"error": "unknown"}, 404)

    srv = ThreadingHTTPServer(("127.0.0.1", a.port), H)
    print(f"Angle board: http://localhost:{a.port}  (lab {lab})", flush=True)
    srv.serve_forever()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("init"); p.add_argument("--work", required=True); p.add_argument("--lab", required=True)
    p.add_argument("--seg", action="append", required=True); p.add_argument("--aspect", default="16:9", choices=list(PREV))
    p.add_argument("--style", default="calm", choices=list(STYLE))
    p = sp.add_parser("suggest"); p.add_argument("--lab", required=True); p.add_argument("--style", choices=list(STYLE))
    p.add_argument("--reset", action="store_true", help="overwrite choices.json with the new suggestions")
    sp.add_parser("stats").add_argument("--lab", required=True)
    p = sp.add_parser("sheet"); p.add_argument("--lab", required=True); p.add_argument("--only")
    p = sp.add_parser("previews"); p.add_argument("--lab", required=True); p.add_argument("--only"); p.add_argument("--force", action="store_true")
    p = sp.add_parser("stitch"); p.add_argument("--lab", required=True); p.add_argument("--hq", action="store_true"); p.add_argument("--4k", dest="k4", action="store_true")
    p = sp.add_parser("serve"); p.add_argument("--lab", required=True); p.add_argument("--port", type=int, default=8360)
    a = ap.parse_args()
    {"init": cmd_init, "suggest": cmd_suggest, "previews": cmd_previews, "stitch": cmd_stitch, "serve": cmd_serve, "stats": cmd_stats, "sheet": cmd_sheet}[a.cmd](a)


if __name__ == "__main__":
    main()
