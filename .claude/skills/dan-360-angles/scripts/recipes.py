"""Editing recipes for the Angle Studio: pace x camera x cut = 100 ways to edit the same 360 passage.

pace    how long a shot holds (beat length) and how often the camera may make a motivated move
camera  which moves the suggester may use (the rest stay on the board as options)
cut     which beats make the edit and in what order (the "clipping" criterion)

Recipe id: "<pace>-<camera>-<cut>", e.g. "calm-reveal-full" (the house default, Dan 2026-11-20: still and
composed, because the engine adds captions, graphics, B-roll and zooms on top).
"""

PACE = {   # lo/hi: beat length in s; gap: min s between motivated moves (0 = any beat, but never two in a row)
    "still":  {"lo": 6.0, "hi": 10.0, "gap": 30.0, "label": "Still",  "note": "long holds, almost no moves"},
    "calm":   {"lo": 4.0, "hi": 8.0,  "gap": 20.0, "label": "Calm",   "note": "the house default: one move per ~20 s"},
    "steady": {"lo": 3.2, "hi": 6.5,  "gap": 12.0, "label": "Steady", "note": "a move every ~12 s"},
    "lively": {"lo": 2.4, "hi": 5.0,  "gap": 6.0,  "label": "Lively", "note": "hooks, montages, fast Shorts"},
    "hyper":  {"lo": 1.6, "hi": 3.5,  "gap": 0.0,  "label": "Hyper",  "note": "trailer energy, test only"},
}

CAMERA = {  # moves the suggester may pick, in priority order (SWING/LOOK/WHIP need a point of interest)
    "quiet":   {"moves": [], "label": "Quiet", "note": "sizes only: FULL / FULL2 / WIDE, no moves"},
    "reveal":  {"moves": ["PULL", "PUSH"], "label": "Reveal", "note": "pull-out reveals on openers, slow push on insights"},
    "subject": {"moves": ["SWING", "PULL", "LOOK", "PUSH"], "label": "Subject", "note": "turns the 360 to what he talks about"},
    "dynamic": {"moves": ["WHIP", "SWING", "PLANET", "PULL", "PUSH", "LOOK", "REVERSE", "HERO"], "label": "Dynamic",
                "note": "whips, tiny planet, reverse: the full toolbox"},
}

CUT = {
    "full":   {"label": "Full passage", "note": "every beat in story order"},
    "hook":   {"label": "Hook first", "note": "the strongest beat jumps to the front as a cold open, then the story"},
    "best60": {"label": "Best 60 s", "note": "highest-scoring beats in story order, up to 60 s"},
    "best30": {"label": "Best 30 s", "note": "highest-scoring beats in story order, up to 30 s"},
    "places": {"label": "Places", "note": "only the beats where he shows or names a place"},
}

DEFAULT = "calm-reveal-full"
PRESETS = [  # a short list the Studio offers before the full grid
    ("calm-reveal-full", "House calm: still, two reveals, whole story"),
    ("still-quiet-full", "Stillest: sizes only, long holds"),
    ("calm-subject-full", "Calm + show what he talks about"),
    ("steady-subject-hook", "Hook first, a bit more movement"),
    ("lively-dynamic-best30", "30 s Short energy"),
    ("calm-reveal-best60", "60 s best-of, calm"),
]


def all_ids():
    return [f"{p}-{c}-{k}" for p in PACE for c in CAMERA for k in CUT]


def parse(rid):
    p, c, k = rid.split("-")
    if p not in PACE or c not in CAMERA or k not in CUT:
        raise ValueError(f"unknown recipe {rid!r}")
    return p, c, k


def label(rid):
    p, c, k = parse(rid)
    return f"{PACE[p]['label']} · {CAMERA[c]['label']} · {CUT[k]['label']}"


def describe(rid):
    p, c, k = parse(rid)
    return f"{PACE[p]['note']}; {CAMERA[c]['note']}; {CUT[k]['note']}"


def catalog():
    return {"pace": PACE, "camera": CAMERA, "cut": CUT, "default": DEFAULT, "presets": PRESETS, "count": len(all_ids())}
