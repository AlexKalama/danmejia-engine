"""transitions.py: name every transition a creator uses, beyond the teardown's cut kinds.

  measure <handle> [--force]

Reads the teardown's video/<id>.visual.json (cut times, cut kinds hard / jump / dissolve / whip / mask / match,
zoom punches) and sound.json (effects on cuts), looks at the frames 0.3 s either side of every cut in
video/<id>.mp4 (160x90 RGB) and names the transition:
  flash        a bright frame or two at the cut (35+ luma and 1.35x over both sides); warm = light leak / sunset flash
  dip          through black (luma < 22 at the cut, both sides brighter)
  glitch       red and blue edges match 25 % better when shifted sideways at the cut, and not in the frames around (RGB split)
  blur         sharpness falls under 45 % of both sides around the cut (a blur / defocus transition)
  zoom         a zoom punch over 1.15x (or under 0.87x) within 0.15 s of the cut
  cover-frame  a cut in the first 0.2 s: the video opens on a title / thumbnail frame (a Shorts thumbnail trick)
  whip / dissolve / mask (wipe) / match / jump / hard   the teardown's own kinds when none of the above
Each transition also carries the effect on it (sound.json `on_cut` effects: whoosh, riser, impact, ...).
Writes video/<id>.transitions.json and the creator's transitions.json (share of each kind, per minute, which
effects ride on which kind). Run with the tool venv python (numpy, ffmpeg)."""
import argparse, re, collections, json, subprocess
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]


def slug(h):
    """the teardown's folder name for a handle (fetch.py slug)"""
    return re.sub(r"[^a-z0-9._-]", "", h.lstrip("@").lower())
W, H = 160, 90


def frames(p, t0, t1, fps):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(t0, 0):.3f}", "-t", f"{t1 - max(t0, 0):.3f}", "-i", str(p),
                        "-vf", f"fps={fps},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, H, W, 3).astype(np.float32)


def split_gain(f):
    """how much better red and blue edges line up when shifted sideways (1.0 = best at no shift, natural picture);
    an RGB-split glitch moves the channels apart, so a shifted match wins clearly"""
    gr, gb = np.diff(f[..., 0], axis=1), np.diff(f[..., 2], axis=1)
    gr, gb = gr - gr.mean(), gb - gb.mean(); c = {}
    for s_ in range(-6, 7):
        x, y = (gr[:, s_:], gb[:, :gb.shape[1] - s_]) if s_ >= 0 else (gr[:, :s_], gb[:, -s_:])
        c[s_] = float((x * y).sum() / (np.sqrt((x * x).sum() * (y * y).sum()) + 1e-9))
    best = max(c, key=c.get)
    return (c[best] / max(c[0], 1e-3)) if best != 0 else 1.0


def sharp(f):
    g = f.mean(2); return float(np.abs(np.diff(g, axis=0)).mean() + np.abs(np.diff(g, axis=1)).mean())


def classify(F, mid, base, zoom_near):
    if len(F) < 5: return base, {}
    lum = F.mean((1, 2, 3)); k0, k1 = max(mid - 2, 0), min(mid + 3, len(F))
    pre, post = lum[: max(mid - 3, 1)].mean(), lum[min(mid + 4, len(F) - 1):].mean()
    win = lum[k0:k1]; pk = float(win.max()); lo = float(win.min())
    feats = dict(peak_luma=round(pk), min_luma=round(lo), pre=round(float(pre)), post=round(float(post)))
    side_l = max(pre, post)
    if pk > side_l + 35 and pk > 1.35 * side_l:
        f = F[k0 + int(np.argmax(win))]; warm = f[..., 0].mean() - f[..., 2].mean()
        return ("flash-warm" if warm > 25 else "flash"), feats
    if lo < 22 and pre > 40 and post > 40: return "dip", feats
    gain = max(split_gain(F[k]) for k in range(k0, k1))
    side = [split_gain(F[k]) for k in list(range(0, max(k0 - 1, 0))) + list(range(min(k1 + 1, len(F)), len(F)))]
    feats["rgb_split"] = round(gain, 2); feats["rgb_split_base"] = round(float(np.median(side)), 2) if side else 1.0
    if gain > 1.25 and feats["rgb_split_base"] < 1.1: return "glitch", feats
    s = [sharp(F[k]) for k in range(len(F))]; sp, sq = np.mean(s[: max(mid - 3, 1)]), np.mean(s[min(mid + 4, len(s) - 1):])
    smin = min(s[k0:k1]); feats["sharp_ratio"] = round(smin / (min(sp, sq) + 1e-6), 2)
    if smin < .45 * min(sp, sq): return "blur", feats
    if zoom_near: return "zoom", feats
    return base, feats


def cmd_measure(a):
    d = ROOT / "creator-teardowns" / slug(a.handle); V = json.load(open(d / "videos.json"))["videos"]; allv = []
    for v in V:
        vid = v["id"]; p = d / "video" / f"{vid}.mp4"; vj = d / "video" / f"{vid}.visual.json"
        if not p.exists() or not vj.exists(): continue
        o = d / "video" / f"{vid}.transitions.json"
        if o.exists() and not a.force: allv.append(json.load(open(o))); continue
        vis = json.load(open(vj)); fps = min(float(vis.get("fps") or 30), 30.0)
        snd = d / "video" / f"{vid}.sound.json"; sfx = json.load(open(snd)).get("sfx", []) if snd.exists() else []
        zooms = [z for z in vis.get("zooms", []) if z.get("kind") == "punch" and (z["scale"] > 1.15 or z["scale"] < .87)]
        out = []
        for t, base in zip(vis.get("cuts", []), vis.get("cut_kinds", [])):
            if t < .2:      # a frame or two before the first cut: a cover / title frame for the thumbnail, not a transition
                out.append(dict(t=round(t, 3), kind="cover-frame", base=base, sfx=[])); continue
            F = frames(p, t - .3, t + .3, fps); mid = int(round(min(.3, t) * fps))
            kind, feats = classify(F, mid, base, any(abs(z["t"] - t) <= .15 for z in zooms))
            fx = [s["kind"] for s in sfx if abs(s["t"] - t) <= .25]
            out.append(dict(t=round(t, 3), kind=kind, base=base, sfx=fx, **feats))
        dur = float(vis.get("duration_s") or 0)
        r = dict(id=vid, views=v.get("view_count"), vs_median=v.get("vs_median"), duration_s=dur, transitions=out,
                 per_min=round(len(out) / (dur / 60), 2) if dur else None,
                 kinds=dict(collections.Counter(x["kind"] for x in out)))
        json.dump(r, open(o, "w"), indent=1); allv.append(r)
        print(f"  {vid}  {len(out):3d} transitions  {r['kinds']}", flush=True)
    tot = collections.Counter(); fxk = collections.defaultdict(collections.Counter); mins = 0.0
    for r in allv:
        tot.update(r["kinds"]); mins += (r["duration_s"] or 0) / 60
        for x in r["transitions"]:
            for f in x["sfx"]: fxk[x["kind"]][f] += 1
    n = sum(tot.values()) or 1
    S = dict(handle=a.handle, videos=len(allv), transitions=n, per_min=round(n / mins, 2) if mins else None,
             share={k: round(c / n, 3) for k, c in tot.most_common()}, sfx_on_kind={k: dict(c) for k, c in fxk.items()})
    json.dump(dict(summary=S, videos=allv), open(d / "transitions.json", "w"), indent=1)
    print("transitions.json:", json.dumps(S["share"]), "per min", S["per_min"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="cmd", required=True)
    m = sp.add_parser("measure"); m.add_argument("handle"); m.add_argument("--force", action="store_true")
    cmd_measure(ap.parse_args())


if __name__ == "__main__":
    main()
