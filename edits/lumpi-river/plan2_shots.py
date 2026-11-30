"""v2 picture plan on cut2.json: motion-graphic beats tied to spoken words, B-roll by passage meaning, talk shots cutting on the editorial splices (framing ladder + slow pushes)."""
import json, random, os, re
random.seed(23)
c = json.load(open("cut2.json")); W = c["words"]; SP = c["spans"]; DUR = c["dur"]; FPS = 30; NF = round(DUR * FPS)
fr = lambda t: round(t * FPS) / FPS
def wstart(raw):
    for w in W:
        if w["src"] >= raw - 1e-6: return w["start"]
    return DUR
def wend(raw):
    last = None
    for w in W:
        if w["src"] <= raw + 1e-6: last = w
    return last["end"]
DAN = (590, 512); LP = (1322, 520)
B = []
def beat(id, typ, ra, rb, base="talk", lead=.12, tail=.2, matte=False, **p):
    t0 = fr(max(0, wstart(ra) - lead)); t1 = fr(wend(rb) + tail); B.append(dict(id=id, type=typ, t0=t0, t1=t1, base=base, matte=matte, ra=ra, p=p))
L = lambda b, raw: round(max(0.03, wstart(raw) - b["t0"]), 3)
beat("tags", "tags", 7.0, 17.9, lead=.2)
beat("map1", "map", 1098.3, 1103.9, tail=.5)
beat("wave0", "wave", 1126.2, 1136.5, base="s02_bigwaves")
beat("wave1", "wave", 1188.9, 1200.6, base="s03_smallwaves")
beat("stack", "stack", 1224.7, 1239.7, base="s05_papers")
beat("barp", "bar", 1267.2, 1277.0)
beat("chaos", "poster", 1287.6, 1298.2, matte=True)
beat("embrace", "arc", 1300.1, 1306.6)
beat("unwind", "spiral", 1308.9, 1317.8, base="c02_unwind|s07_unravel")
beat("stresschips", "chips", 1332.3, 1336.4)
beat("L1", "poster", 1401.5, 1410.6, matte=True)
beat("bar2", "bar", 1580.0, 1594.4)
beat("L2", "poster", 1599.9, 1608.6, matte=True)
beat("L3", "poster", 1631.0, 1640.3, matte=True)
beat("q3", "q", 1654.6, 1659.8)
beat("bar3", "bar", 1681.3, 1686.2)
beat("map2", "map", 1691.6, 1699.9, tail=.3)
beat("compare", "poster", 1760.2, 1764.2, matte=True, lead=.1)
beat("nirvana", "silhouette", 1770.5, 1778.7, matte=True)
beat("q4", "q", 1870.3, 1878.6)
beat("calendar", "calendar", 1894.7, 1900.8, base="c10_dawntemple|s25_retreat")
beat("detox", "chips", 1984.2, 1988.9, base="s27_phone")
beat("notme", "arc", 2021.5, 2023.9, tail=.7)
beat("kind", "arc", 2034.9, 2038.1)
beat("rest", "chips", 2038.2, 2042.0)
B.sort(key=lambda b: b["t0"])
for a, b in zip(B, B[1:]):
    if a["t1"] > b["t0"] - .1: a["t1"] = fr(b["t0"] - .1)
by = {b["id"]: b for b in B}
def setp(id, **kw): by[id]["p"].update(kw)
b = by["tags"]; setp("tags", items=[dict(name="Dan Mejia", role="host", x=130, y=190, at=.1), dict(name="Luang Pi River", role="Teaching monk and meditation instructor", x=1090, y=190, at=L(b, 7.5))])
b = by["wave0"]; setp("wave0", amp=[1.5, 1.5], kicker="the ocean has these huge", word="WAVES", sub="level zero: one topic, the whole sit", w=760, wy=330, y=620, px=700)
b = by["wave1"]; setp("wave1", amp=[1.3, .3], kicker="instead of big waves", word="ONE METRE", w=940, wy=330, y=620, px=420, sub="five to ten minutes on one topic")
b = by["stack"]; setp("stack", cards=[dict(k="on each page", n="10", u="MINUTES", off=L(b, 1231.4) - .1), dict(k="on each page", n="30", u="SECONDS")])
b = by["barp"]; setp("barp", title="ONE SITTING", label="it pauses for three seconds", segs=[[x, x + .007, round(.6 + i * .34, 2)] for i, x in enumerate((.1, .24, .36, .5, .63, .78, .9))], lt=.7)
b = by["chaos"]; setp("chaos", word="CHAOS", kicker="the only thing I see is", at=L(b, 1290.2) - .1, dissolve=L(b, 1297.4) - .35, second="to dissolve it")
b = by["embrace"]; setp("embrace", head=LP, r=215, words=[dict(t="embrace", ang=-162, at=L(b, 1301.0) - .05, s=84), dict(t="the", ang=-104, at=L(b, 1301.5) - .03, s=60, f="bh"), dict(t="chaos", ang=-46, at=L(b, 1301.7) - .03, s=104, c="y", glow=True)])
b = by["unwind"]; d = b["t1"] - b["t0"]; setp("unwind", coil=min(2.6, d * .4), un=min(2.6, d * .4))
b = by["stresschips"]; setp("stresschips", items=[dict(t="stress", x=240, y=130, at=L(b, 1332.7) - .03, r=-4, s=88), dict(t="anxiety", x=760, y=86, at=L(b, 1333.9) - .03, r=3, s=100), dict(t="depression", x=1250, y=170, at=L(b, 1334.7) - .03, r=-2, s=88)])
b = by["L1"]; setp("L1", word="KHANIKA", kicker="level one", at=L(b, 1408.0) - .1, sub="momentary concentration", st=L(b, 1408.9), ks=100)
b = by["bar2"]; setp("bar2", title="ONE HOUR SITTING", label="five, ten minutes of stillness", segs=[[.36, .56, L(b, 1584.9)]], lt=L(b, 1584.9) + .3)
b = by["L2"]; setp("L2", word="UPACARA", kicker="level two", at=L(b, 1602.3) - .1, sub="access concentration", st=L(b, 1607.2), ks=100)
b = by["L3"]; setp("L3", word="APPANA", kicker="level three", at=L(b, 1632.5) - .1, sub="absorption", st=L(b, 1635.9), ks=100)
b = by["q3"]; setp("q3", small="once you reach level three", big="NO THOUGHTS?", at=L(b, 1655.6), w=1400, h=240)
b = by["bar3"]; setp("bar3", title="ONE SITTING", label="one single experience, unbroken", segs=[[.01, .99, .3]], lt=.9)
setp("map2", highlight=1)
b = by["compare"]; setp("compare", word="COMPARE", kicker="whatever drug out there, it does not", at=L(b, 1763.0) - .1, ks=78)
b = by["nirvana"]; setp("nirvana", word="NIRVANA", kicker="the Buddha said", sub="the most supreme bliss", st=L(b, 1773.0))
b = by["q4"]; setp("q4", small="if you want to", big="GO DEEPER", at=L(b, 1876.0) + .3, w=1320, h=240)
b = by["calendar"]; setp("calendar", kicker="a taste of meditation is", nums=["7", "10"], flip=L(b, 1896.3))
b = by["detox"]; setp("detox", items=[dict(t="mobile phone down", x=180, y=120, at=L(b, 1984.2), r=-3, s=78), dict(t="digitally detox", x=940, y=210, at=L(b, 1986.0), r=2, s=88), dict(t="go on retreat", x=420, y=360, at=L(b, 1987.5), r=-2, s=98)])
b = by["notme"]; setp("notme", head=DAN, r=215, words=[dict(t="I'm", ang=-172, at=L(b, 2021.5), s=84), dict(t="not my", ang=-122, at=L(b, 2021.9), s=76, f="bh"), dict(t="thoughts", ang=-44, at=L(b, 2022.4), s=100, c="y", glow=True)])
b = by["kind"]; setp("kind", head=DAN, r=215, words=[dict(t="be kind", ang=-156, at=L(b, 2035.3), s=88), dict(t="to", ang=-108, at=L(b, 2035.9), s=64, f="bh"), dict(t="yourself", ang=-48, at=L(b, 2036.1), s=100, c="y", glow=True)])
b = by["rest"]; setp("rest", items=[dict(t="rest", x=330, y=120, at=L(b, 2038.5), r=-3, s=120), dict(t="gratitude", x=1000, y=150, at=L(b, 2041.0), r=2, s=120)])
SPEC = [dict(id=b["id"], type=b["type"], dur=round(b["t1"] - b["t0"], 3), **b["p"]) for b in B]
json.dump(SPEC, open("mg/spec.json", "w"), indent=0)
# ---- B-roll slots (raw second, length, preference order)
SLOTS = [(1085.0, 5.0, "s01_steps"), (1111.6, 3.6, "c15_peoplebusy"), (1155.1, 7.0, "c04_clearing|s23_fog"), (1248.7, 7.5, "s15_hall"), (1285.3, 2.6, "s06_eyesclosed"),
 (1320.0, 8.0, "c01_murmuration"), (1341.2, 7.5, "c03_exhale|s25_retreat"), (1394.6, 5.5, "s10_droplet"), (1454.4, 6.5, "c08_incense|s14_joy"), (1486.5, 7.5, "s12_mirrorlake"), (1513.2, 7.0, "s14_joy"),
 (1537.3, 7.5, "c14_rain|s15_hall"), (1620.2, 8.0, "c12_cloudsea|s23_fog"), (1645.9, 5.5, "s17_candle"), (1716.4, 6.5, "s19_bliss"), (1748.6, 6.0, "c11_gratitude|s29_sunset"), (1788.1, 8.0, "s21_alms"), (1800.8, 5.0, "s20_buddha"),
 (1834.5, 7.5, "s23_fog|c12_cloudsea"), (1910.7, 7.0, "s26_stream"), (1944.1, 7.5, "s25_retreat|c03_exhale"), (2012.5, 7.0, "c07_hands|s28_dawnsit"), (2043.0, 4.6, "s29_sunset")]
man = {}
for f, sub in (("broll/manifest.json", "broll"), ("broll2/manifest2.json", "broll2")):
    if os.path.exists(f):
        for m in json.load(open(f)): man[m["key"]] = m
def choose(opts, used):
    for k in opts.split("|"):
        if k in man and k not in used: return k
    for k in opts.split("|"):
        if k in man: return k
    return None
used = set(); shots = []
for b in B:
    if b["base"] != "talk":
        k = choose(b["base"], used); used.add(k); b["key"] = k
cand = sorted({round(s["t0"], 3) for s in SP[1:]} | {round((W[i]["end"] + W[i + 1]["start"]) / 2, 3) for i in range(len(W) - 1) if W[i + 1]["start"] - W[i]["end"] > .12 or W[i]["text"].rstrip().endswith((".", "?", "!"))})
def snap(t, tol=1.4):
    c_ = [x for x in cand if abs(x - t) <= tol]; return fr(min(c_, key=lambda x: abs(x - t))) if c_ else fr(t)
BR = []
for raw, ln, opts in SLOTS:
    k = choose(opts, used)
    if not k: continue
    uw = man[k].get("usable_window_s")
    if uw: ln = min(ln, uw[1] - uw[0] - .2)
    a = snap(wstart(raw) - .05); b_ = snap(a + ln)
    if b_ - a < 2.2: b_ = fr(a + ln)
    if any(a < x["t1"] + .15 and b_ > x["t0"] - .15 for x in B) or any(a < x["t1"] + 1 and b_ > x["t0"] - 1 for x in BR): print("skip slot", raw, opts); continue
    used.add(k); BR.append(dict(type="broll", key=k, t0=a, t1=b_))
fixed = sorted([dict(type="fx", id=b["id"], t0=b["t0"], t1=b["t1"], base=b["base"], key=b.get("key"), matte=b["matte"], mgtype=b["type"]) for b in B] + BR, key=lambda s: s["t0"])
LEVELS = [1.08, 1.12, 1.25, 1.35, 1.5]
splices = sorted(round(s["t0"], 3) for s in SP[1:])
def talk(t0, t1):
    out = []; t = t0; last = None
    while t1 - t > .05:
        nxt = [x for x in splices if x >= t + 3.2 and x <= min(t1 - 2.0, t + 13)]
        if nxt: te = fr(random.choice(nxt[:3]))
        elif t1 - t > 15: te = snap(t + random.uniform(6, 10))
        else: te = t1
        if t1 - te < 2.0: te = t1
        z = random.choice([x for x in LEVELS if last is None or abs(x - last) >= .12]); out.append(dict(type="talk", t0=t, t1=te, z0=z, z1=z)); last = z; t = te
    return out
t = 0.0
for s in fixed:
    if s["t0"] - t > .05: shots += talk(t, s["t0"])
    shots.append(s); t = s["t1"]
if DUR - t > .05: shots += talk(t, DUR)
tk = [s for s in shots if s["type"] == "talk"]
for k, s in enumerate(tk):
    if s["t1"] - s["t0"] >= 6.0 and k % 5 == 2:
        s["z0"], s["z1"] = random.choice([(1.08, 1.21), (1.25, 1.45), (1.12, 1.28), (1.32, 1.5), (1.5, 1.32)])
# the CTA moment and the first shot stay wide
for s in tk:
    if s["t1"] > wstart(2048.7) - .2: s["z0"] = s["z1"] = 1.08
tk[0]["z0"] = tk[0]["z1"] = 1.08
for i, s in enumerate(shots): s["f0"] = round(s["t0"] * FPS); s["f1"] = round(s["t1"] * FPS); s["i"] = i
for a, b in zip(shots, shots[1:]): b["f0"] = a["f1"]
shots[-1]["f1"] = NF
json.dump(dict(shots=shots, nf=NF), open("shots2.json", "w"), indent=0)
br = [s for s in shots if s["type"] == "broll"]; fx = [s for s in shots if s["type"] == "fx"]
print("shots", len(shots), "talk", len(tk), "broll", len(br), "fx", len(fx), "| mean talk %.1f s" % (sum(s["f1"] - s["f0"] for s in tk) / FPS / len(tk)), "| broll %.1f %%" % (100 * sum(s["f1"] - s["f0"] for s in br) / NF), "| fx %.1f %%" % (100 * sum(s["f1"] - s["f0"] for s in fx) / NF), "| moves", sum(1 for s in tk if s["z0"] != s["z1"]))
print("beats:", [(b["id"], round(b["t1"] - b["t0"], 1)) for b in B])
