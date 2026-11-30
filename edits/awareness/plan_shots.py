"""Shot list for the body: Dan on camera in the DAN windows, calm B-roll everywhere else. Cuts only at phrase gaps (never inside a word),
B-roll never repeats, clip picked by the theme of that passage, cut lengths 7-26 s (long and slow during silent breathing)."""
import json, random, re
c = json.load(open("cut.json")); W = c["words"]; DUR = c["dur"]; SP = c["spans"]
M = json.load(open("broll/manifest.json")); K = json.load(open("key_windows.json"))
PROBE = json.load(open("broll_probe.json"))
BAD = {"sb6996088", "lib354253456", "sb352765189"}          # choppy / jumpy / low-fps sources found in QA
def fps_of(m):
    r = PROBE.get(m["id"], ["", "", "", "30/1"])[3]
    try: a, b = r.split("/"); return float(a) / float(b)
    except Exception: return 30.0
M = [m for m in M if m["category"] != "body_scan_relaxation_light" and m["id"] not in BAD and not any(k in m["desc"].lower() for k in ("nebula", "milky way", "night sky", "aura"))]   # Dan: black / CGI-on-black backgrounds do not look good
rnd = random.Random(11)
def to_body(src):
    for s in SP:
        if s["a"] - 1e-6 <= src <= s["b"] + 1e-6: return s["t0"] + src - s["a"]
    raise SystemExit(f"src {src} not in cut")
# gaps between words (body time): midpoint of each gap >= 0.25 s
gaps = []
for a, b in zip(W, W[1:]):
    if b["start"] - a["end"] >= 0.25: gaps.append((a["end"] + b["start"]) / 2)
gaps = sorted(set(gaps + [s["t0"] for s in SP[1:]]))
def snap(t, lim=3.5):
    g = min(gaps, key=lambda x: abs(x - t)); return g if abs(g - t) <= lim else t
def dan_edge(a, b):
    """Dan's window = from just before his first word of the passage to just after its last word (so a silent breathing pause before it stays B-roll)"""
    ws = [w for w in W if a - 0.01 <= w["start"] and w["end"] <= b + 0.6]
    s0 = 0.0 if a <= 1.0 else max(ws[0]["start"] - 0.35, 0); e0 = DUR if b >= DUR - 0.01 else ws[-1]["end"] + 0.55
    return s0, e0
DAN = [dan_edge(a, b) for a, b, z in K["dan"]]; DANZ = [z for a, b, z in K["dan"]]
# theme per B-roll stretch (src start,src end) -> preferred categories
THEMES = [   # (src start, src end, preferred categories)
 (0, 85.0,  ["gratitude_smile_warm_connection", "people_meditating_indoors_home", "nature_forest"]),
 (85.0, 125.8, ["people_meditating_indoors_home", "people_meditating_outdoors"]),
 (125.8, 185.0, ["breathing_closeups", "people_meditating_outdoors", "breathing_closeups"]),
 (185.0, 346.6, ["nature_ocean_waves_beach", "nature_mountain_lake_river", "people_meditating_outdoors", "sunrise_sunset_golden_light", "nature_ocean_waves_beach"]),
 (346.6, 420.0, ["sky_clouds_stars", "nature_forest", "nature_waterfall_rain_leaves", "sky_clouds_stars"]),
 (420.0, 606.2, ["sunrise_sunset_golden_light", "breathing_closeups", "nature_forest", "body_scan_relaxation_light", "sunrise_sunset_golden_light"]),
 (606.2, 776.5, ["sunrise_sunset_golden_light", "walking_calm_nature_person_from_behind", "nature_forest", "nature_ocean_waves_beach", "candles_incense_temple_buddha_bell_bowl", "sunrise_sunset_golden_light", "nature_waterfall_rain_leaves"]),
 (776.5, 819.0, ["smile_people"]),
 (819.0, 2000, ["nature_forest", "candles_incense_temple_buddha_bell_bowl", "breathing_closeups", "nature_waterfall_rain_leaves"]),
]
def src_of(t):
    for s_ in SP:
        if s_["t0"] - 1e-6 <= t <= s_["t0"] + s_["b"] - s_["a"] + 1e-6: return s_["a"] + t - s_["t0"]
def cats_at(t):
    x = src_of(t)
    for a_, b_, cats_ in THEMES:
        if a_ <= x < b_: return cats_
    return THEMES[-1][2]
cards = K["cards"]
def card_busy(t): return any(x["a"] - 0.2 <= t <= x["b"] + 0.2 for x in cards)
used = set(); shots = []; cat_i = {}
def pick(cats, L, k):
    """best unused clip: category by rotation, long enough at speed >= 0.7, alternate people / no-people"""
    for off in range(len(cats) * 3):
        cat = cats[(k + off) % len(cats)]
        cand = [m for m in M if m["category"] == cat and m["id"] not in used and m["dur"] / 1.0 >= L * 0.7 and m["w"] >= 1920]
        if cand:
            cand.sort(key=lambda m: (abs(m["dur"] - L * 1.05), m["id"])); return cand[0]
    cand = [m for m in M if m["id"] not in used and m["dur"] >= L * 0.7]
    return sorted(cand, key=lambda m: abs(m["dur"] - L))[0]
stretches = []; prev = 0.0
for a, b in DAN:
    if a - prev > 0.5: stretches.append((prev, a))
    prev = b
if DUR - prev > 0.5: stretches.append((prev, DUR))
for si, (t0, t1) in enumerate(stretches):
    t = t0; stretch = []
    while t < t1 - 0.5:
        silent = not any(t <= w["start"] <= t + 6 for w in W)
        tgt = rnd.uniform(14, 24) if silent else rnd.uniform(9, 17)
        if card_busy(t): tgt = rnd.uniform(8, 11)
        nxt = t + tgt
        if t1 - nxt < 8: nxt = t1
        else: nxt = snap(nxt, 2.5)
        stretch.append((t, min(nxt, t1))); t = min(nxt, t1)
    for k, (a, b) in enumerate(stretch):
        L = b - a; cats = cats_at((a + b) / 2); m = pick(cats, L, k + si); used.add(m["id"])
        sp = 1.0 if m["dur"] >= L + 0.3 else max(0.6, m["dur"] / (L + 0.3))
        shots.append(dict(t0=round(a, 3), t1=round(b, 3), type="broll", src_fps=round(fps_of(m), 3), id=m["id"], path=m["path"], cat=m["category"], speed=round(sp, 3), subject_x=m.get("subject_x", 0.5), desc=m["desc"], dur=m["dur"]))
for (a, b), z in zip(DAN, DANZ): shots.append(dict(t0=round(a, 3), t1=round(b, 3), type="dan", zoom=z))
shots.sort(key=lambda s: s["t0"])
# coverage check
t = 0.0; bad = []
for s in shots:
    if abs(s["t0"] - t) > 0.02: bad.append((round(t, 2), s["t0"]))
    t = s["t1"]
if abs(t - DUR) > 0.05: bad.append(("end", round(t, 2), round(DUR, 2)))
json.dump(shots, open("shots.json", "w"), indent=1)
nb = [s for s in shots if s["type"] == "broll"]
print("shots", len(shots), "broll", len(nb), "broll s", round(sum(s["t1"] - s["t0"] for s in nb)), "dan s", round(sum(s["t1"] - s["t0"] for s in shots if s["type"] == "dan")), "uncovered:", bad)
for s in shots: print(f'{s["t0"]:7.1f}-{s["t1"]:7.1f} {s["type"]:5s} {s.get("cat","")[:28]:28s} sp={s.get("speed","")} {s.get("desc","")[:50]}')
