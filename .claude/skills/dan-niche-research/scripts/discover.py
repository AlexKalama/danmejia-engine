"""discover.py: find the top-performing creators in Dan's niche (YouTube search via yt-dlp, no API key).

  search <run> [--queries FILE] [--per-query 40] [--max-dur 180]
      runs every query (default: the `## Queries` list in references/niche.md) as a YouTube search and keeps
      short videos -> research/<run>/search.json (one row per video: views, channel, handle, query)
  rank <run> [--top 30] [--shorts 60] [--min-hits 1]
      takes the channels that showed up most / biggest, lists each channel's Shorts tab (the last --shorts
      uploads, view counts only, nothing downloaded) and scores them -> research/<run>/creators.json + creators.md
  add <run> <handle> --platform tiktok|youtube|instagram [--note TEXT]
      adds a creator by hand (TikTok and Instagram are not searchable through yt-dlp)

Score: what a creator's typical Short gets (median views) and how often one breaks out (share of uploads at
3x or more of their own median). score = median_views * (1 + 2 * outlier_rate), so a channel that lives off one
viral video ranks below one that wins consistently. Dan's own channels are skipped (--mine)."""
import argparse, json, math, os, re, statistics, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SKILL = Path(__file__).resolve().parents[1]
VPY = Path.home() / ".ai-video-editor/venv/bin/python"
MINE = {"danfreemind", "danmejia", "danmejia3d", "depthmeapp", "depthme"}


def ytdlp(*args, timeout=240):
    exe = [str(VPY), "-m", "yt_dlp"] if VPY.exists() else ["yt-dlp"]
    r = subprocess.run(exe + ["--no-warnings", "--ignore-errors", *args], capture_output=True, text=True, timeout=timeout)
    try:
        return (json.loads(r.stdout) if r.stdout.strip() else None) or {}
    except json.JSONDecodeError:
        return {}


def run_dir(run):
    d = ROOT / "research" / run
    d.mkdir(parents=True, exist_ok=True)
    return d


def queries(path=None):
    txt = open(path).read() if path else (SKILL / "references/niche.md").read_text()
    if not path:
        txt = txt.split("## Queries", 1)[1].split("\n## ", 1)[0]
    return [re.sub(r"^[-*]\s*", "", l).strip().strip("`") for l in txt.splitlines() if l.strip().startswith(("-", "*"))] if not path else \
        [l.strip() for l in txt.splitlines() if l.strip() and not l.startswith("#")]


def handle_of(e):
    h = (e.get("uploader_id") or "").lstrip("@")
    return h or (e.get("channel_id") or "")


def cmd_search(a):
    d = run_dir(a.run); qs = queries(a.queries); rows = {}
    print(f"{len(qs)} queries x {a.per_query} results", flush=True)
    for q in qs:
        j = ytdlp("--flat-playlist", "-J", f"ytsearch{a.per_query}:{q}")
        n = 0
        for e in j.get("entries") or []:
            if not e or not e.get("id"): continue
            dur = e.get("duration")
            if a.max_dur and dur and dur > a.max_dur: continue
            h = handle_of(e)
            if h.lower() in MINE: continue
            r = rows.setdefault(e["id"], dict(id=e["id"], title=e.get("title"), views=e.get("view_count") or 0, duration=dur,
                                               channel=e.get("channel"), channel_id=e.get("channel_id"), handle=h,
                                               url=f"https://www.youtube.com/shorts/{e['id']}", queries=[]))
            r["queries"].append(q); n += 1
        print(f"  {n:3d} kept  {q}", flush=True)
    out = sorted(rows.values(), key=lambda r: -r["views"])
    json.dump(out, open(d / "search.json", "w"), indent=1)
    print(f"search.json: {len(out)} videos from {len({r['handle'] for r in out})} channels")


def tab_stats(cid, tab, limit):
    j = ytdlp("--flat-playlist", "-J", "--playlist-end", str(limit), f"https://www.youtube.com/channel/{cid}/{tab}")
    v = [x for x in ((e or {}).get("view_count") or 0 for e in (j.get("entries") or [])) if x > 0]
    if len(v) < 5: return j, None
    med = statistics.median(v); orate = round(sum(x >= 3 * med for x in v) / len(v), 3)
    return j, dict(listed=len(v), median_views=int(med), p90_views=int(sorted(v)[int(.9 * (len(v) - 1))]), max_views=max(v),
                   outlier_rate=orate, score=int(med * (1 + 2 * orate)))


def channel_stats(cid, limit):
    """the channel's Shorts tab and its long-video tab, scored separately; the creator's score is the better of the two"""
    j1, sh = tab_stats(cid, "shorts", limit)
    j2, lg = tab_stats(cid, "videos", limit)
    if not sh and not lg: return None
    meta = j1 if j1.get("channel") else j2
    best = max((x for x in (sh, lg) if x), key=lambda x: x["score"])
    return dict(subscribers=meta.get("channel_follower_count"), handle=(meta.get("uploader_id") or "").lstrip("@"),
                title=meta.get("channel") or meta.get("title"), shorts=sh, long=lg,
                format="shorts" if best is sh else "long", **{k: best[k] for k in ("median_views", "p90_views", "max_views", "outlier_rate", "score")})


def cmd_rank(a):
    d = run_dir(a.run); S = json.load(open(d / "search.json")); by = {}
    for r in S:
        c = by.setdefault(r["channel_id"], dict(channel_id=r["channel_id"], channel=r["channel"], handle=r["handle"], hits=0, hit_views=0, queries=set()))
        c["hits"] += 1; c["hit_views"] += r["views"]; c["queries"].update(r["queries"])
    cand = sorted((c for c in by.values() if c["hits"] >= a.min_hits), key=lambda c: -(c["hit_views"] * math.log2(1 + c["hits"])))[: a.top * 2]
    out = []
    for i, c in enumerate(cand, 1):
        st = channel_stats(c["channel_id"], a.shorts)
        print(f"  [{i}/{len(cand)}] {c['channel']}: " + (f"{st['format']} median {st['median_views']:,} breakouts {st['outlier_rate']:.0%}" if st else "too few uploads"), flush=True)
        if not st: continue
        c.update(st); c["queries"] = sorted(c["queries"]); c["platform"] = "youtube"
        c["views_per_sub"] = round(st["median_views"] / st["subscribers"], 3) if st.get("subscribers") else None
        out.append(c); time.sleep(.5)
    out = sorted(out, key=lambda c: -c["score"])[: a.top]
    manual = json.load(open(d / "creators.json")).get("manual", []) if (d / "creators.json").exists() else []
    json.dump(dict(run=a.run, ranked=out, manual=manual), open(d / "creators.json", "w"), indent=1)
    L = [f"# Top creators in the niche ({a.run})", "", "Score = median views x (1 + 2 x share of uploads at 3x their median), from the last "
         f"{a.shorts} uploads of the channel's Shorts tab and of its long-video tab; the better tab counts. Views only, nothing downloaded.", "",
         "| # | Creator | Handle | Subs | Best tab | Median views | p90 | Breakouts | Shorts median | Long median | Score | Found by |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    n_ = lambda x: f"{x:,}" if isinstance(x, int) else "-"
    for i, c in enumerate(out, 1):
        L.append(f"| {i} | {c['title'] or c['channel']} | @{c['handle']} | {n_(c.get('subscribers'))} | {c['format']} | {n_(c['median_views'])} | {n_(c['p90_views'])} | "
                 f"{c['outlier_rate']:.0%} | {n_((c['shorts'] or {}).get('median_views'))} | {n_((c['long'] or {}).get('median_views'))} | {n_(c['score'])} | {'; '.join(c['queries'][:2])} |")
    for m in manual: L.append(f"| + | {m['handle']} ({m['platform']}, added by hand) | @{m['handle']} | | | | | | | {m.get('note', '')} |")
    (d / "creators.md").write_text("\n".join(L) + "\n")
    print(f"creators.json / creators.md: {len(out)} ranked, {len(manual)} added by hand")


def cmd_add(a):
    d = run_dir(a.run); p = d / "creators.json"
    C = json.load(open(p)) if p.exists() else dict(run=a.run, ranked=[], manual=[])
    C["manual"] = [m for m in C.get("manual", []) if m["handle"] != a.handle] + [dict(handle=a.handle, platform=a.platform, note=a.note or "")]
    json.dump(C, open(p, "w"), indent=1); print("added", a.handle, a.platform)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("search"); s.add_argument("run"); s.add_argument("--queries"); s.add_argument("--per-query", type=int, default=40); s.add_argument("--max-dur", type=float, default=0)
    r = sp.add_parser("rank"); r.add_argument("run"); r.add_argument("--top", type=int, default=30); r.add_argument("--shorts", type=int, default=60); r.add_argument("--min-hits", type=int, default=1)
    m = sp.add_parser("add"); m.add_argument("run"); m.add_argument("handle"); m.add_argument("--platform", default="tiktok", choices=["tiktok", "youtube", "instagram"]); m.add_argument("--note")
    a = ap.parse_args(); {"search": cmd_search, "rank": cmd_rank, "add": cmd_add}[a.cmd](a)


if __name__ == "__main__":
    main()
