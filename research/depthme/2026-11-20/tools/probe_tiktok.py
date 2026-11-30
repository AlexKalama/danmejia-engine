"""probe_tiktok.py (handles prefixed yt: probe a YouTube Shorts tab): score TikTok handles with the same formula as dan-niche-research discover.py
(median views of the last N posts, breakout = share at >=3x median, score = median*(1+2*rate)).
Reuses discover.ytdlp(). Flat listing only, nothing downloaded. Stops on HTTP 429.
usage: probe_tiktok.py <run_dir> handle1 handle2 ...   -> <run_dir>/tiktok_probe.json (merged)"""
import json, statistics, sys, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / ".claude/skills/dan-niche-research/scripts"))
import discover

def probe(h, n=40):
    yt = h.startswith("yt:")
    url = f"https://www.youtube.com/@{h[3:]}/shorts" if yt else f"https://www.tiktok.com/@{h}"
    j = discover.ytdlp("--flat-playlist", "-J", "--playlist-end", str(n), url, timeout=180)
    E = [e for e in (j.get("entries") or []) if e]
    v = [e.get("view_count") or 0 for e in E]; v = [x for x in v if x > 0]
    if len(v) < 5: return dict(handle=h, ok=False, listed=len(v))
    med = statistics.median(v); rate = round(sum(x >= 3 * med for x in v) / len(v), 3)
    ts = sorted([e.get("timestamp") for e in E if e.get("timestamp")])
    span_days = (ts[-1] - ts[0]) / 86400 if len(ts) > 1 else None
    durs = [e.get("duration") for e in E if e.get("duration")]
    return dict(handle=h, ok=True, platform="youtube" if yt else "tiktok", listed=len(v), median_views=int(med),
                p90_views=int(sorted(v)[int(.9 * (len(v) - 1))]), max_views=max(v), outlier_rate=rate,
                score=int(med * (1 + 2 * rate)), posts_per_day=round(len(ts) / span_days, 2) if span_days else None,
                median_dur=statistics.median(durs) if durs else None,
                photo_posts=sum(1 for e in E if "/photo/" in (e.get("url") or e.get("webpage_url") or "")),
                followers=(j.get("channel_follower_count")))

if __name__ == "__main__":
    out = Path(sys.argv[1]) / "tiktok_probe.json"
    R = {r["handle"]: r for r in (json.load(open(out)) if out.exists() else [])}
    hs = [h.lstrip("@") for h in sys.argv[2:] if h.lstrip("@") not in R]
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(probe, hs):
            R[r["handle"]] = r
            print(f"{r['handle']:28s}", (f"median {r['median_views']:>10,}  breakouts {r['outlier_rate']:.0%}  score {r['score']:>11,}  ppd {r['posts_per_day']}" if r["ok"] else f"none ({r['listed']})"), flush=True)
            json.dump(sorted(R.values(), key=lambda r: -(r.get("score") or 0)), open(out, "w"), indent=1)
