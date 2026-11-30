# Worked example: "Come to Awareness" (v3-v5, 2026-11-06 .. 11-07)

Raw: `DAN FREE MIND HUB/CLAUDE EDIT RAW FILES/Come to Awareness Guided Meditation/Come to awareness guided meditation.MOV` (4K HLG iPhone, 974 s). Original folder: `edits/awareness/` (read-only; it also holds the v1/v2 scripts and logs). The later "Monk Life" meditation (V2-V4, `out/2026-11-14..15/pending/`) and the re-order round (`edits/meditation-v2`, `voicematch.py`, `joins.py`) were built in folders that **no longer exist**; their lessons are in `spec.md` and memory `reorder-joins-clean-voice`.

Setup: `mkdir -p edits/<name> && cp -r .claude/skills/dan-guided-meditation/scripts/* edits/<name>/ && cd edits/<name>`; `P=~/.ai-video-editor/venv/bin/python`. Every script runs with the edit folder as the current folder. Lines marked **content** must be rewritten for a new meditation.

## 1. Fonts and folders
```bash
mkdir -p test/fd dyn_montage/fonts mix pieces broll
cp ../../library/fonts/dan-exact/metropolis/*.otf "../../library/fonts/dan-exact/BodoniH Bold Italic.ttf" ../../library/fonts/dan-exact/PublicSans-Italic.otf "../../library/fonts/dan-exact/YU-Helvetica Bold.ttf" test/fd/
cp ../../library/fonts/{YUHelveticaBold.ttf,BodoniHBoldItalic.ttf,Bodoni72BookItalic.ttf} dyn_montage/fonts/
mkdir -p dyn_cta && cp assets/dyn_cta/* dyn_cta/ && cp -r test/fd dyn_cta/fonts
```
(`test/fd` is the libass fonts folder `assemble.py` and `shorts_build.py` use.)

## 2. Proxy and audio
- `proxy_chunks.py`: **content** `R` (raw path), `D` (duration), the crop in `VF` (find Dan's x on a frame first; Awareness: `crop=2560:1440:717:610`). 100 s chunks in parallel → `pchunk/` → `proxy.mp4` (1920x1080, 30 fps, BT.709). Each chunk carries one duplicate last frame; `build_cut.py` accounts for it (source frame f = proxy frame f + f//3000), so use this script, not the single-pass `run_proxy.sh`.
- Audio (no script wrote these; the commands that match what the scripts read):
```bash
~/.local/bin/ffmpeg -y -i "$RAW" -vn -ac 1 -ar 48000 audio48.wav
~/.local/bin/ffmpeg -y -i "$RAW" -vn -ac 1 -ar 16000 audio16k.wav
~/.local/bin/ffmpeg -y -i audio48.wav -af "highpass=f=70,arnndn=m=../../library/models/rnnoise-bd.rnnn:mix=1.0,afftdn=nr=14:nf=-50" -ar 16000 -ac 1 -c:a pcm_s16le voice_src16k.wav
```

## 3. Words
1. `$P tr.py` → `transcript.json` / `.txt` (medium model, a first read; **content** `initial_prompt`).
2. `$P retranscribe.py` → `blocks.json`, `words_v3.json`, `transcript_v3.txt` (energy blocks on `voice_src16k.wav`, each boosted and transcribed alone).
3. `$P words_prepare.py` → `words_final.json`. **Content:** `HALL` (hallucinated phrases to drop) and the sense corrections checked against the first transcript and Dan's notes.

## 4. Cut and voice
1. `$P build_cut.py` → `cut.json` (`spans`, `words` in body time with `src`, `dur`, `cuts`), `cut.fc`, `cut_body.mkv`. Policy in the docstring; **content**: the face-wiping pause rule (`"eyes"` → `"when"`).
2. `$P make_voice.py` → `voice_clean.wav`, `voice.wav` (gated; prints the muted share).

## 5. Captions and cards
`$P captions_build.py` → `words_mask.ass`, `cards.ass`, `key_windows.json`. **Content:** `DAN_SRC` (Dan-on-camera windows in source seconds, with zoom start/end scales) and the card lines (breath cues, blessing) found with `at(...)`/`end_of(...)`.

## 6. B-roll and shots
1. `broll/manifest.json`: one entry per candidate clip (`key`, `path`/`realpath`, `dur`, theme, subject x). Awareness used Storyblocks HD and `DAN FREE MIND HUB/ALL BROLLS/`. `$P clip_qa.py` → `clip_qa.json` (shake / motion per clip; drop jitter > 0.5 and near-still clips).
2. `broll_probe.json` (per-clip usable window and checks; written by hand in Awareness, no script).
3. `$P plan_shots.py` → `shots.json` (Dan windows + B-roll by passage theme, cuts at phrase gaps, 7-26 s, no repeats). **Content:** the theme map.

## 7. Montage, CTA
1. `$P montage_plan.py` → `montage_plan.json`, `montage_units.json`. **Content:** `LINES` (word sequence, set-up text, emphasis text, emphasis offset, family `eh`/`ei`, entrances).
2. `$P montage_text.py` → `dyn_montage/index.html` (CSS from the shipped `assets/dyn_montage/index.html`; the old `../great-wall/make_dyn.py` source is gone).
3. `(cd dyn_montage && npx hyperframes render --format mov -o ../montage_text.mov --quiet)` (one HyperFrames render at a time: `run_v3.sh` uses a `/tmp/hf_render.lock` folder lock).
4. CTA: edit `dyn_cta/index.html` timings to the spoken "comments" / "subscribe" line, `(cd dyn_cta && npx hyperframes render --format mov -o ../cta_comment.mov --quiet)`; `assemble.py` overlays it at the body time set in its `-itsoffset` (**content**, Awareness 859.77 s). `icon_comment.py` is the older single-icon version Dan called weak; don't use it alone.

## 8. Picture and assembly
1. `rm -rf pieces && mkdir pieces && $P render_body.py` → `pieces/*.mp4`, `body_plain.mp4` (1920x1080 30 fps, frame-exact).
2. `$P assemble.py <out.mp4> --stage montage`, then `--stage body` (negative captions + cards + CTA over `body_plain.mp4`), then `--stage final` (montage + welcome + body + end, music chain). **Content:** montage B-roll `srcs`, the music track (`Organlight Silence.mp3`, loop window `SEG0, SEG1 = 10.0, 250.0`), the CTA offset.
`run_v3.sh` is the exact chain Awareness v3 ran (make_voice → captions_build → plan_shots → montage_text → render → render_body → assemble ×3); change its `cd` and output name.

## 9. QA (then deliver to `out/<date>/pending/<NAME>/`)
- Frame diff of the captioned body vs `body_plain.mp4` (160x90 mean abs diff > 25 flags a negation glitch).
- Black/freeze scan, per-second RMS (no music dip), loudness -18 to -19 LUFS, true peak ≤ -1.
- Re-transcribe the final voice; every spoken word captioned; spellings.
- Contact sheet of every shot; negative captions readable (grey shots → blue remap).

## 10. Review round pattern (v4)
`trim_v4.py` + `trim_video.py`: remove named bits (a mispronounced "So today,", a stray "of", a filler "like") from the finished body without re-running the chain: frames from `body_plain.mp4` (decode → pipe → drop indices → encode), samples from `voice.wav`, events from both `.ass` files; originals kept as `*_v3.*`. Then `assemble.py --stage body` and `final`.

## 11. Shorts
- `words_v5.json` = the words in the FINAL body time (after the v4/v5 trims; written by hand). `shorts_build.py`: **content** `RAW`, `CUTS` (long-form trims, old body time), `FACE`, `SX`, `SPEC` (per Short: name, body window `a`/`b`, gap max `gm`, kept pause `keep`, music and start, `cta`, `over` B-roll overrides).
- `$P shorts_build.py s1 s2 ...` → `shorts/<key>_final.mp4`. Then re-encode each at level 4.2 / 14M (`spec.md` last line).
- Re-burn captions on finished Shorts only: `$P shorts_recap.py s1 ...` (one size, pairs side by side, `BLUE` windows for grey shots).

## Server entry (`run_bundle.sh` in the lean work folder)
```bash
set -e
RAW=@@BUNDLE@@/in/original.mov
ffmpeg -v error -y -i "$RAW" -vn -ac 1 -ar 48000 audio48.wav
ffmpeg -v error -y -i audio48.wav -af "highpass=f=70,arnndn=m=/assets/models/rnnoise-bd.rnnn:mix=1.0,afftdn=nr=14:nf=-50" -ar 16000 -ac 1 -c:a pcm_s16le voice_src16k.wav
python3 proxy_chunks.py
python3 retranscribe.py && python3 words_prepare.py
python3 build_cut.py && python3 make_voice.py && python3 captions_build.py && python3 plan_shots.py
python3 montage_plan.py && python3 montage_text.py
(cd dyn_montage && hyperframes render --format mov -o ../montage_text.mov --quiet)
(cd dyn_cta && hyperframes render --format mov -o ../cta_comment.mov --quiet)
rm -rf pieces && mkdir pieces && python3 render_body.py
for s in montage body final; do python3 assemble.py final.mp4 --stage $s; done
```
`proxy_chunks.py` sets `R = "@@BUNDLE@@/in/original.mov"` and `D` from the source's `duration_s`. B-roll paths in `broll/manifest.json` point at `/assets/hub/...` (relocate does this for HUB paths).
