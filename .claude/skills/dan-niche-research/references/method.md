# Method, outputs and limits

## 1. Where things go
| Path | What |
|---|---|
| `research/<run>/search.json` | every search hit: video id, title, views, channel, handle, the queries that found it |
| `research/<run>/creators.json`, `creators.md` | ranked channels (Shorts tab and long tab stats, score), plus creators added by hand |
| `creator-teardowns/<slug>/` | the creator-teardown output per creator (`videos.json`, `transcripts/`, `metrics.json`, `video/<id>.{visual,look,sound,graphics}.json`, `look.md`, `report.json`, `teardown.html`, `style.json`) plus this skill's `video/<id>.track.json`, `soundtracks.json`, `video/<id>.transitions.json`, `transitions.json`. `<slug>` = the handle lower-cased without `@` |
| `research/<run>/videos.csv`, `findings.json`, `FINDINGS.md` | the cross-creator synthesis |
| `research/<run>/REPORT.md` | the written report (Claude), published as a page |

## 2. Discovery (`discover.py`)
- YouTube search through yt-dlp (no API key), `--per-query` results per query. yt-dlp's search returns regular videos and leaves out the Shorts shelf, so discovery finds **channels**, and ranking reads each channel's own Shorts tab and long-video tab (the last `--shorts` uploads, view counts only).
- Per tab: median views, p90, max, breakout rate (share at 3x or more of the median), score = median x (1 + 2 x breakout rate). The creator's score is the better tab; `format` says which.
- `views_per_sub` is not used in the score (subscriber counts are rounded and often hidden).
- Dan's own channels are skipped (`MINE` in the script).
- Verified 2026-11-20 on two queries: 9 channels found, ranked @BuddhismInEnglish (Shorts median 268,000), @BuddhaMotivation-inEnglish (Shorts median 229,500), @Einzelgänger (long median 105,000) ...

## 3. The teardown (vendor creator-teardown)
What it measures per video (see its `references/look-pass.md`, `teardown-page.md`): words and pace (WPM per third, pauses, fillers, sentence length, "you" rate), the first 3 s (face share, title on screen, first cut, first caption, opening line, cuts in the hook), cuts and their kinds (hard, jump, dissolve, whip, mask, match), shot lengths, zoom punches and pushes, pans, captions (place, size, case, colours, words per caption, entrance), graphics (kind, place, entrance ease), sound effects (click, pop, impact, ding, whoosh, riser) and whether a music bed plays and how far under the voice, winners vs control, and an AI-tell scan. Winners = 2x or more of the creator's median views.

## 4. Soundtracks (`soundtrack.py`)
1. Metadata (`yt-dlp -J`, no download): `track`, `artist(s)`, `album` (YouTube "Music in this video", TikTok sound), or a "Music:" line in the description.
2. `--shazam`: three 12 s windows in the longest stretches without words (else 20/50/80 % of the video), each sent to Shazam's recognizer through the `shazamio` package; the title found most often wins (`votes` of `tries`). Under a talking voice Shazam often fails; music-only intros and outros work best. This sends short audio clips of the public video to Shazam's service.
3. Character, from the gaps between words: BPM (onset autocorrelation, 55-180 BPM, only when the beat is clear), beat strength, onsets per second, spectral brightness, level under the voice (teardown sound.json), tag: `none` / `ambient` / `cinematic` / `lofi` (60-95 BPM) / `beat` (> 95 BPM).
- Song = Shazam title, else metadata track, else the description line, else `unidentified` (music found, name unknown) or `none`.
- Limits: a re-upload of a popular song under "original sound" stays unidentified without Shazam; the mood tag is a rough guide, not a genre.

## 5. Transitions (`transitions.py`)
For every teardown cut, the frames 0.3 s either side (160x90 RGB):
| Kind | Test |
|---|---|
| cover-frame | a cut in the first 0.2 s: the video opens on a title / thumbnail frame |
| flash / flash-warm | a frame 35+ luma brighter and 1.35x over both sides; warm when red exceeds blue by 25 (sunset flash, light leak) |
| dip | the cut frames fall under luma 22 with both sides over 40 |
| glitch | red and blue edges line up 25 % better shifted sideways at the cut and not around it (RGB split) |
| blur | sharpness at the cut under 45 % of both sides |
| zoom | a zoom punch over 1.15x or under 0.87x within 0.15 s |
| whip, dissolve, mask, match, jump, hard | the teardown's own kind when none of the above |
Each carries the effects within 0.25 s (sound.json), so "whoosh on whips" shows up.
- Verified 2026-11-20: the book-doc intro's two sunset flashes read `flash-warm`, its three plain cuts `hard`, a synthetic 4 px RGB split `glitch`; @BuddhaMotivation-inEnglish's Shorts both open on a 2-frame title card (`cover-frame`).
- Limits: slides, spins and light leaks without a bright peak fall back to the teardown's kind; the Gemini look pass names them in words (`look.md`).

## 6. REPORT.md template
```
# Niche research <run>: what works, and what Dan should test
Creators studied (n videos each), Dan's baseline n. One line on how winners were defined.
## The 5 findings that matter (each: the measure, winners vs rest vs Dan, n, confidence)
## Hooks that work (patterns + 2-3 example lines each, creator and views)
## Soundtracks (songs / moods winners use; licensable? nearest DAN SOUNDTRAX track)
## Transitions, pace, captions, graphics (winners' mix vs Dan's)
## Tests for Dan (3-7: change, skill it touches, the number it should move, how we'll know in 2 weeks)
## Where a finding conflicts with Dan's own rules (his rule stands; the data, for him to decide)
## Limits of this run (n, platforms missing, unidentified music share)
```

## 7. Cost and time
- Discovery: free; ~5 s per query, ~5-10 s per channel ranked.
- Teardown: ~10 s per video download + transcription on a 14-core Mac, ~40 s per video for look.py; ElevenLabs Scribe and Gemini only with keys the user saved (Scribe costs ~$0.22 per audio hour: give the estimate before 10+ videos).
- Disk: delete `video/*.mp4` per creator after step 3.
