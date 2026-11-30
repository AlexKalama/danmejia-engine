"""VO edit: shorten pauses only (never words). Pause kept by the punctuation before it; chapter starts keep a longer breath.
-> vo/voice_edit.wav (48 kHz mono, cleaned) + vo/words.json (script words with edited times) + vo/cuts.json"""
import json, re, difflib, subprocess, numpy as np, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
sys.path.insert(0, "."); import beats as BT
FF = "/Users/aktorking/.local/bin/ffmpeg"; SR = 48000
x = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", "vo/vo_raw.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).copy()
H = SR // 100; e = 20 * np.log10(np.sqrt((x[:len(x) // H * H].reshape(-1, H) ** 2).mean(1)) + 1e-9); sp = e > -45
runs = []; k = 0
while k < len(sp):
    if not sp[k]:
        j = k
        while j < len(sp) and not sp[j]: j += 1
        if j - k >= 40: runs.append([k / 100, j / 100])
        k = j
    else: k += 1
tx = json.load(open("vo/tx_small.json")); TW = [w for s in tx for w in s["w"] if w[1] - w[0] > .005]
raw = open("script.md").read().replace("**", "").replace("*", "").replace("’", "'").replace("“", '"').replace("”", '"'); SW = raw.split()
n = lambda w: re.sub(r"[^a-z0-9$]", "", w.lower().replace("#", "u")).replace("5000", "5").replace("000", "")
sm = difflib.SequenceMatcher(None, [n(w) for w in SW], [n(w[2]) for w in TW], autojunk=False)
st = [None] * len(SW); en = [None] * len(SW)
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op == "equal":
        for d in range(i2 - i1): st[i1 + d], en[i1 + d] = TW[j1 + d][0], TW[j1 + d][1]
    elif op == "replace" and j2 > j1:
        for d in range(i2 - i1):
            a = TW[j1][0] + (TW[j2 - 1][1] - TW[j1][0]) * d / (i2 - i1); b = TW[j1][0] + (TW[j2 - 1][1] - TW[j1][0]) * (d + 1) / (i2 - i1)
            st[i1 + d], en[i1 + d] = a, b
for i in range(len(SW)):                                   # fill gaps (deleted words) by interpolation
    if st[i] is None:
        p = max([k for k in range(i) if en[k] is not None], default=None); q = min([k for k in range(i + 1, len(SW)) if st[k] is not None], default=None)
        a = en[p] if p is not None else 0; b = st[q] if q is not None else a + .4; st[i], en[i] = a, (a + b) / 2
# snap word starts/ends to real speech: a word never starts inside a silence run
def in_run(t):
    for r in runs:
        if r[0] < t < r[1]: return r
for i in range(len(SW)):
    r = in_run(st[i])
    if r and r[1] - st[i] < 1.8: st[i] = r[1]
    r = in_run(en[i])
    if r and en[i] - r[0] < 1.8: en[i] = r[0]
    if en[i] <= st[i]: en[i] = st[i] + .12
chap = set()
for at, kind, key in BT.B:
    if kind == "ch":
        w0 = at.split()[0]
        for i in range(len(SW)):
            if " ".join(SW[i:i + len(at.split())]).replace("’", "'").startswith(at.replace("’", "'")[:len(at)]): chap.add(i); break
def target(i_next):
    if i_next in chap: return 1.4
    prev = SW[i_next - 1] if i_next > 0 else "."
    c = prev.rstrip('"\')')[-1:]
    if prev.endswith("…") or prev.endswith('…"'): return 1.0
    return {"?": .9, ".": .72, "!": .72, ":": .62, ",": .45}.get(c, .4)
cuts = []
for r in runs:
    i_next = next((i for i in range(len(SW)) if st[i] >= r[1] - .05), None)
    if i_next is None: continue
    keep = target(i_next); L = r[1] - r[0]
    if L > keep + .08:
        a = r[0] + keep * .45; b = r[1] - keep * .55; cuts.append((a, b))
# assemble with 25 ms equal-power crossfades (cuts sit in silence)
segs = []; t = 0.0
for a, b in cuts: segs.append((t, a)); t = b
segs.append((t, len(x) / SR)); F = int(.025 * SR); out = []
for k, (a, b) in enumerate(segs):
    y = x[int(a * SR):int(b * SR)].copy()
    if k > 0: y[:F] *= np.sin(np.linspace(0, np.pi / 2, F))
    if k < len(segs) - 1: y[-F:] *= np.cos(np.linspace(0, np.pi / 2, F))
    out.append(y)
y = np.concatenate(out)
def tmap(tt):
    s = 0.0
    for a, b in cuts:
        if tt >= b: s += b - a
        elif tt > a: return a - s
    return tt - s
W = [dict(w=SW[i], s=round(tmap(st[i]), 3), e=round(tmap(en[i]), 3)) for i in range(len(SW))]
json.dump(W, open("vo/words.json", "w")); json.dump(dict(cuts=cuts, chap=sorted(chap)), open("vo/cuts.json", "w"))
y.astype(np.float32).tofile("vo/_edit.f32")
subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "vo/_edit.f32", "-af",
                "highpass=f=70:p=2,deesser=i=0.25:f=0.5,equalizer=f=120:t=q:w=1:g=1.0,equalizer=f=320:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.4:g=1.5,"
                "equalizer=f=11000:t=q:w=1.5:g=1.0,acompressor=threshold=-24dB:ratio=2.2:attack=8:release=160:makeup=2",
                "-c:a", "pcm_s24le", "vo/voice_edit.wav"], check=True)
os.remove("vo/_edit.f32")
print("cuts", len(cuts), "removed", round(sum(b - a for a, b in cuts), 1), "s  ->", round(len(y) / SR, 1), "s; chapters", len(chap))
