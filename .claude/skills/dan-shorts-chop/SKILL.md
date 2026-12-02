---
name: dan-shorts-chop
description: Chops 9:16 vertical Shorts (20-30 per source) out of any long Dan Mejia video in his approved Shorts style - 60-90 s each including the Shorts outro, one complete thought with a hook and a natural ending, cuts only on real repeats and awkward silences, measured dynamic captions (YU-Helvetica white + Bodoni-H yellow) for civilian footage or Public Sans Italic subtitles for monk-robe footage, giant Archivo word behind cut-out Dan, black/yellow explainer graphics in the top band, one music track through the outro, 8-10 well-timed intentional SFX, level 4.2 / 10M encode, full QA. Built and approved on the Shanghai Shorts S1-S6 (worked example), the Great Wall travel Shorts, the night monk interview Shorts and the Luang Pi River Shorts. Use it whenever the user says "chop this", "make Shorts / Reels / TikToks from this video", "cut this into verticals", "20-30 pieces from this long-form", "Shorts like Shanghai", "redo S3", "the caption is wrong at 0:29", or when the Dan Autopilot server plans pieces from a Drive source, even if they don't name the skill. Guided-meditation Shorts use dan-guided-meditation; long-form edits use dan-masterpiece-edit or dan-cinematic-edit.
---

# Dan Shorts chop: long video to 20-30 vertical Shorts

**House style:** every look and sound number (captions, text animation, giant word, graphics kit, cards, textures, B-roll, framing, music/SFX levels, encode, QA, banned list) lives in the `dan-house-style` skill (`.claude/skills/dan-house-style/`). Read its SKILL.md before designing anything, and the matching `references/` file before building it. Where this skill and it disagree, the newer dated rule wins.

Every rule here is something Dan noticed on screen and corrected. Treat each one as a QA gate. Long specs and the reasons live in `references/`; this page is the order of work.

| File | Read it when |
|---|---|
| `references/routes.md` | **First.** Which builder fits the source (360 vlog project, locked-camera interview, single-camera monk talk, flat civilian clip) and its commands. |
| `references/spec.md` | Before planning captions, framing, graphics or sound. Every measured number (sizes, tracking, positions, levels). |
| `references/qa.md` | Before delivering. The QA gate, the join audit, which script checks what. |
| `references/shanghai-s1.md` | To rebuild Shanghai S1 step by step, or to start Shorts from any masterpiece project. |
| `references/server-mode.md` | When running on the Dan Autopilot server: `pieces` rows and render bundles. |
| `scripts/README.md` | When running anything in `scripts/`. |

## 1. Route the source

| Source | Builder |
|---|---|
| A finished `dan-masterpiece-edit` project (360 vlog, approved long-form EDL in `work/full/edl.json`) | `scripts/shanghai/sb.py` (copy into `edits/<name>/work/shorts/`) |
| A locked two-camera interview / monk conversation edited with `dan-cinematic-edit` | `tools/cinematic/shorts_slate.py` → `shorts_analyse.py` → `shorts_plan.py` → `shorts_render.py` (Luang Pi River) |
| A two-person 360 conversation long-form (Dan + guest walking, e.g. Temple of Truth) | `edits/temple-of-truth/work/shorts/tb.py` + slate `tdefs.py` (pair framing, LF-lock fallback, `yawfix` / `follow` overrides, card-lead skip; memory `vertical-360-pair-shorts`) |
| A guided meditation | **`dan-guided-meditation`** skill (its `shorts_build.py`) |
| A single-camera monk talk (robe), raw file | `tools/recut_short.sh` + `tools/finish_short.sh` (vendor ai-editor cut + `library/dan-text` monk mode) |
| A flat civilian raw clip with no long-form project | `references/routes.md` §4 (the Great Wall folder is gone; reuse `sb.py` stages with a flat crop) |

Classify the outfit before choosing captions: saffron share ≥ 0.08 in sampled frames = monk, < 0.03 = civilian (`library/dan-text/outfit.py`).

## 2. Plan the slate (decide it yourself, show the plan, don't ask about counts)

1. Read the whole word-timed transcript. Mark every **complete thought** of 70-100 s of source (it lands at 56-86 s after the cut, plus the 4.0 s Shorts outro `v_outro_a` = 60-90 s total).
2. For each piece write: title, the hook line (the strongest relatable line; it may be pulled to the front), the pieces of source in play order, the closing line, B-roll cutaways, graphic beats, the giant word, emphasis phrases, music track.
   - In `sb.py` this is one entry of `shorts/sdefs.py` (`pieces`, `cuts`, `beats`, `giant`, `emph`, `music`). Its docstring explains every field.
3. Every piece must: make sense alone; open on a hook; end naturally on a takeaway or his sign-off ("So yeah, thank you guys"), never mid-story; leave curiosity for @danfreemind. Re-order passages so the last line is the closing thought.
4. Never include anything about MIT / AIT (Meditation Instructor Training). Spell **iMonastery**, **Luang Pi River**; cut every **Luang Pi Duke** line.
5. Target 20-30 pieces per long source when the material holds; fewer good ones beat filler.
6. Write the slate to the project's `PLAN.md` and show it before rendering (Dan always wants the plan first).

## 3. Build (Shanghai `sb.py`, the approved route)

Inside `edits/<name>/work/` (a masterpiece work folder), with `P=~/.ai-video-editor/venv/bin/python`:

```bash
$P shorts/sb.py 1 edl,voice          # EDL from the approved long-form segments + voice chain; read the printed text of every segment
$P shorts/sb.py 1 gfx                # long-form graphic beats re-timed into this Short (needs the edl)
$P shorts/sb.py 1 shots,render,faces # vertical virtual camera, base.mp4, face boxes
$P shorts/sb.py 1 caps,giant,brands,mix,asm # captions, giant word, brand logo chips, mix, assemble -> shorts/S1 - <title>.mp4
zsh shorts/qa.sh 1 && $P shorts/qa2.py 1
```

`shorts/run_s.sh N stages` runs one Short with a log; `shorts/chain.sh <log> 1:all 2:all` runs several one after another. Run long chains in the background (`nohup caffeinate -i ... & disown`) with one waiter on the `CHAIN-DONE` line; never poll.

Run `gfx` before `shots` on a first build: `shots` reads `mg/manifest.json` to keep Dan whole-body and small under every graphic. After any EDL change re-run every later stage.

## 4. The look (numbers in `references/spec.md`)

- **Civilian captions:** whole phrases of 3-4 words on their spoken time, one fixed position for the whole Short, 760 px column centred on x 540 with 192 px side margins (2026-11-22; x 476 is retired), never in the right-hand button column. YU-Helvetica 88 px (ScaleX 94, spacing -5, never synthetic bold) white line; Bodoni-H 138 px (ScaleY 112) yellow key phrase; Bodoni 72 Book Italic 110 px as the alternate second line. Fixed sizes always; long lines split, never shrink. **v5 (Dan 2026-11-28, all videos):** no outline and no hard shadow, only a soft blurred drop shadow; phrases planned by MEANING (`phrases.json`, checked by `phcheck.py`); every word fades in with a soft blur on its own spoken onset (onsets snapped to the voice), never before it is said; the line breathes (2 % slow scale), key phrases settle from 112 %, the phrase blurs out. **No glitch, scan boxes, corner ticks or marker sweeps** ("cartoony"). Reference build: `edits/temple-of-truth/work/shorts/tb.py` caps stage.
- **Monk captions:** Public Sans Italic 400, size 64, pure white #FFFFFF with yellow #FFE300 occasionally on important words, soft black outline / very soft shadow (Dan 2026-12-02), centred, bottom line at y 1585-1640, phrase chunks of up to ~40 characters. On top only: one opening hook question and 1-2 big caps words.
- **Giant word:** Archivo Expanded Black (wdth 125, wght 900), yellow #FFE300, ink texture, glow, white-to-yellow wipe, behind cut-out Dan, ~800 px wide with a clear margin; two-word phrases over 9 characters stack. Held until the sentence ends.
- **Framing:** Dan centred (45-55 % across), whole body 70-80 % of his time in vlogs; one fixed scale per camera and 3-6 s holds in interviews; same-scale jump cuts, no zoom ladders.
- **Safe box (2026-11-20):** nothing in the top 288 px or right of x 888 (TikTok / Reels / Shorts UI); text and graphics centre on x 540 with 192 px margins (2026-11-22). Skill `dan-brand-callouts`.
- **Brands:** when Dan names an app or company, a small real-logo chip lands on the word (`brands` stage, skill `dan-brand-callouts`), max 4 per Short, never over a graphic, the giant word or a B-roll card.
- **Graphics:** black/yellow explainers inside the safe box (x 64-888, y 288 down to 30 px above his face, max y 1248), Dan small and whole beneath, never over his face. At most 2 top key-sentence lines per Short. No sticker chips, nothing skewed. A plain shot beats a filler graphic.
- **B-roll:** chosen by the whole passage's meaning, literal positive images, subject centred; rounded black card 1037 px wide, radius 48, or full-screen 9:16 when the subject fits. First B-roll 5-6 s. **Every Short gets 1-2 cinematic Storyblocks clips** (vertical 4K, 3.5-5 s, slow push-in, soft 0.2 s fades) on the words they illustrate, and B-roll hides rough jump-cut runs or a 360 frame that lost someone (`cover=` in the slate; memory `shorts-broll-covers`).
- **Sound:** cleaned voice, one DAN SOUNDTRAX track from frame 0 through the outro (~7.5 dB under the voice, easing out over the outro), 8-10 varied, soft, tamed SFX, each well-timed on a deliberate moment (Dan 2026-12-02), never the same twice in a row, no per-caption pops. Final -15 LUFS, TP -1.5.
- **Encode:** `-crf 18 -profile:v high -level:v 4.2 -maxrate 10M -bufsize 6M -g 60` (current V3 builds, `edits/expand-mind/build.py`; 14M/28M is retired; higher levels stall laptop players).

**Shorts outro (hard rule, Dan 2026-12-02):** every Short ends on `edits/book-doc/gfx/out/v_outro_a.mp4` (4.0 s, 120 frames, silent) with its three soft hits mixed in (whoosh 4 Low at +0.05 s, HUD Screen - 01 at +1.75 s, Flare two at +2.55 s; `v_outro.py` OUTRO_SFX["a"]). Never `DAN ESSENTIALS/SHORTS OUTRO FOOTAGE.mov` (retired). The builders `sb.py`, `tools/cinematic/shorts_render.py` + `shorts_sound.py`, `tb.py`, `expand-mind/build.py` and the meditation `shorts_build.py` all use it; QA: the last 120 frames of every final must match `v_outro_a`.

## 5. QA gate (all of `references/qa.md`, before anything is delivered)

- Length 60-90 s including the outro; frames = plan; shot files 30 fps with exactly their planned frames; no shot under 12 frames.
- Join audit on **every** join: energy dip at both edges, splice test, transcript of the cut voice diffed against the source words. Only real repeats and long silences may be missing.
- No black, freeze, single flash frame or face jerk; Dan's face never covered by text; captions readable (backing glow where the picture is bright); no doubled caption words; low-probability Whisper words checked by ear-proxy (re-transcribe).
- Loudness -15 ±1, true peak ≤ -1 dBTP, no clipped samples, H.264 level ≤ 4.2, 1-s bitrate peak ≤ 15 Mb/s.
- Contact sheet of every shot (`stills.py`), looked at.

## 6. Rules and why

- **Q&A / interview Shorts (Dan 2026-11-23, monk Q&A N1-N7, `edits/monk-qa/`):**
  - Open with the night-Shorts question scene (`qscene.py`): wide shot of him listening, a dark world, a lowercase BodoniH kicker, a yellow rule and a giant Archivo question behind his crown. A warm light-leak then leads into his answer.
  - Start the answer on the strong line, with no "So as we" or "I mean ehh".
  - Hold the exact-words opener at least 2 s before the next shot.
  - Explainers are animated story scenes, not text rows (`gfx/scenes.py`, alpha over a blurred live shot):
    - icons that draw
    - diagrams, counters, arrows and bubbles
    - live kinetic words over him (`plain=True`)
  - No dark glow behind the captions.
  - Remove every uh/um, stutter and false start:
    - Find them with a verbatim-prompt pass on each flagged spot.
    - Cut with `work/autocut.py` (frame-edge dips; each splice re-transcribed until it reads clean).
    - Transcribe each final with `work/final_tx.py` before delivering.
  - In `work/cut.py`, a cut that overlaps a pause trim must still extend the removal (fixed 2026-11-23).

- **Cut only two things:** a real repeat (keep the more natural copy) and a long awkward silence (shorten, never to zero). Dan, angry, 2026-11-18: "don't cut out any word that is important." Rhetorical repeats he meant stay.
- **Cuts sit in silence on the waveform,** not on Whisper times (off by 0.1-0.5 s). Joins inside speech read as a "network glitch". Every span is snapped to whole frames.
- **Word times for captions come from this Short's own cut voice** (large-v3), never the long-form's.
- **A full-screen card starts on the word it illustrates,** never on the lead-in; a black card with a small kicker is dead air.
- **Digits use a clear sans** (Metropolis ExtraBold); condensed Bodoni digits are unreadable.
- **Nothing is posted.** Finals go to `out/<date>/pending/<PROJECT>-SHORTS/`; the server path goes to the swipe feed.
- Dan's new corrections go into memory and this skill the same day.

## 7. Server mode (Dan Autopilot)

Given `sources/<id>/original.<ext>` and its word-timed `transcript.json`, plan the slate exactly as §2 and for **each piece**:
1. Write one `pieces` row (through the `dan-autopilot` helper `autopilot.py slate`): `format '9x16'`, `recipe 'dan-shorts-chop'`, `title`, `hook`, `caption`, `hashtags`, `duration_s` (planned), `status 'planned'`, `platforms '{youtube,instagram,tiktok}'`.
2. Prepare the piece's lean work folder (only the scripts, plans, `.ass`, voice and intermediate files the render needs), then write its bundle with `scripts/bundle/make_bundle.py` (job.json + render.sh; every encode goes through `$DAN_VENC`; assets under `/assets/...`; outputs `out/video.mp4`, `out/thumb.jpg` 1080x1920, `out/qa.json`).
3. Hand it over: `autopilot.py submit-bundle --piece <piece_id> --dir <bundle dir>` (the `dan-autopilot` skill uploads `bundles/<job_id>.tar.gz` and queues the render).

Exact SQL, bundle layout, the asset map and what the worker image must hold: `references/server-mode.md`. Read the `feedback` table (reject reasons, fix notes) before planning a new batch.
