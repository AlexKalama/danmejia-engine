---
name: dan-book-doc
description: Faceless cinematic Buddhist-wisdom documentary episodes for Dan Mejia's book "Your Perception Is F*cking Up Your Life", built from Dan's own script and voice-over - word-exact VO with only the pauses shortened, a beat sheet anchored to script phrases, one unique 4K Storyblocks clip per beat landing ~1 s before its line, black/yellow HyperFrames explainer graphics and section dividers (no chapter cards, no invented titles), YU-Helvetica + Bodoni-H dynamic text and Archivo giant words that say exactly his words, Public Sans Italic subtitles, drum-free DAN SOUNDTRAX beds per act, tamed dark SFX, a 17 s hook montage + muted welcome clip, native 4K compose with frame-count asserts and a sync QA. Built and approved on episode 1 "Why Your Mind Always Wants More" (hedonic adaptation, edits/book-doc, Nov 2026). Use it whenever the user mentions the book documentary, the book series, a faceless doc, a new episode, "episode 2", Dan's voice-over draft or book script, "like the hedonic adaptation video", BuddhasWizdom-style structure, or when the Dan Autopilot server gets a source of kind book_doc, even if they don't name the skill. On-camera long-forms use dan-masterpiece-edit or dan-cinematic-edit.
---

# Dan book documentary (faceless)

**House style:** every look and sound number (captions, text animation, giant word, graphics kit, cards, textures, B-roll, framing, music/SFX levels, encode, QA, banned list) lives in the `dan-house-style` skill (`.claude/skills/dan-house-style/`). Read its SKILL.md before designing anything, and the matching `references/` file before building it. Where this skill and it disagree, the newer dated rule wins.

Dan on 2026-11-18: "do not await permission, go straight into it". He wants it very premium, cinematic, intriguing, with perfect audio. Every rule below came from his review of episode 1; treat each as a QA gate.

| File | Read it when |
|---|---|
| `references/spec.md` | Before planning: structure, B-roll, graphics, text, sound rules and their reasons. |
| `references/ep1-walkthrough.md` | To build an episode: every step of episode 1 with its script, inputs, outputs and the numbers to expect. |
| `references/broll-brief.md` | Before sourcing B-roll (the brief every sourcing agent follows). |
| `scripts/README.md` | When running anything in `scripts/`. |
| `.claude/skills/dan-shorts-chop/references/server-mode.md` | On the Dan Autopilot server. |

## 1. What an episode is

- One chapter of the book told by Dan's voice-over: 16:9, native 4K, 30 fps, ~14-18 min. Inspiration is @BuddhasWizdom for **ideas only** (open inside a concrete moment, one honest promise, a second hook a third in, never > ~3 min of pure concept, a recurring motif, a visual beat every 4-6 s, a closing loop). The look is ours.
- Order: 17 s hook montage (three VO lines, each over two fresh 4K clips, every word captioned, a giant print word per line, sunset flash + camera click per cut, flare riser into the cut) → muted `DAN FREE MIND INTRO MEDITATION TABLE.mp4` (4.5 s) → body → book CTA → end.

## 2. Order of work (scripts in `scripts/`, run inside `edits/<name>/`)

0. **Source (from ep 2):** one episode = one book chapter (`edits/book-doc-ep2/book/book.epub`, text in `book/txt/`). Dan voices his script in Fish Audio Story Studio with his clone "Dan Free Mind": read every block first and check every block's voice is Dan's (ep 2's last lines + outro sat on the stock default "Jordan"), every chapter is generated and the export ends on his sign-off; the block texts are the exact words for `script.md`. Regeneration = 1 credit per byte, quote Dan first. Section starts for the pause rule come from the `dv` dividers.
1. **VO:** Dan's WAV → `vo/vo_raw.wav`, 16 kHz copy → `vo/tx_small.py` (word times) → `vo/edit.py` (pauses shortened by punctuation: "…" 1.0 s, "?" 0.9, "." 0.72, "," 0.45, section start 1.4; words never cut) → `vo/voice_edit.wav`, `vo/words.json`. Check with `vo/tx_edit.py`. Ep 1: 17:48 → 14:52.
2. **Beat sheet** `beats.py`: `B` = (script phrase, kind, key) per beat (`b` B-roll slot, `g` full-frame graphic, `dv` section divider, `dan` Dan's own B-roll, `k` black hold); `T` = dynamic text moments. Then `plan.py` → `timeline.json` + `gfx/cues.json` (B-roll lead-ins, minimum graphic lengths).
3. **Show the plan** (beat sheet with times, graphic list, music per act) and go on unless Dan stops it.
4. **B-roll:** `slots.py` (keep / new + cinematography brief per slot) → job files `broll4k/job_*.json` → sourcing agents per `references/broll-brief.md` (Storyblocks 4K, thumbnails first, license only the chosen clip) → `broll4k/manifest_*.json`.
5. **Shots** `shots.py` → `shots.json` (one clip per beat, asserts no clip twice, no gaps).
6. **Graphics:** `gfx/g_<key>.py` for every `g` beat, `gfx/g_divider.py` for dividers, `gfx/g_text.py` for the dynamic text, `gfx/g_montage.py` for the hook text → `gfx/out/*.mp4|.mov` + `gfx/qa/*.jpg` stills (look at every sheet).
7. **Picture** `render.py segs` → `seg/<id>.mp4` (4K, graded, moving) → `normalize.py` (identical stream tags) → `body.mp4`.
8. **Subtitles** `caps.py` → `caps.ass`; **mix** `mix.py` → `mix.wav`; **compose** `compose.py` → `out/<NAME> (4K).mp4` (+1080p for review only).
9. **Hook** `intro.py video audio join` → `out/<NAME> - V2 (4K).mp4`.
10. **QA** (§4), upload notes (`UPLOAD_NOTES.md`: titles, description with chapters, tags, notes for Dan), deliver.

## 3. The look (numbers in `references/spec.md`)

- **B-roll:** every shot its own clip (no clip twice anywhere; the intro has its own clips), matched to the exact words over it with the most cinematic option, 4K, clean, no cheesy acting, brand badges, text or near-black shots. Lands ~1 s before its line (~0.3 s in fast lists). Graded (warm filmic grade, vignette, grain) with slow pushes and drifts.
- **Graphics:** black/yellow print explainers (#FFE300 on black paper texture, moving premium line icons, glow, corner ticks), at least 4 s (full-frame explainers 7 s); dividers have no label and no number, only words he says, each landing on its spoken word. Book orange only for book moments (cover reveal, CTA).
- **Text:** on-screen text = his exact words (only reword when he misspoke). YU-Helvetica white set-up + Bodoni-H yellow key word; Archivo Expanded giant print words for thesis lines; stacks land each word on its spoken word.
- **Subtitles:** Public Sans Italic 47, pure white #FFFFFF with yellow on important words only occasionally, soft black outline / very soft shadow (Dan 2026-12-02; the cream #FFFBE6 and hard drop shadow are retired), centred at y 928 (1080 space), lower-case phrases, key words yellow; hidden while a graphic, divider or text overlay is on screen.
- **Sound:** VO clean and close (~-16 LUFS final); one drum-free DAN SOUNDTRAX bed per act (HPSS percussion scan to pick), crossfaded in pauses, ducked under the voice, swells at turns; tamed dark SFX on graphic hits (whoosh on graphics, sub drop on giant words, HUD on stacks, flare on big text, riser + sub drop on a title). Limiter with `level=disabled`.

## 4. QA gate

- `shots.py` asserts: no clip twice, no gap between shots; it lists shots longer than their clip window.
- `normalize.py` prints decoded body frames vs expected; `compose.py` asserts every chunk's frame count and refuses to mux a short one; stale chunks are never reused.
- `python3 qa_sync.py "out/<NAME> (4K).mp4" [frames before the body]` (645 after the V2 intro): master vs `body.mp4` every 5 s; a large difference = drifted picture (the v1 "1:44" bug).
- `blackdetect` on the master; contact sheets of every shot (`qa/`); every graphic's stills sheet looked at; text matches the words under it; loudness -16 LUFS, true peak ≤ -1.

## 5. Rules and why

- **No clip used twice, intro has its own:** v1 had 150 shots from 100 clips, one clip 5 times; Dan called it unprofessional.
- **Text = his words, no invented headings:** the "Why Your Mind Always Wants More" title card and CHAPTER N cards were removed (the episode is chapter 1 of the actual book; the title wasn't his).
- **Compose never seeks:** v1 seeked inside `body.mp4` per chunk and one chunk ran ~44 s ahead, putting the hedonic graphic over unrelated words at 1:44.
- **Normalize before assembly:** mixed SAR / colour-range tags made ffmpeg stop mid-film.
- **Spending needs Dan's OK:** the Storyblocks plan has no music; generating music (Higgsfield ElevenLabs, ~35 credits per 4 min) was blocked without his explicit yes. Licensing B-roll clips Dan asked for is fine.
- **Delivery:** Drive `DAN MEJIA/YOUTUBE LONG VIDEOS/<new folder>`, 4K only (no 1080p, no notes). SHORT CONTENT is for Shorts only. Locally `out/<date>/pending/BOOK-DOC-EP<N>/`. Nothing is posted.

## 6. Server mode (Dan Autopilot)

For a `sources.kind = 'book_doc'` source (Dan's VO WAV; the script text comes with it or is the transcript) and its word-timed transcript:
1. Write `script.md`, `beats.py`, `slots.py`, divider and graphic specs, and the B-roll manifests (sourcing runs on the VPS with the Storyblocks tools; clips go to R2 or `/assets/hub/BOOKDOC/<episode>/`). Insert one `pieces` row: `format '16x9'`, `recipe 'dan-book-doc'`, `platforms '{youtube}'`, `title` (Dan's working title, never invented as on-screen text), `hook`, `caption` (description with chapters), `hashtags` (the tags), `duration_s`, `status 'planned'`. Vertical cut-downs later go through `dan-shorts-chop` as their own pieces.
2. Write one bundle with `.claude/skills/dan-shorts-chop/scripts/bundle/make_bundle.py --format 16x9 --recipe dan-book-doc --input sources/<id>/original.wav=in/vo_raw.wav --entry "bash run_bundle.sh" --final "out/<NAME> - V2 (4K).mp4" --qa "--lufs -16 --lufs-tol 1 --tail 14" --timeout 14400`, where `run_bundle.sh` is the chain in `references/ep1-walkthrough.md` §"Server entry" (VO edit → plan → shots → graphics → segs → normalize → caps → mix → compose → intro → qa_sync, whose JSON goes in `--extra-qa`).
3. Every encode goes through `$DAN_VENC`; the HyperFrames binary resolves to `hyperframes` on the worker; outputs `out/video.mp4`, `out/thumb.jpg` (1280x720), `out/qa.json`. Read the `feedback` table before planning.
