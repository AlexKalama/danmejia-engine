# Worked example: episode 1 "Why Your Mind Always Wants More"

Built 2026-11-18 .. 11-20 in `edits/book-doc/` (read it, never write there while another session renders), delivered as `out/2026-11-20/pending/BOOK-DOC-EP1/` and Drive "YOUTUBE LONG VIDEOS" as "WHY YOUR MIND ALWAYS WANTS MORE - V2 (4K).mp4" (913.63 s). Numbers below come from its files so a rebuild can be checked.

Setup for a new episode:
```bash
mkdir -p edits/<ep>/{vo,gfx,broll4k,seg,out,qa,intro/clips,chunks4k}
cp .claude/skills/dan-book-doc/scripts/*.py .claude/skills/dan-book-doc/scripts/script.md edits/<ep>/
cp .claude/skills/dan-book-doc/scripts/vo/*.py edits/<ep>/vo/
cp .claude/skills/dan-book-doc/scripts/gfx/*.py edits/<ep>/gfx/
cp .claude/skills/dan-book-doc/references/broll-brief.md edits/<ep>/broll4k/BRIEF.md
cd edits/<ep>; P=~/.ai-video-editor/venv/bin/python
```
Scripts use paths relative to their own folder (`HERE`), except absolute asset paths (fonts, HUB, lumpi-river textures, the HyperFrames binary in `gfx/kit.py`). **Content** marks what each episode rewrites. `script.md` is Dan's ep 1 script (the plan and the beats search it word by word).

## 1. VO (`vo/`)
1. Dan's WAV → `vo/vo_raw.wav`; `~/.local/bin/ffmpeg -i vo/vo_raw.wav -ac 1 -ar 16000 vo/vo16.wav`.
2. `$P vo/tx_small.py` → `vo/tx_small.json` (small.en word times; `edit.py` aligns these to the script). `vo/tx.py` is the large-v3 pass (`vo/tx.json`) for reading / spot checks.
3. `$P vo/edit.py` → `vo/voice_edit.wav` (48 kHz, cleaned), `vo/words.json` (script words with edited times), `vo/cuts.json`. It imports `beats.py` for the section starts, so write `beats.py` first (step 2) or at least its section markers.
4. Check: `ffmpeg -i vo/voice_edit.wav -ac 1 -ar 16000 vo/edit16.wav` → `$P vo/tx_edit.py` → `vo/tx_edit.json`; diff its words against `script.md` (no word may be missing). Ep 1: 17:48 → 14:52 (892.13 s).

## 2. Beat sheet and plan
- `beats.py` (**content**): `B` = 195 beats `(script phrase, kind, key)`; each starts on the first word of its phrase, searched forward. Kinds: `b` B-roll slot, `g` full-frame graphic (ep 1: hedonic, hedonic2, phone, money, agreement, loop, missing, equation, fork, calendar, nochange, finish, book, bookcta, cta), `dv` divider (dv_money, dv_relationships, dv_comparison, dv_wanting, dv_look, dv_time, dv_problem), `dan` Dan's own B-roll (`intro`, `monk`, `walk` in `shots.py` `DANS`), `k` black hold. `T` = 27 dynamic text moments `(at, style, text, end_at)`.
- `$P plan.py` → `timeline.json` (`dur` 892.13, 1944 words, beats with `t0`/`t1`, texts) + `gfx/cues.json` (per graphic: duration, its words with times relative to its start). B-roll lead-ins and minimum graphic lengths are applied here.

## 3. B-roll
1. `slots.py` (**content**): every `b` key → `K("file.mp4")` (keep a clip already chosen) or `N("cinematography brief")` (source new).
2. Job files `broll4k/job_<name>.json` (written by a short snippet from `timeline.json` + `slots.SLOTS`; no script in the folder): a list of `{"slot", "kind": "new"|"keep", "brief", "file", "t0", "dur", "said"}` where `said` is the line spoken over the slot.
3. One sourcing agent per job file, following `broll4k/BRIEF.md` (Storyblocks MCP: search 4K horizontal footage, thumbnails contact sheet, 4K check, `get_download_url` for the chosen clip only, ffprobe, usable window + subject x). Output `broll4k/manifest_<job>.json`: `{"slot","stock_id","title","details_url","file","width","height","fps","duration","usable_window_s":[a,b],"subject_x","mood","notes"}`. Ep 1: 7 manifests, 192 clips (174 used as B-roll shots). Keep `broll4k/used_stock_ids.json` current so no stock id is picked twice.
4. `$P shots.py` → `shots.json`: ep 1 = 196 shots (174 B-roll, 22 graphics), 26764 frames. It stops on a clip used twice or a gap, prints missing slots and shots longer than their clip window.

## 4. Graphics (HyperFrames)
- `gfx/kit.py`: palette, CSS, `write()`, `render()` (the cached CLI `~/.npm/_npx/702923228c2ce1e6/node_modules/.bin/hyperframes`; `npx hyperframes` 0.9.66 was not downloadable on 2026-11-18; on another machine use any working `hyperframes` binary), `stills()`, `Cue`. `gfx/gx8.py`: shared helpers for the later graphics.
- Build + render each graphic the beats use, then look at its stills sheet (`gfx/qa/<name>.jpg`):
```bash
for g in hedonic hedonic2 phone money agreement loop missing equation fork calendar nochange finish book bookcta cta; do $P gfx/g_$g.py; done
$P gfx/g_divider.py            # every divider in gfx/dividers.py (content: DV)
$P gfx/g_text.py               # every dynamic text moment of beats.T (alpha .mov)
$P gfx/g_montage.py            # the hook-montage text (alpha .mov) for intro.py
```
  Output `gfx/out/<name>.mp4` (full-frame) or `.mov` (alpha). `g_chapter.py` and `g_title.py` are the rejected chapter-card and invented-title graphics: don't use them.

## 5. Picture
1. `$P render.py segs` → `seg/<id>.mp4` (4K, graded, moving; 3 in parallel; `--force` re-renders). A missing graphic renders black and prints `missing gfx` (render the graphic, delete that segment, re-run).
2. `$P normalize.py` → same tags on every segment, then `body.mp4`; prints `body decodes N frames, expected 26764`.

## 6. Subtitles, mix, compose
1. `$P caps.py` → `caps.ass` (**content**: `KEY` yellow words, proper nouns in `clean`).
2. `$P mix.py` → `mix.wav` (24-bit, -16 LUFS), `sfx_events.json`. **Content:** `TR` beds per act with start offsets and levels, the swell windows (`at("...")` phrases).
3. `$P compose.py` → `chunks4k/` (60 s chunks, each `ok frames 1800/1800`, last 1564), `out/<NAME> (4K).mp4` + `(1080p).mp4`; prints `done 26764 frames, expected 26764`. **Content:** `NAME`.

## 7. Hook montage + welcome (V2)
`intro.py` (**content**: `SNIP` the three VO lines and their montage times, `SHOTS` six fresh 4K clips in `intro/clips/m1a..m3b.mp4` with in-clip offsets and moves, `MUSIC` track + offset so its drop lands on the welcome cut at 17.0 s, `MASTER`).
```bash
$P intro.py video audio join     # intro/intro.mp4 + intro/intro.wav (645 frames = 17.0 + 4.5 s) -> out/<NAME> - V2 (4K).mp4
```
Sound: sunset flash (`lumpi-river/mg/tex/sunset.png`) + camera click on each cut, one flare riser peaking on the welcome cut, nothing over the welcome clip; the limiter uses `level=disabled`.

## 8. QA
```bash
$P qa_sync.py "out/WHY YOUR MIND ALWAYS WANTS MORE (4K).mp4"           # body-only master
$P qa_sync.py "out/WHY YOUR MIND ALWAYS WANTS MORE - V2 (4K).mp4" 645   # with the intro
~/.local/bin/ffmpeg -i "out/<NAME> - V2 (4K).mp4" -vf blackdetect=d=0.25:pix_th=0.06 -af ebur128=peak=true -f null - 2>&1 | grep -E "black_start|I:|Peak:"
```
`qa_sync.py` must print `low-match points ...: none` (it uses `-hwaccel videotoolbox`, Mac only; the bundle's ffmpeg shim drops it elsewhere). Look at a contact sheet of shots (`qa/`), every graphic's stills, and the text against the words under it.

## 9. Deliver
`UPLOAD_NOTES.md` (titles, description with chapter times from `timeline.json`, tags, notes for Dan), the 4K file to `out/<date>/pending/BOOK-DOC-EP<N>/` and to Drive `DAN MEJIA/YOUTUBE LONG VIDEOS/<new folder>` (4K only). Append `STATUS.md`.

## Server entry (`run_bundle.sh` in the lean work folder)
The VPS writes `script.md`, `beats.py`, `slots.py`, `gfx/dividers.py`, the graphic modules it needs, `cover.png` (the book cover the book graphics read from the episode folder), `broll4k/manifest_*.json` (clips at `/assets/hub/BOOKDOC/<ep>/` or bundled inputs), `intro/clips/`, and edits the **content** lines; the worker runs:
```bash
set -e
cp @@BUNDLE@@/in/vo_raw.wav vo/vo_raw.wav
ffmpeg -v error -y -i vo/vo_raw.wav -ac 1 -ar 16000 vo/vo16.wav
python3 vo/tx_small.py && python3 vo/edit.py
python3 plan.py && python3 shots.py
for g in $(python3 -c "import beats;print(' '.join(sorted({k for _,kind,k in beats.B if kind=='g'})))"); do python3 gfx/g_$g.py; done
python3 gfx/g_divider.py && python3 gfx/g_text.py && python3 gfx/g_montage.py
python3 render.py segs && python3 normalize.py
python3 caps.py && python3 mix.py && python3 compose.py
python3 intro.py video audio join
NAME="$(grep -m1 '^NAME = ' compose.py | cut -d'"' -f2)"
mkdir -p qa && python3 qa_sync.py "out/$NAME - V2 (4K).mp4" 645 | tee qa/sync.txt
python3 -c "import json;t=open('qa/sync.txt').read().strip().splitlines()[-1];json.dump({'pass':t.endswith('none'),'sync':t},open('qa/sync.json','w'))"
```
Bundle flags: `--final "out/<NAME> - V2 (4K).mp4" --extra-qa qa/sync.json --format 16x9 --qa "--lufs -16 --lufs-tol 1 --tail 14"`. `compose.py` and `intro.py` encode with `-level 5.1` for 4K; that is right for long-form (the 4.2 cap is a Shorts rule).
