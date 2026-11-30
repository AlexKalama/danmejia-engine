"""synthesize.py: what is working across the niche, and where Dan differs.

  synthesize.py <run> [--handles a,b,c] [--mine danfreemind]

Reads every creator of research/<run>/creators.json (ranked + manual; or --handles) that has a teardown in
creator-teardowns/<handle>/ and joins, per video: views and x-median (videos.json), pace and voice (metrics.json),
the first 3 s (report.json hooks), cuts / shots / zooms (visual.json), effects and music (sound.json),
the song and its character (track.json), named transitions (transitions.json), captions (look.json).
A winner is a video at 2x or more of its own creator's median (the teardown's rule), so a small channel's
breakout counts as much as a big channel's.

Writes research/<run>/:
  videos.csv      one row per video, every field
  findings.json   winners vs the rest (medians, shares, n) for every field, the hook bank, the soundtrack board,
                  the transition board, and Dan's own numbers for the same fields
  FINDINGS.md     the same as tables; the narrative and the recommendations are written on top of it (SKILL.md step 6)
Numbers only: nothing here decides what Dan should change."""
import argparse, re, collections, csv, json, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]


def slug(h):
    """the teardown's folder name for a handle (fetch.py slug)"""
    return re.sub(r"[^a-z0-9._-]", "", h.lstrip("@").lower())
NUM = ["duration_s", "wpm", "first_word_at", "sent_len_median", "pauses_per_min", "you_per_100w", "first_cut_s", "cuts_in_hook",
       "face_pct", "cuts_per_10s", "median_shot_s", "zooms_per_min", "sfx_per_min", "music_level_db", "bpm", "transitions_per_min",
       "caption_size_pct", "words_per_caption", "caption_y_pct"]
CAT = ["music_tag", "has_music", "title_on_screen", "caption_case", "caption_present", "caption_entrance"]


def J(p, default=None):
    try: return json.load(open(p))
    except Exception: return default


def rows_for(handle):
    d = ROOT / "creator-teardowns" / slug(handle); V = J(d / "videos.json")
    if not V: return []
    M = {m["id"]: m for m in (J(d / "metrics.json", []) or [])}
    Hk = {h["id"]: h for h in ((J(d / "report.json", {}) or {}).get("hooks") or [])}
    out = []
    for v in V["videos"]:
        vid = v["id"]; vd = d / "video"
        vis, snd, trk, trn, look = (J(vd / f"{vid}.{k}.json") for k in ("visual", "sound", "track", "transitions", "look"))
        if not any((vis, snd, M.get(vid))): continue
        m, h = M.get(vid, {}), Hk.get(vid, {}); cap = (look or {}).get("captions") or {}
        mus = (snd or {}).get("music") or {}; ch = (trk or {}).get("character") or {}
        r = dict(handle=handle, platform=V.get("platform"), id=vid, title=v.get("title"), url=v.get("webpage_url"),
                 views=v.get("view_count"), vs_median=v.get("vs_median"), winner=(v.get("vs_median") or 0) >= 2,
                 duration_s=m.get("duration_s") or (vis or {}).get("duration_s"), wpm=m.get("wpm"), first_word_at=m.get("first_word_at"),
                 sent_len_median=m.get("sent_len_median"), pauses_per_min=m.get("pauses_per_min"), you_per_100w=m.get("you_per_100w"),
                 opening_line=h.get("opening_line"), first_cut_s=h.get("first_cut_s"), cuts_in_hook=h.get("cuts_in_hook"),
                 face_pct=h.get("face_pct"), title_on_screen=bool(h.get("title_on_screen")),
                 cuts_per_10s=(vis or {}).get("cuts_per_10s"), median_shot_s=(vis or {}).get("median_shot_s"), zooms_per_min=(vis or {}).get("zooms_per_min"),
                 sfx_per_min=(snd or {}).get("sfx_per_min"), has_music=mus.get("present"), music_level_db=mus.get("level_db"),
                 song=(trk or {}).get("song"), music_tag=ch.get("tag"), bpm=ch.get("bpm"),
                 transitions_per_min=(trn or {}).get("per_min"), transition_kinds=json.dumps((trn or {}).get("kinds") or {}),
                 caption_present=cap.get("present"), caption_size_pct=cap.get("size_pct"), words_per_caption=cap.get("words_per_caption"),
                 caption_y_pct=cap.get("y_pct"), caption_case=cap.get("case"), caption_entrance=cap.get("entrance"))
        out.append(r)
    return out


def med(xs):
    xs = [x for x in xs if isinstance(x, (int, float)) and not isinstance(x, bool)]
    return (round(statistics.median(xs), 2), len(xs)) if xs else (None, 0)


def share(rows, k):
    c = collections.Counter(str(r.get(k)) for r in rows if r.get(k) is not None); n = sum(c.values()) or 1
    return {v: round(x / n, 2) for v, x in c.most_common()}, sum(c.values())


def tkinds(rows):
    c = collections.Counter()
    for r in rows: c.update(json.loads(r["transition_kinds"] or "{}"))
    n = sum(c.values()) or 1
    return {k: round(v / n, 3) for k, v in c.most_common()}, sum(c.values())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run"); ap.add_argument("--handles"); ap.add_argument("--mine", default="danfreemind"); a = ap.parse_args()
    rd = ROOT / "research" / a.run; rd.mkdir(parents=True, exist_ok=True)
    if a.handles: hs = a.handles.split(",")
    else:
        C = J(rd / "creators.json", {}) or {}
        hs = [c["handle"] for c in C.get("ranked", [])] + [m["handle"] for m in C.get("manual", [])]
    R = [r for h in hs if h != a.mine for r in rows_for(h)]; mine = rows_for(a.mine)
    if not R: raise SystemExit("no teardown data for these creators yet (run the teardown steps first)")
    keys = list(R[0].keys())
    with open(rd / "videos.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); [w.writerow(r) for r in R + mine]
    Wn, Rs = [r for r in R if r["winner"]], [r for r in R if not r["winner"]]
    F = dict(run=a.run, creators=sorted({r["handle"] for r in R}), videos=len(R), winners=len(Wn), rest=len(Rs), mine=a.mine, mine_videos=len(mine),
             numeric={}, categorical={}, transitions={}, hooks=[], soundtracks=[])
    for k in NUM:
        F["numeric"][k] = dict(winners=med(r.get(k) for r in Wn), rest=med(r.get(k) for r in Rs), all=med(r.get(k) for r in R), dan=med(r.get(k) for r in mine))
    for k in CAT:
        F["categorical"][k] = dict(winners=share(Wn, k), rest=share(Rs, k), dan=share(mine, k))
    F["transitions"] = dict(winners=tkinds(Wn), rest=tkinds(Rs), dan=tkinds(mine))
    F["hooks"] = [dict(handle=r["handle"], views=r["views"], vs_median=r["vs_median"], line=r["opening_line"], first_cut_s=r["first_cut_s"], url=r["url"])
                  for r in sorted(R, key=lambda r: -(r["vs_median"] or 0)) if r.get("opening_line")][:25]
    sb = collections.defaultdict(lambda: dict(videos=0, winners=0, creators=set(), best_views=0, tag=None))
    for r in R:
        s = r.get("song")
        if not s or s in ("none", "unidentified"): continue
        e = sb[s]; e["videos"] += 1; e["winners"] += int(r["winner"]); e["creators"].add(r["handle"]); e["best_views"] = max(e["best_views"], r["views"] or 0); e["tag"] = r.get("music_tag")
    F["soundtracks"] = sorted(({**v, "song": k, "creators": sorted(v["creators"])} for k, v in sb.items()), key=lambda x: (-x["winners"], -x["videos"], -x["best_views"]))[:40]
    json.dump(F, open(rd / "findings.json", "w"), indent=1, default=str)

    fmt = lambda t: "-" if t[0] is None else f"{t[0]} (n={t[1]})"
    L = [f"# What is working in the niche ({a.run})", "",
         f"{len(F['creators'])} creators, {len(R)} videos ({len(Wn)} winners at 2x+ their own median, {len(Rs)} others). Dan = @{a.mine} ({len(mine)} videos).", "",
         "## Numbers (medians)", "", "| Field | Winners | Others | Dan |", "|---|---|---|---|"]
    for k, v in F["numeric"].items(): L.append(f"| {k} | {fmt(v['winners'])} | {fmt(v['rest'])} | {fmt(v['dan'])} |")
    L += ["", "## Choices (share of videos)", "", "| Field | Winners | Others | Dan |", "|---|---|---|---|"]
    for k, v in F["categorical"].items(): L.append(f"| {k} | {v['winners'][0]} | {v['rest'][0]} | {v['dan'][0]} |")
    L += ["", "## Transitions (share of all transitions)", "", f"- Winners: {F['transitions']['winners'][0]}", f"- Others: {F['transitions']['rest'][0]}", f"- Dan: {F['transitions']['dan'][0]}",
          "", "## Hook bank (opening lines, best ratio first)", "", "| Creator | Views | x median | First cut | Opening line |", "|---|---|---|---|---|"]
    for h in F["hooks"]: L.append(f"| @{h['handle']} | {h['views']:,} | {h['vs_median']} | {h['first_cut_s']} | {(h['line'] or '').replace('|', '/')} |" if h["views"] else "")
    L += ["", "## Soundtracks", "", "| Song | Videos | Winners | Creators | Best views | Character |", "|---|---|---|---|---|---|"]
    for s in F["soundtracks"]: L.append(f"| {s['song']} | {s['videos']} | {s['winners']} | {', '.join(s['creators'])} | {s['best_views']:,} | {s['tag']} |")
    if not F["soundtracks"]: L.append("| (no song identified: run soundtrack.py with --shazam, see SKILL.md) | | | | | |")
    (rd / "FINDINGS.md").write_text("\n".join(L) + "\n")
    print(f"findings: {len(F['creators'])} creators, {len(R)} videos, {len(Wn)} winners -> {rd / 'FINDINGS.md'}")


if __name__ == "__main__":
    main()
