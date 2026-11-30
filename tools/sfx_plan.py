"""Shared SFX planner for Dan's civilian Shorts (v2, 2026-11-04).
Dan: the pop-in and whoosh were spammed. Now ~12-15 events per Short, each role gets a different sound from his packs
(HUD interface, sci-fi/robotic/futuristic transitions, glitch, risers, soft impacts, bells), never the same sound twice in a row.
Levels are LUFS of each clip before the final -16 LUFS mix (quiet, under the voice)."""
import json, re
from pathlib import Path
ROOT = Path("/Users/aktorking/Downloads/danmejia-engine"); PK = ROOT / "library/sfx_dan/picks"
_CAT = {}
for r in json.load(open(ROOT / "library/sfx_dan/catalog.json")): _CAT.setdefault(r["name"], r)
def F(name):
    r = _CAT[name]; return r["path"], (r.get("rise_end_s") or 0), r["duration_s"]
def P(d, n): return sorted((PK / d).glob(f"*_{n}_*"))[0]
HUD = ["HUD Screen - 01", "HUD Screen - 02", "HUD Screen - 03", "Select - 01", "Select - 02", "Select - 03"]
CARD = ["Future swoosh", "HUD Screen - 02", "Low fly", "Whoosh robotic high fast_BLASTWAVEFX_31991", "dragon-studio-futuristic-transition-499653", "panoramic",
        "Flash digital tune whoosh_BLASTWAVEFX_20045", "CINEMATIC GLITCH (37)", "soulfuljamtracks-glitch-fx-transitions-7-373373", "REVERSE (42)"]
RISER = ["dragon-studio-dramatic-riser-397994", "QUICK RISER (7)", "dragon-studio-cinematic-riser-03-414575"]
HIT = [("p", "impact_hit", 1), ("n", "Future zing"), ("p", "impact_hit", 2), ("p", "impact_hit", 3), ("n", "LOW HORN (39)")]
LEVEL = {"card": -33, "hud": -31, "riser": -33, "hit": -31, "zing": -33, "boot": -31, "swell": -33, "ting": -33}
def plan(cuts, icons, units, BD, seed=0):
    """cuts: [(t, kind, n)] n==3 = card in; icons: [(t0, t1)]; units: units.json list; returns [(file, start_time, lufs, length)]"""
    ev = []
    def add(path, t, lu, ln, pri):
        ev.append([str(path), max(t, 0.0), lu, ln, pri])
    ci = seed
    # bookends
    add(P("swell_pad", 4), 0.05, LEVEL["swell"], 2.4, 9)
    add(F(HUD[0])[0], 0.35, LEVEL["boot"], 1.8, 9)                                   # digital boot-up under the hook
    add(P("ting_ding", 4), BD - 1.3, LEVEL["ting"], 1.5, 9)                          # soft bell as the outro starts
    # cards: group quick bursts, one sound per cluster
    ins = sorted(t for t, k, n in cuts if n == 3); clusters = []
    for t in ins:
        if clusters and t - clusters[-1][-1] < 3.0: clusters[-1].append(t)
        else: clusters.append([t])
    for c in clusters:
        if len(c) >= 3:
            p, rs, d = F(RISER[1]); add(p, c[0] - rs + 0.1, LEVEL["riser"], rs + 0.4, 6)       # riser into a fast montage of cards
        else:
            nm = CARD[ci % len(CARD)]; ci += 3; p, rs, d = F(nm)
            lu = LEVEL["card"] + (3 if "GLITCH" in nm.upper() or "glitch" in nm else 0) - (3 if "GLITCH" in nm.upper() else 0)
            add(p, c[0] - 0.05, lu, min(d, 1.4), 5)
    # icons: HUD select / zing on arrival, riser lead into the first and last
    for i, (t0, t1) in enumerate(icons):
        if i in (0, len(icons) - 1) and len(icons) > 1:
            p, rs, d = F(RISER[(i + seed) % 3]); add(p, t0 - rs + 0.05, LEVEL["riser"], rs + 0.3, 8)
        nm = ["Select - 02", "Future zing", "HUD Screen - 03", "Select - 03"][(i + seed) % 4]; p, rs, d = F(nm)
        add(p, t0, LEVEL["zing"] if "zing" in nm else LEVEL["hud"], 1.3, 7)
    # soft impacts under the hook and three stressed emphasis words
    em = [u for u in units if u.get("emph") and u.get("te")]
    pick = [em[0]] if em else []
    for f in (0.28, 0.52, 0.78):
        if em: pick.append(em[min(int(len(em) * f), len(em) - 1)])
    for k, u in enumerate(pick):
        h = HIT[(k + seed) % len(HIT)]; p = P(h[1], h[2]) if h[0] == "p" else F(h[1])[0]
        add(p, u["te"] - 0.05, LEVEL["hit"], 1.4, 6)
    # spacing: keep the high-priority ones, drop what lands within 0.9 s of a stronger one
    ev.sort(key=lambda e: e[1]); out = []
    for e in sorted(ev, key=lambda e: -e[4]):
        if all(abs(e[1] - o[1]) >= 0.9 for o in out): out.append(e)
    out.sort(key=lambda e: e[1])
    return [(Path(p), t, lu, ln) for p, t, lu, ln, _ in out]
def icons_from(make_dyn_path):
    """read the ICONS = [(name, t0, t1, ...)] line from a project's make_dyn.py"""
    s = open(make_dyn_path).read(); m = re.search(r"^ICONS\s*=\s*(\[.*?\])\s*(#.*)?$", s, re.M)
    return [(i[1], i[2]) for i in eval(m.group(1), {})] if m else []
