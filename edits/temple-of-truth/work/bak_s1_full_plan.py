"""Picture plan shared by the shot builder and the graphics: B-roll cutaways and graphic beats, anchored on words
in the raw transcripts and mapped onto the body timeline through full/edl.json."""
import json, re, proj
FPS = 30.0
EDL = json.load(open("full/edl.json")); SEGS = EDL["segs"]
_W = {}
def words(c):
    if c not in _W:
        _W[c] = [dict(s=w[0], e=w[1], t=w[2].strip(), n=re.sub(r"[^a-z0-9]", "", w[2].lower())) for sg in json.load(open(f"tx2/{c}.json")) for w in sg["w"]]
    return _W[c]
def find(c, phrase, after=-1.0):
    W = words(c); p = re.sub(r"[^a-z0-9]", "", phrase.lower())
    for tries in (after, after - 4, -1):
        for i in range(len(W)):
            if W[i]["s"] < tries - .05 or not W[i]["n"] or not p.startswith(W[i]["n"]): continue
            acc = ""; j = i
            while j < len(W) and len(acc) < len(p): acc += W[j]["n"]; j += 1
            if acc == p: return i, j - 1
    raise ValueError(f"{c}: '{phrase}' not found")
def tl(c, t):
    """raw clip time -> body timeline (None when that moment was cut)"""
    for s in SEGS:
        if s["kind"] == "say" and s["clip"] == c and s["a"] - 1e-3 <= t <= s["b"] + 1e-3: return s["t0"] + (t - s["a"])
    return None
def at(c, phrase, after=-1, end=False):
    i, j = find(c, phrase, after); W = words(c)
    t = W[j]["e"] if end else W[i]["s"]; x = tl(c, t)
    if x is None:          # a word sitting just outside a segment edge: use the nearest edge
        best = min((s for s in SEGS if s["kind"] == "say" and s["clip"] == c), key=lambda s: min(abs(s["a"] - t), abs(s["b"] - t)))
        x = best["t0"] if abs(best["a"] - t) < abs(best["b"] - t) else best["t0"] + best["n"] / FPS
    return x
def tag(name):
    s = next(s for s in SEGS if s.get("tag") == name); return s["t0"], s["t0"] + s["n"] / FPS

MED = proj.broll_dir + "/"
import glob
def own(name): return glob.glob(MED + "*/" + name)[0]
# cutaways: (start timeline s, duration s, source)  source = ("broll", key, ss) | ("file", path, ss) | ("pov", clip, pitch, fov)
def cutaways():
    """v2 (Dan 2026-11-16): no stock of places he is not in. Show the real place by turning the 360 camera
    ("turn": from Dan to the view and back, or "look": a held view), keep concept B-roll that can't be mistaken
    for his location (planes, archive, Miami), the real Oriental Pearl Tower he is heading to, and his own B-roll
    for the personal moments in the tunnel. source = ("broll", key, ss) | ("file", path, ss) | ("pov", clip, pitch, fov)
    | ("turn", yaw, pitch, fov) | ("look", yaw0, yaw1, pitch, fov) | ("card", clip, raw_a, yaw, pitch) | ("tunnel", raw_a)"""
    # PROJECT: every cutaway of this video, anchored on spoken words (at) or raw clip times (tl); B-roll keys come from broll_manifest
    C = [
     # Temple: real 360 turns to the place (no stock of a place he is in); concept B-roll added after Dan's OK on the plan
     (tag("ocean")[0], 4.1, ("turn", 76.0, -1.0, 100)),     # the carved arch with the sea and Pattaya beyond (qa/ocean_pano.jpg)
    ]
    C = [c for c in C if c[0] is not None]
    C = [c if len(c) == 4 else c + (False,) for c in C]
    return sorted(C, key=lambda c: c[0])
# beats: name -> (t0, t1, offset Dan to the right third?)
def beats():
    # PROJECT: graphic beat windows (t0, t1, offset Dan?) by name; names must match the beat functions in mg2_build.py (and full_gfx.py)
    B = dict(
     place=(tag("open")[0] + 1.0, tag("open")[0] + 5.5, False),                        # location stamp: SANCTUARY OF TRUTH · PATTAYA, THAILAND
     future=(at("05", "you'll have 10 000 different ideas", 86) - .1, at("05", "worst ones out of all of that", 94, end=True) + .8, False),
    )
    return B
