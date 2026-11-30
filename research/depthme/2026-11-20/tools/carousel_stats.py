"""carousel_stats.py <carousels_dir>: for every "handle id topic" line of search_photo_raw.txt, read the public
post's numbers through yt-dlp (photo posts resolve under /video/<id>): views, likes, comments, shares, saves,
caption, sound, date. Nothing downloaded. 1.5 s between calls; stops on HTTP 429. -> stats.json"""
import json, subprocess, sys, time
from pathlib import Path
d = Path(sys.argv[1]); out = d / "stats.json"
S = {s["id"]: s for s in (json.load(open(out)) if out.exists() else [])}
VPY = str(Path.home() / ".ai-video-editor/venv/bin/python")
for line in open(d / "search_photo_raw.txt"):
    h, i, topic = line.split()
    if i in S: continue
    r = subprocess.run([VPY, "-m", "yt_dlp", "--no-update", "-J", "--skip-download", f"https://www.tiktok.com/@{h}/video/{i}"], capture_output=True, text=True, timeout=120)
    if "429" in r.stderr: print("HTTP 429, stopping"); break
    try: j = json.loads(r.stdout); assert j
    except Exception: print("fail", h, i, r.stderr[-120:].strip()); continue
    S[i] = dict(id=i, handle=h, topic=topic, views=j.get("view_count"), likes=j.get("like_count"), comments=j.get("comment_count"),
                shares=j.get("repost_count"), saves=j.get("save_count"), caption=j.get("description"), track=j.get("track"),
                artist=j.get("artist"), timestamp=j.get("timestamp"), duration=j.get("duration"))
    print(f"{h:26s} {S[i]['views'] or 0:>11,} views {S[i]['saves'] or 0:>9,} saves", flush=True)
    json.dump(list(S.values()), open(out, "w"), indent=1); time.sleep(1.5)
