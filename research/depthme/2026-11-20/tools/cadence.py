"""cadence.py <run_dir> handle...: posting cadence and hour of day (UTC) per creator from creator-teardowns/<h>/videos.json;
winners (>=2x the creator's median) vs the rest. -> <run_dir>/cadence.json"""
import json, statistics as st, sys, collections, datetime as dt
from pathlib import Path
rd = Path(sys.argv[1]); out = {}; W = collections.Counter(); R = collections.Counter(); wd = collections.Counter(); rdw = collections.Counter()
for h in sys.argv[2:]:
    p = Path("creator-teardowns") / h / "videos.json"
    if not p.exists(): continue
    V = [v for v in json.load(open(p))["videos"] if v.get("timestamp") and v.get("view_count")]
    if len(V) < 5: continue
    med = st.median(v["view_count"] for v in V); ts = sorted(v["timestamp"] for v in V)
    days = (ts[-1] - ts[0]) / 86400 or 1
    for v in V:
        t = dt.datetime.utcfromtimestamp(v["timestamp"]); win = v["view_count"] >= 2 * med
        (W if win else R)[t.hour] += 1; (wd if win else rdw)[t.strftime("%a")] += 1
    out[h] = dict(posts=len(V), posts_per_day=round(len(V) / days, 2), median_views=int(med),
                  median_duration=st.median([v.get("duration") or 0 for v in V]))
def share(c): n = sum(c.values()) or 1; return {k: round(v / n, 3) for k, v in sorted(c.items())}
res = dict(creators=out, hour_utc=dict(winners=share(W), rest=share(R), n_winners=sum(W.values()), n_rest=sum(R.values())),
           weekday=dict(winners=share(wd), rest=share(rdw)))
json.dump(res, open(rd / "cadence.json", "w"), indent=1)
for h, c in out.items(): print(f"{h:26s} {c['posts_per_day']:>5} /day  median {c['median_views']:>9,}  dur {c['median_duration']}")
blocks = lambda c: {f"{a:02d}-{a+3:02d}": round(sum(v for k, v in c.items() if a <= k < a + 4) / (sum(c.values()) or 1), 2) for a in range(0, 24, 4)}
print("winners UTC", blocks(W), sum(W.values())); print("rest    UTC", blocks(R), sum(R.values()))
