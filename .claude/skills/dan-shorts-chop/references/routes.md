# Routes: which builder fits the source

Python is `P=~/.ai-video-editor/venv/bin/python`; ffmpeg/ffprobe are in `~/.local/bin`. Every builder below has been approved by Dan on real deliveries; none is posted automatically.

## 1. A finished masterpiece project (360 vlog) → `scripts/shanghai/sb.py`

Worked example: Shanghai S1-S6 (`edits/shanghai-wisdom/work/shorts/`, delivered to `out/2026-11-19/pending/SHANGHAI-SHORTS/`). Full walk-through: `shanghai-s1.md`.

- Needs a work folder made by `dan-masterpiece-edit` (`new_project.sh`) that has reached at least: `tx2/`, `clean/` + `clean2/`, `track_all.json`, `export_offsets.json`, `full/edl.json`, `full/words_body.json`, and the project's `../broll/manifest.json`. `sb.py` imports `vad`, `edges`, `reframe`, `full_plan`, `mg2_build` and reads `GRADE` / `FILM` from `full_assemble.py` in that folder.
- Setup: `mkdir -p edits/<name>/work/shorts && cp .claude/skills/dan-shorts-chop/scripts/shanghai/* edits/<name>/work/shorts/`. The scripts find the work folder from their own location (or `DAN_WORK`).
- Replace `shorts/sdefs.py` with the new slate (keep its docstring). Pieces reuse the approved long-form segments (`("lf", clip, long-form seg start a, {a, b, a_word, b_word})`), so every cut already passed the long-form review.
- Stage order on a first build: `edl,voice` → `gfx` → `shots,render,faces` → `caps,giant,brands,mix,asm` → `qa.sh N`, `qa2.py N`, `stills.py N`.
- Shanghai-only content inside `sb.py` (change it for a new trip): `FIX` (caption mishearings) and `INLK` / `INL` (place names that stay inline yellow) in the caps stage, the tunnel plan (`cuts == "tunnel"`, clip 12), the `clip == "12"` lifts, `_TY` (`full/qa/clip12_tunnel_yaw.json`, Shanghai's tunnel yaw; the skill copy falls back to a flat yaw when the file is missing).

## 2. Locked-camera interview or monk conversation → `tools/cinematic/shorts_*.py`

Worked example: six Luang Pi River Shorts (`edits/lumpi-river/shorts/`, delivered `out/2026-11-09/pending/LUANG-PI-RIVER-SHORTS/`). Run inside the interview's edit folder (a `dan-cinematic-edit` project with `cut2.json`, `voice2_cut.wav`, `proxy2.mp4`).

1. `shorts_slate.py`: the `SLATE` dict (name + body-time windows; append the CTA window). `shorts/phrases.json` holds the long-form caption phrases (dump them once from `captions2.py`'s phrase list; no script writes it). `$P shorts_slate.py` prints each Short's length with the outro.
2. `$P shorts_analyse.py s1` → `shorts/s1_analysis.json` (both heads, mouth motion = who speaks).
3. `shorts_plan.py`: per-Short `TURNS` (who is full-screen when), `HOOK` question, `WORDS` (big print words), `EXTRA_CARDS` / `EXTRA_REACT` / `EXTRA_BROLL`. `$P shorts_plan.py s1` → `shorts/s1_shots.json`.
4. `shorts_render.py`: `RAW`, `OUT_DIR`, `HOOK_PARTS`, `MUSIC` per Short. `zsh tools/cinematic/chain_shorts.sh s1 s2 ...` runs `mg base`, `words`, `final` for each (edit its `cd` line to the project).
- Rules that came from this set: whoever talks fills the vertical frame and only they are shown while they talk (2026-12-01: no cuts to the silent listener; reactions only inside the rounded square two-shot card); the opening question stays 6-7 s in print style; big print word width 780 (95-130 px margin each side) and ~2.6 s on screen; subtitles 56 px; subscribe card on his chest when he says YouTube.
- Night monk interview framing (measured on 17 of Dan's Shorts, `spec.md` §3) overrides any "punch on every splice" habit. The night-shorts edit folder (`beats.py`, `vmg.py`, `repeat_check.py`) no longer exists; its rules live in `spec.md`.

## 3. Single-camera monk talk (robe), straight from a raw file → `tools/recut_short.sh` + `tools/finish_short.sh`

The original slate route (IMG_5277): vendor ai-editor cut, then `library/dan-text` overlay in monk mode.
1. Slate: `clips/<src>/slate.json` + `tools/build_slate.py` makes one `edits/<piece>/` per piece (`source.mp4` = the sentence ranges joined, 4K kept for the 9:16 crop, `words.raw.json`).
2. Write `spans.json` (what stays), then `bash tools/recut_short.sh edits/<piece> 0.4` (reframe 9:16 → build → render → verify → captions → style → plan → face).
3. `bash tools/finish_short.sh edits/<piece> "<hook phrase>" WORD1,WORD2` (dan-text tier plan, hook and 1-2 big caps words behind the head, overlay, -14 LUFS).
- Then apply this skill's rules on top: 60-90 s with the Shorts outro appended, one music track through the outro, SFX planner, level 4.2 / 10M final encode. `tools/assemble_short.py` is marked OUTDATED (it adds a montage and welcome clip, which Shorts never get): don't use it.

## 4. Flat civilian raw clip with no long-form project (Great Wall type)

The approved Great Wall v6-v8 folder (`edits/great-wall`, `build_cut.py`, `reframe.py` with `WIN`, `make_dyn.py`, `assemble_final.py`) **no longer exists**. What survives:
- The checks, which read its file layout (`cut.json` spans with `t0`/`a`/`b`/`words`, `voice.wav`, `base_b.mp4`, `cut_wide.mkv`, `reframe.py` `WIN`): `tools/quiet_snap.py` (`refine(spans, wav)` moves every join to the quietest frame), `tools/cut_energy_check.py`, `tools/clean_cuts_check.py`, `tools/jerk_scan.py`, `tools/glitch_scan.py`, `tools/remap_cut.py`, `tools/sfx_plan.py` + `tools/patch_assemble.py` (SFX planner, seeds 0-4 per Short).
- The look: `sb.py`'s `caps`, `giant`, `mix` and `asm` stages are the current approved version of all of it.
So for a flat clip: build `edl.json` segments in the `sb.py` format (`{kind:"say", clip, a, b, n, t0, text, gaps}`, whole frames, joins in silence via `quiet_snap.refine`), a `voice.wav` with the same chain, a `base.mp4` (9:16 crop with Dan's face centred per shot, face found by YuNet `~/.ai-video-editor/models/yunet.onnx`, read frames sequentially, never seek), then run `sb.py` from `caps` on. B-roll window edges must be frame-exact on source scene cuts or he flashes inside the card. This adapter is not written yet; say so in the plan.

## 5. Guided meditation

Use the `dan-guided-meditation` skill (`shorts_build.py`, one-word negative Metropolis captions at one size, B-roll heavy, under 90 s with the outro).
