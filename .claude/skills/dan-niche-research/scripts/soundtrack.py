"""soundtrack.py: what music a creator actually uses, video by video.

  measure <handle> [--shazam] [--force]

For every video in creator-teardowns/<handle>/videos.json that the teardown downloaded (video/<id>.mp4 or
audio/<id>.*), writes video/<id>.track.json and the creator's soundtracks.json:
  1. platform metadata (yt-dlp, no download): YouTube "Music in this video" (track / artist / album),
     TikTok sound title and author ("original sound - x" means the creator's own audio or a re-upload).
  2. fingerprint (--shazam, needs the shazamio package in the tool venv): three 12 s windows where the music is
     clearest (no words in the transcript, else 20/50/80 % of the video); the title found most often wins.
  3. character, from the audio itself in the stretches between words: tempo (BPM), how percussive it is
     (drum hits per second and the share of energy in sharp onsets), brightness, how far under the voice it sits
     (from the teardown's sound.json), and a one-word mood tag:
       ambient (no beat, soft), cinematic (no steady beat, wide swells), lofi (60-95 BPM, soft beat),
       beat (a steady beat over 95 BPM), none (no music found).
Nothing here identifies a song from character alone: an unidentified track stays "unidentified" with its tags.
Run with the tool venv python (numpy, ffmpeg)."""
import argparse, asyncio, collections, json, re, subprocess, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[4]


def slug(h):
    """the teardown's folder name for a handle (fetch.py slug)"""
    return re.sub(r"[^a-z0-9._-]", "", h.lstrip("@").lower())
VPY = Path.home() / ".ai-video-editor/venv/bin/python"
SR = 22050


def tear(handle): return ROOT / "creator-teardowns" / slug(handle)


def media_of(d, vid):
    for p in [d / "video" / f"{vid}.mp4", *sorted((d / "audio").glob(f"{vid}.*"))]:
        if p.exists(): return p
    return None


def load(p, ss=None, t=None):
    a = ["ffmpeg", "-v", "error"] + (["-ss", f"{ss:.2f}"] if ss is not None else []) + (["-t", f"{t:.2f}"] if t else []) + ["-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.float32).copy()


def words_of(d, vid):
    p = d / "transcripts" / f"{vid}.json"
    if not p.exists(): return []
    j = json.load(open(p)); W = j.get("words") if isinstance(j, dict) else None
    if W is None:
        segs = j.get("segments", j) if isinstance(j, dict) else j
        W = [w for s in segs if isinstance(s, dict) for w in s.get("words", [])]
    out = []
    for w in W:
        if not isinstance(w, dict) or w.get("type", "word") != "word": continue
        s = w.get("start", w.get("s")); e = w.get("end", w.get("e"))
        if s is not None and e is not None: out.append((float(s), float(e)))
    return out


def gaps(words, dur, min_len=0.35):
    g, t = [], 0.0
    for s, e in sorted(words):
        if s - t >= min_len: g.append((t, s))
        t = max(t, e)
    if dur - t >= min_len: g.append((t, dur))
    return g


def metadata(url):
    exe = [str(VPY), "-m", "yt_dlp"] if VPY.exists() else ["yt-dlp"]
    r = subprocess.run(exe + ["-J", "--skip-download", "--no-warnings", url], capture_output=True, text=True, timeout=120)
    try: j = json.loads(r.stdout)
    except Exception: return {}
    m = {k: j.get(k) for k in ("track", "artist", "artists", "album", "creator", "alt_title") if j.get(k)}
    desc = j.get("description") or ""
    hit = re.search(r"(?im)^\s*(?:music|song|track|sound)\s*[:\-]\s*(.+)$", desc)
    if hit: m["description_music"] = hit.group(1).strip()[:160]
    return m


def character(y, words, dur, sound):
    sp = [(int(a * SR), int(b * SR)) for a, b in gaps(words, dur)] if words else [(0, len(y))]
    x = np.concatenate([y[a:b] for a, b in sp if b - a > SR * .3]) if sp else y
    if len(x) < SR * 2: x = y
    H = 512; n = len(x) // H
    if n < 50: return dict(bpm=None, percussive=None, brightness_hz=None, tag="none")
    fr = x[: n * H].reshape(n, H) * np.hanning(H)
    S = np.abs(np.fft.rfft(fr, axis=1))
    flux = np.maximum(np.diff(S, axis=0), 0).sum(1); flux = (flux - flux.mean()) / (flux.std() + 1e-9)
    ac = np.correlate(flux, flux, "full")[len(flux) - 1:]; fps = SR / H
    lo, hi = int(fps * 60 / 180), int(fps * 60 / 55)
    lag = lo + int(np.argmax(ac[lo:hi])) if hi < len(ac) else None
    beat_strength = float(ac[lag] / (ac[0] + 1e-9)) if lag else 0.0
    bpm = round(60 * fps / lag, 1) if lag and beat_strength > .12 else None
    onsets = int(((flux[1:-1] > 2.5) & (flux[1:-1] > flux[:-2]) & (flux[1:-1] >= flux[2:])).sum())
    per_s = round(onsets / (len(x) / SR), 2)
    freqs = np.fft.rfftfreq(H, 1 / SR); bright = int((S * freqs).sum() / (S.sum() + 1e-9))
    music = (sound or {}).get("music") or {}
    if music and music.get("present") is False and per_s < .3: tag = "none"
    elif bpm is None: tag = "cinematic" if bright < 1800 and per_s < .8 else "ambient"
    elif bpm < 95: tag = "lofi"
    else: tag = "beat"
    return dict(bpm=bpm, beat_strength=round(beat_strength, 2), onsets_per_s=per_s, brightness_hz=bright,
                under_voice_db=music.get("level_db"), music_span_s=music.get("span_s"), tag=tag)


def shazam(p, words, dur):
    try:
        from shazamio import Shazam
    except ImportError:
        return {"error": "shazamio not installed in the tool venv"}
    g = sorted(gaps(words, dur, 1.5), key=lambda ab: -(ab[1] - ab[0]))[:3] if words else []
    starts = [max(0, (a + b) / 2 - 6) for a, b in g] or [dur * f for f in (.2, .5, .8)]
    tmp = Path(p).with_suffix(".shz.wav"); found = []

    async def go():
        sz = Shazam()
        for s in starts:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s:.2f}", "-t", "12", "-i", str(p), "-ac", "1", "-ar", "44100", str(tmp)])
            try:
                r = await sz.recognize(str(tmp))
                t = r.get("track") or {}
                if t: found.append((t.get("title"), t.get("subtitle"), t.get("url")))
            except Exception as e:
                found.append(("error", str(e)[:80], None))
    asyncio.run(go()); tmp.unlink(missing_ok=True)
    good = [f for f in found if f[0] and f[0] != "error"]
    if not good: return {"title": None, "tries": len(starts)}
    (title, artist, url), votes = collections.Counter(good).most_common(1)[0]
    return {"title": title, "artist": artist, "url": url, "votes": votes, "tries": len(starts)}


def cmd_measure(a):
    d = tear(a.handle); V = json.load(open(d / "videos.json"))["videos"]; rows = []
    for v in V:
        p = media_of(d, v["id"])
        if not p: continue
        o = d / "video" / f"{v['id']}.track.json"
        if o.exists() and not a.force: rows.append(json.load(open(o))); continue
        y = load(p); dur = len(y) / SR; W = words_of(d, v["id"])
        snd = d / "video" / f"{v['id']}.sound.json"; sound = json.load(open(snd)) if snd.exists() else None
        r = dict(id=v["id"], views=v.get("view_count"), vs_median=v.get("vs_median"), url=v.get("webpage_url"),
                 meta=metadata(v["webpage_url"]) if v.get("webpage_url") else {}, character=character(y, W, dur, sound))
        if a.shazam: r["shazam"] = shazam(p, W, dur)
        m, s = r["meta"], r.get("shazam") or {}
        r["song"] = (f"{s['title']} - {s.get('artist')}" if s.get("title") else
                     f"{m['track']} - {m.get('artist') or ', '.join(m.get('artists') or [])}" if m.get("track") else
                     m.get("description_music") or ("none" if r["character"]["tag"] == "none" else "unidentified"))
        json.dump(r, open(o, "w"), indent=1); rows.append(r)
        print(f"  {v['id']}  {r['song'][:60]:60s}  {r['character']['tag']:9s} bpm {r['character']['bpm']}", flush=True)
    songs = collections.Counter(r["song"] for r in rows if r["song"] not in ("none", "unidentified"))
    tags = collections.Counter(r["character"]["tag"] for r in rows)
    json.dump(dict(handle=a.handle, videos=rows, songs=songs.most_common(), tags=tags.most_common()), open(d / "soundtracks.json", "w"), indent=1)
    print(f"soundtracks.json: {len(rows)} videos; songs {dict(songs.most_common(5))}; tags {dict(tags)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="cmd", required=True)
    m = sp.add_parser("measure"); m.add_argument("handle"); m.add_argument("--shazam", action="store_true"); m.add_argument("--force", action="store_true")
    a = ap.parse_args(); cmd_measure(a)


if __name__ == "__main__":
    main()
