# Worked example: rebuild Shanghai S1 "Everything Has a Checkout Date"

The last approved build (2026-11-19, delivered to `out/2026-11-19/pending/SHANGHAI-SHORTS/`). Numbers below are from `edits/shanghai-wisdom/work/shorts/s1/build_all.log` so a rebuild can be checked against them. The same steps start Shorts for any new masterpiece project; only `sdefs.py` and the Shanghai-only blocks change (`routes.md` §1).

## 0. Prerequisites
- The approved long-form project `edits/shanghai-wisdom/work/` (made by `dan-masterpiece-edit`): `full/edl.json`, `full/words_body.json`, `tx2/05.json`, `clean2/05.wav`, `track_all.json`, `export_offsets.json`, the FlowState export, `../broll/manifest.json`, `mg2_build.py` (beats `days`, `checkout`), `full_assemble.py` (`GRADE`, `FILM`).
- Assets: `library/fonts/` (YUHelveticaBold, BodoniHBoldItalic, Bodoni72BookItalic, Archivo), `DAN FREE MIND HUB/DAN SOUNDTRAX/CHERUBIM.mp3`, `edits/book-doc/gfx/out/v_outro_a.mp4` (the Shorts outro; the old SHORTS OUTRO FOOTAGE.mov is retired), `tools/cinematic/sfx_paths.json` + `sfx_tame.py` + `matte_tools.py`, `edits/lumpi-river/mg/tex/ink.png`, the BiRefNet model under `edits/lumpi-river/models/`.
- The builder in `work/shorts/` (`sb.py`, `sdefs.py`, `run_s.sh`, `chain.sh`, `qa.sh`, `qa2.py`, `txcheck.py`, `stills.py`). For a new project copy them from `.claude/skills/dan-shorts-chop/scripts/shanghai/`.
- `P=~/.ai-video-editor/venv/bin/python`, `cd edits/shanghai-wisdom/work`.

## 1. The slate entry (`shorts/sdefs.py`, key "1")
- `pieces`: five approved long-form segments of clip 05 with exact raw times (`a`/`b`), e.g. `("lf", "05", 16.80, {"a": 20.40, "b": 28.29})`. Only repeats and long silences are cut.
- `cuts`: two cutaways: `day_to_night_timelapse` (3.0 s from 3.0 s) on "this is going to change", `walking_free` (3.2 s, subject x 0.86) on "just live in the present moment". Dan stays on camera on "time is going so fast" (his note: "I'm not in frame" there before).
- `beats`: `days`, `checkout` (long-form graphics re-timed). `giant`: `("CHECKOUT DATE", "05", "check how date", 21)`: the phrase is Whisper's spelling of "checkout date"; the hint is the raw second to search from.
- `emph`: the yellow key phrases ("checkout date", "limited time", "30 days", "present moment", ...). `music`: `CHERUBIM.mp3` from 4.0 s.

## 2. EDL and voice
```bash
$P shorts/sb.py 1 edl,voice
```
Expect `edl 7 segments 76.7 s + outro 4.0 = 80.7` (the 0.85 s squeeze splits pieces at long silences) and `voice 76.7 s`. Read every printed segment's text against the long-form: the story runs "I know I have 30 days" → "same approach as when I'm traveling into life" → "same with the relationship, the relationship you have right now" (a rhetorical repeat he meant: keep) → "everything has a checkout date" → "just live in the present moment".
Then run the join audit (`qa.md` §2) on all 6 joins before going on.

## 3. Graphics
```bash
$P shorts/sb.py 1 gfx
```
Expect `beat days t0 14.06 dur 4.96` and `beat checkout t0 20.57 dur 6.71`, each with a crop box. These windows make the `shots` stage keep Dan whole and small under them.

## 4. Picture
```bash
$P shorts/sb.py 1 shots,render,faces
```
Expect `shots 12 {'FULLG': 28.6, 'FULL2': 13.5, 'WAIST': 10.5, 'FULL': 17.8, 'broll': 6.2}`, full-body share 85 %, `base frames 2301 / 2301`, `faces 446 of 461`. Shots are content-hashed into `shorts/shots/`; unchanged shots are reused.

## 5. Captions, giant word, mix, assemble
```bash
$P shorts/sb.py 1 caps,giant,brands,mix,asm
```
Expect `caption words 235 matched to the voice 228`, `caption units 69 emphasis 23`, `giant CHECKOUT DATE frames 100 182 matte True base_y 850`, `mix 80.43 s; 12 SFX` (Flare two at 0.0, Riser Dark 2.6, Sub Drop 3.6, ..., HUD Screen 01/02 on the two graphics), graphics `box y 90 722 face top 752`, and `short shorts/S1 - Everything Has a Checkout Date.mp4 frames 2413 / 2413 dur 80.43`.
The whole build in one line: `zsh shorts/run_s.sh 1 all` (every stage in file order: edl, voice, shots, render, faces, gfx, caps, giant, brands, mix, asm). Its default stage list without an argument is `shots,render,caps,giant,mix,asm`. On a first build `gfx` must run before `shots`, so use the split commands above.

## 6. QA
```bash
zsh shorts/qa.sh 1; $P shorts/qa2.py 1; $P shorts/stills.py 1
```
The approved build's `qa2.json`: 2413 frames, no black / flash frames / held runs, LUFS -15.2, true peak -1.5, 0 clipped samples, no voice gaps over 1.1 s, and two `captions_weak` units over bright sky at 71-72 s ("in the present moment,", "just be here"): the caps stage already puts the soft glow behind those. Look at `shorts/s1/sheet.jpg` and `stills.jpg`.

## 6b. Since this build (2026-11-20)
The skill copy of `sb.py` now applies the social safe box (graphics from y 288 inside x 64-888, captions and the giant word centred on x 476, Dan framed a little lower under graphics) and adds the `brands` stage. A rebuild of S1 with it will NOT match the numbers above for graphic boxes, caption x and FULLG framing; everything else (EDL, voice, shots count, captions text, mix) is unchanged. S1 mentions no brand, so it gets no chip.

## 7. Deliver
Copy `shorts/S1 - Everything Has a Checkout Date.mp4` to `out/<date>/pending/SHANGHAI-SHORTS/`. Nothing is posted. Append the round to `STATUS.md`.

## Review rounds that shaped S1 (why the code looks the way it does)
- Captions went through four looks in one night: the approved one is the first sample with Dan's notes (lighter, tighter, fixed sizes, phrases not single words, one position), glitch effects removed.
- "Overlap of sounds" at 0:29: a join inherited from the long-form landed mid-word; the three-check join audit came from it.
- "Time is going so fast, I'm not in frame": the skyline cutaway there was removed.
