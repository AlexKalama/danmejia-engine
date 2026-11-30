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
    IPH = "/Users/aktorking/Documents/DAN FREE MIND HUB/CLAUDE EDIT RAW FILES/Temple of Truth - Anxiety Conversation with Ash/IPHONE MOV/"
    OWN = "/Users/aktorking/Documents/DAN FREE MIND HUB/DAN BROLL (Drive)/DAY 1 B-ROLL/"
    C = [
     # Temple: the real place (iPhone 4K clips of this temple + 360 turns), Dan's own meditation footage once (memory: sparingly)
     (at("05", "explore a beautiful temple here in Thailand", 4) + .2, 3.0, ("file", IPH + "IMG_0219.MOV", 1.0), True),     # the temple by the sea
     (tag("ocean")[0], 2.7, ("turn", 76.0, -1.0, 100)),      # r3 (Dan 0:41 "better framing in the ocean part"): only the steady arch view, before the pillar drifts in                                                                  # the carved arch with the sea and Pattaya beyond (qa/ocean_pano.jpg)
     (at("05", "museum of truth", 43) - .4, 3.0, ("file", IPH + "IMG_0234.MOV", 2.0)),
     (tl("05", 83.15), 1.7, ("file", IPH + "IMG_0219.MOV", 6.5), True),     # r6 (Dan 1:40): the stick whips round while Ash talks (raw 83.15-84.85) - a held temple shot instead
     (tl("05", 224.3), 2.5, ("file", IPH + "IMG_0249.MOV", 2.0), True),     # r4 (Dan 3:50): the selfie stick whips round (raw 224.3-226.8) - a held shrine shot instead of the swing                                   # the carved facade
     (at("05", "The first truth is that everything is impermanent", 379) - .1, 2.9, ("file", IPH + "IMG_0256.MOV", 0.05), True),   # the carved ceiling under TRUTH 01
     (at("06", "you meditate every single day", 216), 3.2, ("file", OWN + "E0010017.MP4", 9.4)),                          # Dan meditating (own B-roll)
     (at("03", "This temple is made from different traditions", 54) - .1, 3.0, ("file", IPH + "IMG_0238.MOV", 1.0), True),      # carving close-up
     (at("08", "another beautiful day to train your mind", 6), 3.0, ("file", IPH + "IMG_0248.MOV", 2.0)),                # the shrine
    ]
    C = [c for c in C if c[0] is not None]
    C = [c if len(c) == 4 else c + (False,) for c in C]
    return sorted(C, key=lambda c: c[0])
# beats: name -> (t0, t1, offset Dan to the right third?)
def beats():
    # PROJECT: graphic beat windows (t0, t1, offset Dan?) by name; names must match the beat functions in mg2_build.py (and full_gfx.py)
    B = dict(
     # name=(t0, t1, opaque?)  opaque = full-frame explainer that replaces the picture (voice carries on); else an alpha overlay
     place=(tag("open")[0] + 1.0, tag("open")[0] + 5.5, False),                                     # SANCTUARY OF TRUTH stamp
     ash=(at("05", "i think anxiety is for the future", 67) - .1, at("05", "i think anxiety is for the future", 67) + 4.4, False),   # lower third: ASH
     future=(at("05", "you'll have 10 000 different ideas", 86) - .1, at("05", "worst ones out of all of that", 94, end=True) + .8, True),
     lion=(at("05", "We're not running from a lion", 141) - .1, at("05", "staying alive all day", 144, end=True) + .6, True),
     energy=(at("05", "your energy flows where attention goes", 167) - .1, at("05", "your energy flows where attention goes", 167, end=True) + 1.4, False),
     excite=(at("05", "do you understand the difference between anxiety and excitement", 207) - .1, at("05", "around the feeling", 216, end=True) + .8, True),
     body=(at("05", "anxiety is your heart races up", 277) - .1, at("05", "slow your breath down", 285, end=True) + .8, True),
     arising=(at("05", "say anxiety is arising", 313) - .1, at("05", "say anxiety is arising", 313, end=True) + 2.0, False),
     truth1=(at("05", "The first truth is that everything is impermanent", 379) - .1, at("05", "Everything is constantly changing", 382, end=True) + .6, False),
     punish=(at("05", "The only reason it gets worse", 411) - .1, at("05", "people punish themselves", 413, end=True) + 1.2, False),
     truth2=(tag("truth2")[0] + .2, tag("truth2")[0] + 7.4, False),
     truth3=(tag("truth3")[0] + .2, tag("truth3")[0] + 5.0, False),
     bike=(at("05", "You don't learn to ride a bike straight away", 490) - .1, at("05", "every single day", 497, end=True) + .8, True),
     anchor=(at("05", "the breath is that anchor", 533) - .1, at("05", "the breath is that anchor", 533) + 5.5, False),
     storm=(at("06", "Most people, what they're doing is they're constantly running", 87) - .1, at("06", "keep moving past you", 103, end=True) + .8, True),
     toolbox=(at("06", "the breathing is not working", 131) - .1, at("06", "just be the observer", 142, end=True) + 1.2, True),
     kid=(at("06", "like it's a little kid", 194) - .1, at("06", "looking for for support", 196, end=True) + 1.2, False),
     truth4=(tag("truth4")[0], tag("truth4")[0] + 6.6, False),      # r3: truth 4 now opens on "The fourth" at the cut
     quote=(at("06", "eleanor roosevelt says", 335) - .1, at("06", "without your consent", 338, end=True) + 2.2, True),
     control=(at("07", "you control what you can control", 61) - .1, at("07", "surrender to life", 69, end=True) + .8, True),
     heart=(at("07", "are you in control of your heart", 78) - .1, at("07", "your heart beat", 86, end=True) + .8, True),
     truth5=(tag("truth5")[0] + .2, tag("truth5")[0] + 5.8, False),
     disclaimer=(at("07", "people have been able to heal themselves", 229) - .4, at("07", "people have been able to heal themselves", 229) + 10.0, False),
     cta=(at("08", "if you like this content", 19) - .6, at("08", "see you in the next one", 24, end=True) + 1.0, False),     # r4 (Dan 22:01): subscribe + like card, top-left band
     breathkey=(at("07", "But the breath is the key", 359) - .1, at("07", "gonna change your fucking life", 365, end=True) + 1.6, False),
    )
    return B
