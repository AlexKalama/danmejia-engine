"""The 360 angle vocabulary: every angle is a recipe that turns (beat, context) into a reframe.py shot dict.

A shot dict is exactly what the masterpiece pipeline's reframe.py renders (mode dan | fixed | pov, fov0/fov1,
head0/head1, proj, hu0/hu1, keys, look_yaw ...), so a chosen angle drops straight into full/shots.json.

Yaw/pitch convention (reframe.remap): yaw 0 = centre column of the equirect export, +yaw = to the right,
+-180 = the seam; pitch + = up. Dan's own yaw at a time comes from track_all.json (ctx.dan_yaw).
"""
import math

# name: (label, what it does to retention, rule)
ANGLES = {
    "FULL":    ("Full body", "the default, his whole body and the place; 70-80 % of screen time", "Dan centred, horizon flat"),
    "FULL2":   ("Full body, tighter", "same as FULL one scale in, so FULL-to-FULL jump cuts read as a cut", "alternate with FULL"),
    "WIDE":    ("Wide 112", "waist up, face reads better; a size change at every splice", "Dan centred"),
    "MEDIUM":  ("Medium 98", "the closest clean size of the 5.7K sphere: punch-in for a key line", "rare; never CLOSE (blurry)"),
    "PUSH":    ("Slow push-in", "FULL -> tighter over the beat: weight on an insight or emotional line", "one per idea"),
    "PULL":    ("Pull-out reveal", "MEDIUM -> WIDE: opens up to show where he is", "scene openers"),
    "HERO":    ("Hero, sky above", "camera aims above him: buildings, lights and sky over his head", "night skylines, temples"),
    "REVERSE": ("Reverse, what he sees", "180 degrees from Dan: the view he is facing", "after he says look / this / here"),
    "LOOK":    ("Look at the subject", "hard cut to a point of interest in the sphere, slow push", "needs a POI in context.json"),
    "SWING":   ("Swing to subject and back", "one shot: Dan -> the subject -> Dan, smooth and fast", "4-7 s beats with a cue word"),
    "WHIP":    ("Whip pan", "fast directional-blur turn from Dan to the subject, then hold", "transitions, beat-synced SFX"),
    "PLANET":  ("Tiny planet spin", "the whole sphere as a little planet, slow spin", "openers / scene changes, max 1 per 2 min"),
    "THIRDS":  ("Rule of thirds", "Dan on the left third, the place fills the right two thirds", "breaks the centred rule: reveals only"),
    "AHEAD":   ("Ahead / walking POV", "the direction of travel, no Dan", "walking, rides"),
}

SIZE = {"WIDE": 112, "MEDIUM": 98, "HERO": 108, "THIRDS": 116}


def build(angle, beat, ctx, poi=None):
    """Shot dict for one beat. beat: {clip, a, n}; ctx: Context; poi: {yaw, pitch, name} or None."""
    base = {"clip": beat["clip"], "a": beat["a"], "n": beat["n"], "angle": angle}
    dan = ctx.dan_yaw(beat["clip"], beat["a"] + beat["n"] / 60.0)
    p = poi or {"yaw": dan + 180.0, "pitch": 4.0, "name": "reverse"}
    if angle in ("FULL", "FULL2"):
        hu = 2.62 if angle == "FULL" else 2.36
        return {**base, "mode": "dan", "proj": "stereo", "fov0": 0, "fov1": 0, "hu0": hu, "hu1": hu - 0.06,
                "head0": .36, "head1": .36, "ease": [0, 1], "size": "FULL"}
    if angle in ("WIDE", "MEDIUM"):
        f = SIZE[angle]
        return {**base, "mode": "dan", "fov0": f, "fov1": f - 3, "head0": .38, "head1": .38, "ease": [0, 1],
                "glide": True, "tight": .35, "size": angle}
    if angle == "PUSH":
        return {**base, "mode": "dan", "proj": "stereo", "fov0": 0, "fov1": 0, "hu0": 2.62, "hu1": 2.25,
                "head0": .36, "head1": .36, "ease": [0, 1], "size": "FULL", "lag": 12.0}   # tighter frame, tighter follow
    if angle == "PULL":
        return {**base, "mode": "dan", "fov0": 100, "fov1": 112, "head0": .38, "head1": .36, "ease": [0, 1],
                "glide": True, "tight": .35, "size": "WIDE"}
    if angle == "HERO":
        return {**base, "mode": "dan", "fov0": 108, "fov1": 104, "head0": .6, "head1": .6, "ease": [0, 1],
                "glide": True, "tight": .35, "size": "WIDE"}
    if angle == "THIRDS":
        f = SIZE["THIRDS"]
        side = 1 if ((p["yaw"] - dan + 180) % 360 - 180) > 0 else -1    # the place goes on the side it really is
        return {**base, "mode": "dan", "fov0": f, "fov1": f, "head0": .38, "head1": .38, "ease": [0, 1],
                "glide": True, "dyaw0": side * 0.2 * f, "dyaw1": side * 0.2 * f, "size": "WIDE"}
    if angle == "REVERSE":   # the way he is facing (his smoothed heading + 180), one direction for the beat, slow push
        return {**base, "mode": "pov", "pitch": 3.0, "fov": 100, "size": "VIEW"}
    if angle == "AHEAD":
        return {**base, "mode": "pov", "pitch": 0.0, "fov": 100, "size": "VIEW"}
    if angle == "LOOK":
        return {**base, "mode": "fixed", "yaw0": p["yaw"] - 2, "yaw1": p["yaw"] + 2, "pitch": p["pitch"],
                "fov0": 94, "fov1": 88, "ease": [0, 1], "size": "VIEW", "poi": p.get("name")}
    if angle == "SWING":
        T = beat["n"] / 30.0; d = (p["yaw"] - dan + 180) % 360 - 180
        out_t, back_t = min(1.2, T * .2), max(T - 2.2, T * .6)      # slow, held look in the middle
        return {**base, "mode": "dan", "fov0": 108, "fov1": 104, "head0": .38, "head1": .38, "ease": [0, 1],
                "tight": .35, "size": "WIDE", "look_yaw": dan + d, "look_pitch": p["pitch"], "poi": p.get("name"),
                "keys": [[0, 0, 0], [out_t, 0, 0], [out_t + 1.0, 0, 1], [back_t, 0, 1], [back_t + 1.0, 0, 0]]}
    if angle == "WHIP":   # on Dan (tracked) for the first moment, then a fast blurred whip to the subject and hold
        T = beat["n"] / 30.0; t0 = min(.6, T * .18)
        return {**base, "mode": "dan", "fov0": 106, "fov1": 96, "head0": .38, "head1": .38, "ease": [0, 1], "tight": .35,
                "size": "VIEW", "look_yaw": p["yaw"], "look_pitch": p["pitch"], "poi": p.get("name"),
                "keys": [[0, 0, 0], [t0, 0, 0], [t0 + .35, 0, 1]]}
    if angle == "PLANET":
        return {**base, "mode": "fixed", "yaw0": dan, "yaw1": dan + 70, "pitch": -90.0, "proj": "stereo",
                "fov0": 250, "fov1": 220, "ease": [0, 1], "size": "PLANET"}
    raise KeyError(angle)


def size_of(angle):
    return {"FULL": "FULL", "FULL2": "FULL2", "PUSH": "FULL", "WIDE": "WIDE", "PULL": "WIDE", "HERO": "WIDE",
            "THIRDS": "WIDE", "SWING": "WIDE", "MEDIUM": "MEDIUM"}.get(angle, "VIEW")


def wrap(a):
    return (a + 180) % 360 - 180


def deg(x):
    return math.degrees(x)
