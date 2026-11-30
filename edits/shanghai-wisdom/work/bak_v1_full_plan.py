"""Picture plan shared by the shot builder and the graphics: B-roll cutaways and graphic beats, anchored on words
in the raw transcripts and mapped onto the body timeline through full/edl.json."""
import json, re
FPS = 30000 / 1001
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

MED = "/Users/aktorking/Documents/DAN FREE MIND HUB/DAN BROLL (Drive)/"
import glob
def own(name): return glob.glob(MED + "*/" + name)[0]
# cutaways: (start timeline s, duration s, source)  source = ("broll", key, ss) | ("file", path, ss) | ("pov", clip, pitch, fov)
def cutaways():
    C = [
     (at("05", "for you to be escaping it", 74), 3.2, ("broll", "walking_free", 1.0)),
     (at("06", "and it looks amazing", 30), 2.4, ("broll", "light_tunnel_abstract", 2.0)),
     (at("07", "I can breathe", 49), 3.4, ("broll", "waibaidu_bridge", 4.0)),
     (at("07", "how they did it before", 62), 3.0, ("broll", "old_travel_100yrs", 2.0)),
     (at("07", "it's 12 hours in a plane", 115), 2.6, ("broll", "plane_above_clouds_window", 1.0)),
     (at("07", "probably I will be sleeping", 140), 3.0, ("broll", "sleeping_on_plane", 1.0)),
     (at("07", "this is probably the gods taking you", 159), 3.2, ("broll", "ancient_people_sky", 1.0)),
     (at("07", "taking our airplane crossing continents", 173), 3.0, ("broll", "plane_above_clouds_exterior", 3.0)),
     (at("07", "complaining about the weather", 187), 2.8, ("broll", "rain_window", 4.3)),
     (at("07", "you get to use your body", 220), 3.2, ("pov", "07", 3.0, 100)),
     (at("07", "I get to see", 229), 3.6, ("broll", "pudong_skyline_day", 4.0)),
     (tl("08", 41.0), 9.0, ("pov", "08", -20.0, 100)),
     (tl("08", 41.0) + 9.0, tl("08", 60.4) - tl("08", 41.0) - 9.0, ("pov", "08", -15.0, 94)),
     (at("08", "you can use your u.s credit card", 84), 3.0, ("broll", "credit_card_phone", 0.4)),
     (at("08", "you see all these architecture", 144), 4.0, ("broll", "bund_architecture", 2.0)),
     (at("07", "let's see how it goes", 245), 1.6, ("broll", "tunnel_entrance_or_metro", 0.5)),
     (at("09", "This is how it looks.", 18), 1.4, ("pov", "09", 0.0, 96)),
     (at("09", "actually go to the tower", 27), 2.4, ("broll", "oriental_pearl_tower_day", 2.0)),
     (at("11", "This is like an underwater tunnel", 10), 3.4, ("broll", "underwater_tunnel", 3.0)),
     (at("13", "about to go up to the tower", 4), 2.8, ("broll", "oriental_pearl_tower_day", 8.0)),
     (at("03", "Just look at these little streets.", 0), 2.6, ("pov", "03", 2.0, 96)),
     (at("03", "you can get mate one", 38), 2.6, ("broll", "food_delivery_scooter", 3.0)),
     (at("03", "look at the moon", 44), 2.4, ("pov", "03", 28.0, 96)),
     (at("03", "really luxury chinese cars", 64), 2.6, ("broll", "luxury_ev_night", 2.0)),
     (at("03", "yuan garden", 72), 3.4, ("broll", "yuyuan_night_a", 2.0)),
     (at("02", "Just look at this.", 5), 2.4, ("pov", "02", 4.0, 96)),
     (at("02", "the lights are always on point", 12), 3.2, ("broll", "zigzag_bridge_night", 0.2)),
     (at("02", "the subway works perfectly", 29), 3.4, ("broll", "shanghai_metro_train", 12.0)),
     (at("01", "i live in miami", 34), 3.0, ("broll", "miami_skyline", 3.0)),
     (at("01", "so organized", 45), 3.0, ("broll", "yuyuan_night_b", 0.5)),
     (at("04", "These people know how to use the LED lights", 4), 3.0, ("broll", "led_buildings_night", 0.0)),
     (at("04", "they love like crowded places", 54), 3.0, ("broll", "night_street_neutral", 1.0)),
     (at("04", "there is a lot of cameras everywhere", 109), 3.0, ("broll", "security_cameras", 0.5)),
     (at("04", "their transportation is pretty cheap", 138), 2.4, ("broll", "shanghai_metro_train", 18.0)),
     (at("04", "cheap food in the street", 143), 3.0, ("broll", "street_food", 1.0)),
     (at("04", "a hundred years ago they were like a poor country", 186), 3.4, ("broll", "city_growth_timelapse", 2.0)),
     (at("04", "the kind of work ethic", 197), 3.0, ("broll", "office_lights_work", 2.0)),
    ]
    # the tunnel talk: where the car goes dark, the lit tunnel ahead (from the bright moments of the ride), the real tunnel
    # and Dan's own meditation shots carry the picture; force=True lets these sit under the BEST FRIEND type
    T = lambda a: tl("12", a)
    C += [
     (T(72.56), 4.4, ("broll", "light_tunnel_abstract", 0.5), True),
     (T(77.03), 4.0, ("tunnel", 88.0), True),
     (T(81.03), 3.6, ("tunnel", 92.0), True),
     (T(84.63), 3.4, ("tunnel", 96.0), True),
     (T(110.0), 4.4, ("tunnel", 100.5), True),
     (T(114.4), 3.1, ("file", own("E0010017.MP4"), 9.3), True),
     (T(118.8), 3.7, ("tunnel", 164.0), True),
     (T(122.5), 3.6, ("broll", "light_tunnel_abstract", 3.0), True),
     (T(126.1), 3.5, ("file", own("E0010005.MP4"), 3.0), True),
     (T(129.6), 3.4, ("broll", "light_tunnel_abstract", 19.95), True),
     (T(133.0), 4.0, ("tunnel", 170.0), True),
     (T(137.0), 4.0, ("file", own("A0010065.MP4"), 4.0), True),
     (T(141.0), 5.0, ("tunnel", 176.0), True),
     (T(152.0), 4.0, ("tunnel", 104.0), True),
     (T(168.5), 3.8, ("file", own("A0010046.MP4"), 4.9), True),
     (T(175.8), 3.0, ("file", own("C2-3935.MP4"), 2.0), True),
     (T(183.15), 4.2, ("tunnel", 172.0), True),
     (T(187.4), 4.6, ("broll", "light_tunnel_abstract", 24.4), True),
     (T(192.0), 4.0, ("tunnel", 100.0), True),
     (T(196.0), 3.53, ("tunnel", 106.5), True),
    ]
    C = [c if len(c) == 4 else c + (False,) for c in C]
    return sorted(C)
# beats: name -> (t0, t1, offset Dan to the right third?)
def beats():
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
