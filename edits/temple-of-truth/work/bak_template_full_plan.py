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
     (at("06", "and it looks amazing", 30) - .1, 3.0, ("card", "12", 41.0, -15.0, 0.0)),   # foreshadow: the real ride, in a card on white mesh
     (at("07", "I can breathe", 49) - .2, 3.0, ("turn", -42.0, 4.0, 96)),            # the real Waibaidu bridge beside him
     (at("07", "how they did it before", 62), 3.0, ("broll", "old_travel_100yrs", 2.0)),
     (at("07", "it's 12 hours in a plane", 115), 2.6, ("broll", "plane_above_clouds_window", 1.0)),
     (at("07", "probably I will be sleeping", 140), 3.0, ("broll", "sleeping_on_plane", 1.0)),
     (at("07", "this is probably the gods taking you", 159), 3.2, ("broll", "ancient_people_sky", 1.0)),
     (at("07", "taking our airplane crossing continents", 173), 3.0, ("broll", "plane_above_clouds_exterior", 3.0)),
     (at("07", "complaining about the weather", 187), 2.8, ("broll", "rain_window", 4.3)),
     (at("07", "you get to use your body", 220), 3.2, ("pov", "07", 3.0, 100)),
     (at("07", "I get to see", 229), 3.4, ("turn", -150.0, 3.0, 92)),               # the real Pudong skyline behind him
     # v2j (Dan: "better when the camera was looking away from me while paying - frame it well, no glitches or cuts"): ONE continuous held view
     # of the stall from the first word to the end of the payment - stall edge on the left third, the seller in the right third, the Bund behind;
     # world-fixed direction with a slow push-in (no pan, no cut, picture read continuously from the raw so nothing jumps at the audio splices)
     (tl("08", 39.72), tl("08", 61.58) - tl("08", 39.72), ("turn", 46.0, -15.0, 98, 42.0, 90), True),
     (at("08", "you can use your u.s credit card", 84), 3.0, ("broll", "credit_card_phone", 0.4)),
     (at("08", "you see all these architecture", 144), 4.2, ("turn", 30.0, 7.0, 92)),     # the real Bund buildings
     (at("09", "this is the entrance", 5) - .3, 3.4, ("turn", 122.0, 6.0, 100), True),         # the tunnel entrance sign on the building
     (at("09", "This is how it looks.", 18) - .2, 3.0, ("turn", -168.0, -6.0, 100)),   # v2d: other side of the lens - escalator, lit walls, big screen (no Dan)
     (at("09", "actually go to the tower", 27), 2.4, ("broll", "oriental_pearl_tower_day", 2.0)),
     (at("11", "This is like an underwater tunnel", 10), 3.4, ("tunnel", 40.0)),         # the real tunnel ahead, not stock
     (at("13", "about to go up to the tower", 4), 2.8, ("broll", "oriental_pearl_tower_day", 8.0)),
     (at("03", "Just look at these little streets.", 0), 2.6, ("pov", "03", 2.0, 96)),
     (at("03", "you can get mate one", 38), 2.6, ("broll", "food_delivery_scooter", 3.0)),
     (at("03", "look at the moon", 44), 2.4, ("pov", "03", 28.0, 96)),
     (at("03", "yuan garden", 72), 3.4, ("broll", "yuyuan_night_a", 2.0)),
     (at("02", "Just look at this.", 5), 2.4, ("pov", "02", 4.0, 96)),
     (at("02", "the lights are always on point", 12), 3.0, ("pov", "02", 8.0, 98)),
     (at("01", "i live in miami", 34), 3.0, ("broll", "miami_skyline", 3.0)),
     (at("04", "These people know how to use the LED lights", 4), 3.0, ("pov", "04", 8.0, 98)),
     (at("04", "there is a lot of cameras everywhere", 109), 3.0, ("broll", "security_cameras", 0.5)),
     (at("04", "a hundred years ago they were like a poor country", 186), 3.4, ("broll", "city_growth_timelapse", 2.0)),
     (tl("04", 215.70), 2.6, ("turn", -115.0, 8.0, 100)),   # v2d: "look at this mall, it's just so beautiful" - the lit street and pavilion, held steady
    ]
    # PROJECT: Shanghai-only block (clip 12 tunnel ride light show); delete for other videos
    # the tunnel ride (v2d, Dan 2026-11-17): the camera facing Dan leads (~60 %), the light show - centred down the tunnel - takes ~40 %.
    # The light show covers exactly where the car is black (raw 72.5-83.6 and 114.5-155: Dan unreadable); one short insert in each lit Dan stretch.
    T = lambda a: tl("12", a)
    def chain(t, parts):
        out = []
        for d, src in parts: out.append((t, d, ("tunnel", src), True)); t += d
        return out
    if T(72.54) is not None:
        C += chain(T(72.54), [(3.7, 20.0), (3.7, 88.0), (T(83.57) - T(72.54) - 7.4, 92.0)])
        C += [(T(98.0), 3.2, ("tunnel", 96.5), True)]
        d2 = (T(144.01) + (155.0 - 144.01)) - T(114.54)
        C += chain(T(114.54), [(d2 / 9, src) for src in (100.5, 104.5, 138.0, 144.0, 148.0, 162.0, 166.0, 170.0, 174.0)])
        C += [(T(183.15), 3.4, ("tunnel", 178.0), True)]
    C = [c for c in C if c[0] is not None]
    C = [c if len(c) == 4 else c + (False,) for c in C]
    return sorted(C, key=lambda c: c[0])
# beats: name -> (t0, t1, offset Dan to the right third?)
def beats():
    # PROJECT: graphic beat windows (t0, t1, offset Dan?) by name; names must match the beat functions in mg2_build.py (and full_gfx.py)
    B = dict(
     days=(at("05", "I have 30 days here", 35), at("05", "one week here", 37, end=True) + .8, True),
     route=(at("06", "so right now I'm walking to a tunnel", 19) + .3, at("06", "sightseeing tunnel", 27, end=True) + 1.2, True),
     amap=(at("07", "another application called Amaps", 13), at("07", "order Uber from A-Maps", 26, end=True) + .8, True),
     witchcraft=(at("07", "this is witchcraft", 155) - .25, at("07", "this is witchcraft", 155, end=True) + 1.6, True),
     dallas=(at("07", "because I'm going from Shanghai to Dallas", 123), at("07", "and it's 12 hours", 126, end=True) + .9, True),
     getto=(at("07", "you don't have to do things", 202) - .2, at("07", "you get to do things", 203, end=True) + 1.4, True),
     alipay=(at("08", "the only thing you have to do", 60), at("08", "put your ID", 76, end=True) + 1.2, True),
     fee3=(at("08", "they usually try charge three percent", 91), at("08", "you're somewhere else", 96, end=True) + .5, True),
     tip=(at("08", "the only tip that i can give you", 119), at("08", "split the payments", 135, end=True) + 1.6, True),
     tunnel=(at("09", "this is the entrance", 5) - .1, at("09", "this is the entrance", 5) + 3.4, False),
     price=(at("10", "It is only 50 yuan to go", 2), at("10", "one way", 9, end=True) + 1.0, True),
     bestfriend=(at("12", "your own best friend", 81) - .25, at("12", "you don't need anybody else", 83, end=True) + .6, True),
     tower=(at("13", "So, we just crossed the tunnel,", 0) + .2, at("13", "So, we just crossed the tunnel,", 0) + 3.6, False),
     list24=(at("13", "just coming here to the tower", 37), at("13", "doing this", 53, end=True) + .8, True),
     night=(at("01", "So, today is another beautiful day", 2) + .2, at("01", "So, today is another beautiful day", 2) + 3.8, False),
     honest=(at("04", "what's been the negatives", 10) - .1, at("04", "what's been the negatives", 10) + 3.2, False),
     cta=(at("04", "if you guys have any questions about China", 221), at("04", "experience in China", 224, end=True) + 1.2, False),
    )
    return B
