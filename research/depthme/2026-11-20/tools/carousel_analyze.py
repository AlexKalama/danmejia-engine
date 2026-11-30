"""carousel_analyze.py <run_dir>: numbers for the TikTok photo-mode carousels in carousels/stats.json
(views, saves/shares/comments per view, by topic, top vs bottom third, caption features). -> carousels/summary.json"""
import json, re, statistics as st, sys
from pathlib import Path
d = Path(sys.argv[1]) / "carousels"
S = [s for s in json.load(open(d / "stats.json")) if s.get("views")]
seen = json.load(open(d / "slide_counts.json")) if (d / "slide_counts.json").exists() else {}
def r(a, b): return (a or 0) / b if b else 0
for s in S:
    v = s["views"]; c = s.get("caption") or ""
    s.update(save_rate=r(s["saves"], v), share_rate=r(s["shares"], v), like_rate=r(s["likes"], v), comment_rate=r(s["comments"], v),
             cap_words=len(re.sub(r"#\S+", "", c).split()), hashtags=len(re.findall(r"#\S+", c)),
             cap_question="?" in c, cap_save="save" in c.lower(), cap_number=bool(re.search(r"\b\d+\b", re.sub(r"#\S+", "", c))),
             cap_you=bool(re.search(r"\byou(r)?\b", c.lower())), slides_seen=seen.get(s["id"]))
S.sort(key=lambda s: -s["views"]); n = len(S); T, B = S[: n // 3], S[-(n // 3):]
def med(rows, k):
    x = [s[k] for s in rows if isinstance(s.get(k), (int, float)) and not isinstance(s.get(k), bool)]
    return round(st.median(x), 4) if x else None
def shr(rows, k): return round(sum(1 for s in rows if s.get(k)) / len(rows), 2)
out = dict(n=n, median_views=med(S, "views"), p90=int(sorted(s["views"] for s in S)[int(.9 * (n - 1))]),
           top_third=dict(n=len(T), **{k: med(T, k) for k in ("views", "save_rate", "share_rate", "like_rate", "comment_rate", "cap_words", "hashtags", "slides_seen")},
                          **{k: shr(T, k) for k in ("cap_question", "cap_save", "cap_number", "cap_you")}),
           bottom_third=dict(n=len(B), **{k: med(B, k) for k in ("views", "save_rate", "share_rate", "like_rate", "comment_rate", "cap_words", "hashtags", "slides_seen")},
                             **{k: shr(B, k) for k in ("cap_question", "cap_save", "cap_number", "cap_you")}),
           by_topic={}, top10=[dict(handle=s["handle"], views=s["views"], save_rate=round(s["save_rate"], 4), share_rate=round(s["share_rate"], 4), caption=(s.get("caption") or "")[:140]) for s in S[:12]],
           best_save_rate=[dict(handle=s["handle"], views=s["views"], save_rate=round(s["save_rate"], 4), caption=(s.get("caption") or "")[:120]) for s in sorted([s for s in S if s["views"] > 50000], key=lambda s: -s["save_rate"])[:10]])
for t in sorted({s["topic"] for s in S}):
    R = [s for s in S if s["topic"] == t]
    out["by_topic"][t] = dict(n=len(R), median_views=med(R, "views"), save_rate=med(R, "save_rate"), share_rate=med(R, "share_rate"))
json.dump(out, open(d / "summary.json", "w"), indent=1); print(json.dumps({k: out[k] for k in ("n", "median_views", "p90", "top_third", "bottom_third", "by_topic")}, indent=0))
