"""timing_audit.py sN [final.mp4] : is everything on screen timed to the voice?
- sync: the cut voice sits in the final at exactly the opener length (cross-correlation of 10 ms energy)
- subtitles: every caption word's fade-in (caps.ass) against the real voice onset: early (shown during silence) / late
- coverage: speech (voice energy) that has no caption, no giant word and no graphic over it
- giant word: each kicker / line word against its spoken onset
- shots: every B-roll / graphic / camera start with the words spoken around it
Times printed on the FINAL timeline (opener included)."""
import sys, os, re, json, subprocess, glob, importlib.util
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
N = sys.argv[1]; SR = 48000; K = 480                                     # 10 ms frames
fin = sys.argv[2] if len(sys.argv) > 2 else glob.glob(f"{N}/N* - *.mp4")[0]
spec = importlib.util.spec_from_file_location("plan", f"{N}/plan.py"); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
QD = json.load(open(f"{N}/work/q.json"))["dur"] if P.Q else 0.0
v = np.load(f"{N}/voice.npy").astype(np.float64)
en = lambda x: 20 * np.log10(np.sqrt((x[:len(x) // K * K].reshape(-1, K) ** 2).mean(1)) + 1e-9)
ev = en(v); thr = max(float(np.percentile(ev, 85)) - 26, -50.0); act = ev >= thr
W = json.load(open(f"{N}/words_out.json"))

# ---- sync
r = subprocess.run(["ffmpeg", "-v", "error", "-i", fin, "-map", "0:a:0", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
fa = en(np.frombuffer(r, np.float32).astype(np.float64))
a = (ev - ev.mean()) / ev.std(); best = (None, -1)
for lag in range(int(QD * 100) - 40, int(QD * 100) + 41):
    b = fa[lag:lag + len(a)]
    if len(b) < len(a): continue
    c = float(np.dot(a, (b - b.mean()) / b.std()) / len(a))
    if c > best[1]: best = (lag, c)
sync_ms = (best[0] - QD * 100) * 10

# ---- caption words from caps.ass (layer 2 = the text)
def ts(x): h, m, s = x.split(":"); return int(h) * 3600 + int(m) * 60 + float(s)
caps = []; spans_shown = []
for ln in open(f"{N}/work/caps.ass"):
    if not ln.startswith("Dialogue: 2,"): continue
    f = ln.split(",", 9); s0, e0 = ts(f[1]), ts(f[2]); spans_shown.append((s0, e0))
    for tw, word in re.findall(r"\\t\((\d+),\d+,\\alpha&H00&\\blur0\)\}([^{]+)", f[9]):
        caps.append((s0 + int(tw) / 1000 + .03, word.strip(), s0, e0))
G = json.load(open(f"{N}/work/giant.json")) if os.path.exists(f"{N}/work/giant.json") and P.GIANT else None
gwords = (G["kicker"] + G["lines"]) if G else []
gspan = (gwords[0][1] - .05, P.GIANT["end"]) if G else None
covered = list(spans_shown) + list(P.HIDE) + ([gspan] if gspan else [])

def onset_near(t):
    """real onset: the nearest frame where voice turns on after >=150 ms off, within +-0.5 s of t; None if t is mid-speech"""
    i0 = int(t * 100); best = None
    for j in range(max(15, i0 - 50), min(len(act), i0 + 50)):
        if act[j] and not act[j - 15:j].any():
            if best is None or abs(j - i0) < abs(best - i0): best = j
    return None if best is None else best / 100

bad = []
def check(t, word, kind):
    """early: shown while silent and the voice starts >0.15 s later. late: shown >0.15 s after an onset that started from silence."""
    i = int(t * 100)
    if not act[max(0, i - 2):i + 15].any():                                   # nothing spoken in the 150 ms after it appears
        nx = next((j for j in range(i, min(len(act), i + 300)) if act[j]), None)
        bad.append((t, kind, word, f"EARLY {(nx / 100 - t) if nx else 9:.2f}s (shown during silence)"))
        return

for t, w, _, _ in caps: check(t, w, "sub")
for w, t in gwords: check(t, w, "GIANT")

# late / missing: every voice onset after >=150 ms silence that starts a word must get a caption (or giant) word within 0.15 s
ctimes = np.array(sorted([c[0] for c in caps] + [t for _, t in gwords]))
hid = list(P.HIDE)
for j in range(0, len(act)):
    if not (act[j] and not act[max(0, j - 15):j].any()): continue
    o = j / 100
    if any(h0 - .05 <= o <= h1 for h0, h1 in hid): continue
    if not any(abs(x["s"] - o) < .7 for x in W): continue                  # a breath, not a word
    if not act[j:j + 8].all(): continue                                     # a click, not speech
    k = int(np.argmin(np.abs(ctimes - o))); d = ctimes[k] - o
    if d > .15:
        w = next((c[1] for c in caps if abs(c[0] - ctimes[k]) < 1e-6), "?")
        bad.append((o, "sub", w, f"LATE {d:.2f}s after the voice onset"))
bad.sort()

# ---- coverage: voiced runs >= 0.3 s with no caption / hide / giant
unc = []; j = 0
cov = np.zeros(len(act), bool)
for s0, e0 in covered: cov[max(0, int(s0 * 100)):int(e0 * 100) + 1] = True
run = None
for i in range(len(act)):
    if act[i] and not cov[i]:
        run = run if run is not None else i
    else:
        if run is not None and i - run >= 30: unc.append((run / 100, i / 100))
        run = None

# ---- report
F = lambda t: f"{t + QD:6.2f}"
print(f"===== {N}  {os.path.basename(fin)}  opener {QD:.2f}s")
print(f"sync: voice in final at {sync_ms:+.0f} ms from expected (corr {best[1]:.2f})  {'OK' if abs(sync_ms) <= 34 else 'OFF'}")
print(f"subtitles: {len(caps)} words checked, {sum(1 for b in bad if b[1] == 'sub')} flagged; giant: {len(gwords)} words, {sum(1 for b in bad if b[1] == 'GIANT')} flagged")
for t, k, w, msg in bad: print(f"  {F(t)} {k:5s} {w!r:18s} {msg}")
print(f"uncaptioned speech >=0.3 s: {len(unc)}")
for s0, e0 in unc:
    ws = " ".join(x["w"] for x in W if s0 - .1 <= x["s"] < e0)
    print(f"  {F(s0)}-{F(e0)} {ws!r}")
if G: print("giant:", " ".join(f"{w}@{F(t)}" for w, t in gwords), f"| held to {F(P.GIANT['end'])}")
print("shots:")
for t, kind, o in P.SHOTS:
    ws = " ".join(x["w"] for x in W if t - .4 <= x["s"] < t + 1.6)
    tag = os.path.basename(o.get("f", "")) if o.get("f") else ""
    print(f"  {F(t)} {kind:5s} {tag:22s} | {ws}")
