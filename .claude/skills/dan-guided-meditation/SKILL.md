---
name: dan-guided-meditation
description: Dan Mejia's guided-meditation format (the Phangan "LATEST VERSION" look, built and approved on "Come to Awareness" and the Monk Life meditation) - a 16:9 long-form of about 15-20 min with an 8-12 s hook montage, the muted MEDITATION TABLE welcome clip, a B-roll-heavy body where every pause is kept, huge one-word lowercase Metropolis "negative" captions on every spoken word, yellow Bodoni-H cards only for breath cues and sacred lines, one calm music bed looped with no ducking, a HyperFrames comment/subscribe CTA, goodbye and THANKS FOR WATCHING 2 - plus up to five 9:16 Shorts cut from it in the same look. Use it whenever the user drops or names a guided meditation, a breathing or loving-kindness session, "make this meditation like Phangan", "same format as Come to Awareness", "Monk Life meditation", asks for meditation Shorts, says a negative caption is unreadable, or when the Dan Autopilot server gets a source of kind meditation, even if they don't name the skill. Interviews go to dan-cinematic-edit, travel vlogs to dan-masterpiece-edit, Shorts from other talks to dan-shorts-chop.
---

# Dan guided meditation

**House style:** every look and sound number (captions, text animation, giant word, graphics kit, cards, textures, B-roll, framing, music/SFX levels, encode, QA, banned list) lives in the `dan-house-style` skill (`.claude/skills/dan-house-style/`). Read its SKILL.md before designing anything, and the matching `references/` file before building it. Where this skill and it disagree, the newer dated rule wins.

Dan on this format (2026-11-06): "follow the same exact format", huge negative one-word text, Metropolis, "so many calm B-rolls". **Pauses are the product.** Every rule below came from a review round; treat each as a QA gate.

| File | Read it when |
|---|---|
| `references/spec.md` | Before planning: structure, caption, card, B-roll, sound numbers, and each lesson's reason. |
| `references/awareness-walkthrough.md` | To build one: every step of "Come to Awareness" with its script, inputs and outputs, then the Shorts. |
| `library/GUIDED_MEDITATION_SPEC.md` | To check a measurement against Dan's four reference cuts (MONK, SUB, ROOT, PHAN). |
| `scripts/README.md` | When running anything in `scripts/`. |
| `.claude/skills/dan-shorts-chop/references/server-mode.md` | On the Dan Autopilot server. |

## 1. Structure (copy PHAN, the newest reference)

Hook montage 8-12 s (2-3 voice lines pulled from later, Dan + calm B-roll, slow 5 % push-ins, white flashes between, own track) → welcome clip `DAN FREE MIND INTRO MEDITATION TABLE.mp4` **muted**, music only → body (greeting on camera, then ~70 % B-roll) → goodbye on camera → `THANKS FOR WATCHING 2.mp4` with a 0.3 s white flash in, music fading over its last ~3 s.

## 2. Order of work (scripts in `scripts/`, run inside `edits/<name>/`)

1. **Proxy** from the 4K HLG iPhone raw, tone-mapped to BT.709 and matched to QuickLook (`proxy_chunks.py`: crop, 100 s chunks, 30 fps). Never pass HLG through untagged.
2. **Words:** `tr.py` (first read) → cleaned 16 kHz voice → `retranscribe.py` (block-wise large-v3, accurate after long silences) → `words_prepare.py` (drop prompt-echo hallucinations, Dan's corrections) → `words_final.json`.
3. **Cut** (`build_cut.py`): keep every pause; remove only the dead lead-in, the tail after the goodbye, the middle of fully silent stretches over 12 s (kept at 12 s + a quarter of the excess), unintended restarts/fillers, and the face-wiping pause before the outro. Frame-exact → `cut.json`, `cut_body.mkv`.
4. **Voice** (`make_voice.py`): RNNoise mix 1.0 + FFT denoise + word gate, so pauses carry only music; pulled back 35 ms for the chain delay.
5. **Captions** (`captions_build.py`): `words_mask.ass` (one word or a two-word line at a time), `cards.ass` (breath cues, blessing), `key_windows.json`.
6. **Show the plan** (hook lines, B-roll per passage, cards, music, CTA) before rendering.
7. **B-roll** (`broll/manifest.json`, `clip_qa.py` for shake and motion) → **shots** (`plan_shots.py`: Dan in his windows, calm B-roll elsewhere, cuts only at phrase gaps, 7-26 s holds, no repeats).
8. **Montage** (`montage_plan.py` → `montage_text.py` → HyperFrames render → `montage_text.mov`) and **CTA** (`assets/dyn_cta/` HyperFrames page → `cta_comment.mov`).
9. **Body picture** (`render_body.py` → `body_plain.mp4`), then **assemble** (`assemble.py <out> --stage montage`, `body`, `final`).
10. **QA** (§4), deliver to `out/<date>/pending/<NAME>/`, append `STATUS.md`. Then the **Shorts** (`shorts_build.py s1 ...`).

## 3. The look (numbers in `references/spec.md`)

- **Body captions:** every spoken word, lowercase, Metropolis Extra Bold ~150 px at 1080p, tracking -7, one size for every word, difference-blend "negative" (libass white-on-black mask → ffmpeg negate + alphamerge), 3-frame blur-in, ~54 % of the height, lower third (~59 %) over Dan so his face is clear. Fast words become a two-word line side by side; never two units overlapping. No captions in silence.
- **Cards:** yellow Bodoni-H bold italic #FCFC00 with a solid dark extruded shadow, ~150 px, ONLY for counted breath cues (Breathe in / Hold / Breathe out) and sacred or mantra lines (two-line style). They replace the word captions while shown. Longer lines: YU-Helvetica lead-in + one short Bodoni line.
- **Montage text:** the approved non-monk Shorts style (YU-Helvetica white + Bodoni-H / Bodoni 72 yellow italic, tight tracking, soft shadow, no glitch entrances).
- **B-roll:** ~70 % of the body, mean ~14 s, hard cuts at phrase gaps, no zooms; calm nature, ocean, forest, people meditating, breathing close-ups; smile passages get smiling people. Dan on camera for the greeting, demonstrations, teaching lines, the blessing and goodbye. 3-5 slow 10-15 % zooms on Dan per video.
- **Sound:** one calm ambient track for the whole meditation (never change tracks), looped on its steady middle with 2 s crossfades, no ducking, ~11 LU under the voice; a different track for the montage + welcome; final -18 to -19 LUFS.
- **CTA:** a real HyperFrames motion graphic (glass cards, Dan's avatar, subscribe click → Subscribed + bell, like/share chips, UI sounds) timed to his words; never a lone floating icon.

## 4. QA gate

- Diff the captioned body against `body_plain.mp4` frame by frame (160x90 mean abs diff > 25 = a full-frame negation glitch); render with `-filter_complex_threads 1`.
- Negative captions over mid-grey (water, fog, overcast) vanish: swap to the blue remap inside the letters on those shots (`shorts_recap.py` `BLUE`, `lf_blue_patch.sh` for a long-form splice).
- Per-second RMS of the final: the music loop never dips to silence; welcome clip carries music only; captions carry every spoken word (re-transcribe the cut voice).
- Stock at 24/25 fps converted with `framerate`, not `fps`; jitter (phase-correlation) > 0.5 rejected; no CGI-on-black or night/nebula clips.
- Black/freeze scan, shot frame counts, loudness, contact sheets of every shot (each B-roll's 9:16 crop too, for the Shorts).

## 5. Rules and why

- **Keep every pause.** Silence is the meditation; shortening it broke Dan's flow. Only fully silent stretches over 12 s are trimmed.
- **Muted welcome clip** (its own audio is noisy) and **no SFX** over it. [2026-11-07]
- **One music track, looped on its steady middle:** stock tracks fade themselves, so a naive loop dipped to silence. [v3]
- **Bodoni cards only for breath cues and sacred lines:** Dan, 2026-11-06, ordinary key phrases stay as word captions.
- **One caption size per video:** Shorts jumped between 170 and 128 px and Dan noticed; `WORD_SIZE = 120` on Shorts. [2026-11-09]
- **Re-order joins** get the clean-voice rebuild, a ~0.45 s breath, beds entering in pauses, a -1 dBTP limiter (memory reorder-joins-clean-voice). [2026-11-15]
- **Shorts from a meditation:** under 90 s including the Shorts outro, same caption look, the same track for all except the Short holding the intro, B-roll re-cropped 9:16 per shot (`SX` subject centres), captions below faces on close-ups.

## 6. Server mode (Dan Autopilot)

For a `sources.kind = 'meditation'` source and its word-timed transcript:
1. Plan the long-form and up to five Shorts as §1-§3. Insert one `pieces` row for the long-form (`format '16x9'`, `recipe 'dan-guided-meditation'`, `platforms '{youtube}'`, `duration_s` planned) and one per Short (`format '9x16'`, `platforms '{youtube,instagram,tiktok}'`), all `status 'planned'`, with `title`, `hook`, `caption`, `hashtags` (SQL in the shared server-mode reference).
2. Build the long-form's lean work folder (scripts from `scripts/`, `cut.json`, `voice.wav`, `.ass` files, `shots.json`, montage and CTA HyperFrames projects; B-roll by `/assets/hub/...` path) and write its bundle:
   `python3 .claude/skills/dan-shorts-chop/scripts/bundle/make_bundle.py --work <dir> --self <name> --recipe dan-guided-meditation --format 16x9 --source-id <id> --piece-id <id> --input sources/<id>/original.mov=in/original.mov --entry "bash run_bundle.sh" --final final.mp4 --qa "--lufs -18.5 --lufs-tol 1.5 --tail 14" --timeout 7200`
   where `run_bundle.sh` (written into the work folder) is the whole chain of `references/awareness-walkthrough.md` §"Server entry": audio extraction, `proxy_chunks.py` (its `R` = `@@BUNDLE@@/in/original.mov`), `retranscribe.py`, `words_prepare.py`, `build_cut.py`, `make_voice.py`, `captions_build.py`, `plan_shots.py`, `montage_text.py` + HyperFrames render, CTA render, `render_body.py`, `assemble.py final.mp4 --stage montage|body|final`. The VPS writes every content decision first (hallucination list and corrections in `words_prepare.py`, cut policy times, card lines, montage lines, B-roll manifest, CTA time). Each Short gets its own bundle with `--format 9x16`, `--entry $'python3 shorts_build.py s1\nffmpeg -v error -y -i shorts/s1_final.mp4 -c:v libx264 -preset slow -crf 18 -profile:v high -level:v 4.2 -maxrate 14M -bufsize 28M -g 60 -pix_fmt yuv420p -c:a copy -movflags +faststart shorts/s1_short.mp4'`, `--final shorts/s1_short.mp4`, `--qa "--lufs -15.5 --lufs-tol 2"`. (`shorts_build.py` predates the 2026-11-12 playback rule and stream-copies an uncapped encode, so the level 4.2 / 14M re-encode is required; do the same on the Mac.)
3. Every encode goes through `$DAN_VENC`; assets resolve to `/assets/...`; outputs `out/video.mp4`, `out/thumb.jpg`, `out/qa.json`. Read the `feedback` table before planning.
