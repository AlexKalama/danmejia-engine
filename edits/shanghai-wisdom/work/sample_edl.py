"""Sample (Bund opening -> walk to Pudong): word-level EDL, boundaries snapped to real silences on the cleaned voice,
pauses normalised, frame-quantised at 29.97. Writes sample/edl.json and prints a splice audit."""
import json, numpy as np, vad
FPS = 30000 / 1001
# (clip, approx start (word onset), approx end (word offset), pause after (s), picture)
# picture: ("dan", size0, size1) | ("reveal", dyaw0) | ("scen", yaw0, yaw1, fov) | ("broll", key, t0) | ("same",) = continue previous shot (audio-only splice)
E = [
 ("05", 0.62, 3.82, .30, ("reveal", 88)),                 # So another beautiful morning in Shanghai, and
 ("05", 4.85, 8.45, .40, ("dan", "MEDIUM", "MEDIUM")),     # today is my last day in China. It's been an amazing experience.
 ("05", 9.34, 16.12, .40, ("broll", "bund_morning_aerial_a", 2.0)),     # As always, it's opening up your mind ... business.
 ("05", 16.98, 25.85, .26, ("dan", "CLOSE+", "CLOSE", dict(keys=[[0, 0, 0], [5.6, 0, 0], [6.2, -13, 0]]))),    # It is just amazing ... everything has a checkout date. Everything,
 ("05", 26.79, 28.33, .36, ("dan", "MEDIUM", "MEDIUM")),   # time is just going so fast.
 ("05", 29.26, 48.18, .30, ("dan", "WIDE", "MEDIUM+"), 38.80, ("dan", "CLOSE", "CLOSE")),  # ... life is the same way ... checkout date in life
 ("05", 56.70, 58.56, .22, ("dan", "MEDIUM", "MEDIUM")),      # you know your life is gonna end
 ("05", 59.44, 63.10, .22, ("dan", "WIDE", "WIDE")),        # you know that the current apartment that you're living in, you
 ("05", 64.50, 68.04, .34, ("dan", "MEDIUM", "MEDIUM+")),   # probably at some point you're gonna move out again. Same with the relationship.
 ("05", 68.94, 74.66, .70, ("dan", "WIDE", "MEDIUM"), 73.29, ("dan", "CLOSE", "CLOSE")),  # the relationship ... might end at some point. So everything has a checkout date.
 ("06", 1.60, 7.76, .30, ("dan", "WIDE", "WIDE")),          # So right now I'm walking across ... Pudong, Pudong area,
 ("06", 10.78, 14.88, .14, ("dan", "MEDIUM", "MEDIUM", dict(look_yaw=-40, look_pitch=3, keys=[[0, 0, 0], [1.9, 0, 0], [4.45, 0, 1]]))),         # this is like a boardwalk all the way across to see the skyline,
 ("06", 15.56, 19.02, .04, ("dan", "MEDIUM", "MEDIUM", dict(look_yaw=-40, look_pitch=3, keys=[[0, 0, 1], [0.95, 0, 1], [2.05, 0, 0]]))),
 ("06", 19.0, 21.8, 0, ("broll", "pudong_skyline_day", 0.0), "mute"),  # Shanghai skyline, really amazing skyline, it looks really futuristic.
]
cache = {}
FORCE = {6: (56.90, None), 7: (59.655, None), 12: (None, 19.046)}   # measured on the waveform: "you love|you know", "futuristic|so"
def edges(clip, t0, t1):
    """refine onset/offset of speech inside [t0,t1] using the clip's VAD threshold"""
    if clip not in cache:
        x = vad.load(clip); d = vad.db10(x); cache[clip] = (d, float(np.percentile(d, 10)))
    d, fl = cache[clip]; thr = fl + 12
    lo, hi = int((t0 - .25) * 100), int((t0 + .2) * 100)
    on = None
    for i in range(max(lo, 1), hi):
        if d[i] > thr and d[i - 1] <= thr and d[i:i + 5].mean() > thr: on = i / 100; break
    if on is None: on = t0
    lo, hi = int((t1 - .2) * 100), int((t1 + .3) * 100)
    off = None
    for i in range(hi, lo, -1):
        if d[i - 1] > thr and d[i] <= thr and d[i - 5:i].mean() > thr: off = i / 100; break
    if off is None: off = t1
    return on, off, d, thr
segs = []; audit = []
for k, e in enumerate(E):
    clip, s, t, pause, pic = e[:5]
    on, off, d, thr = edges(clip, s, t)
    lead = (E[k - 1][3] / 2) if k else .25
    a = on - min(lead, .18); b = off + pause / 2
    nxt = next((i / 100 for i in range(int(off * 100) + 3, int((off + 1.5) * 100)) if d[i] > thr), off + 1.5)
    b = min(b, nxt - .03)
    if len(e) > 5 and e[-1] == "mute": a, b = s, t
    fa, fb = FORCE.get(k, (None, None))
    if fa: a = fa; on = fa + .01
    if fb: b = fb; off = fb - .01
    # the frames between a and the onset must really be quiet; otherwise flag it
    qa = d[int(a * 100):int(on * 100)].max() if on > a else -99; qb = d[int(off * 100):int(b * 100)].max() if b > off else -99
    n = int(round((b - a) * FPS)); b = a + n / FPS
    seg = dict(clip=clip, a=round(a, 4), b=round(b, 4), n=n, on=on, off=off, pic=pic)
    if len(e) > 6: seg["split"] = (e[5], e[6])
    if e[-1] == "mute": seg["mute"] = True
    segs.append(seg); audit.append((k, clip, round(s, 2), round(on, 2), round(t, 2), round(off, 2), round(qa - thr, 1), round(qb - thr, 1)))
T = 0
for sg in segs: sg["t0"] = round(T, 4); T += sg["n"] / FPS
json.dump(dict(segs=segs, dur=T), open("sample/edl.json", "w"), indent=1)
print("dur", round(T, 2), "s")
print("k clip | word-start -> onset | word-end -> offset | lead/tail max dB over speech threshold (should be < 0)")
for r in audit: print(r)
