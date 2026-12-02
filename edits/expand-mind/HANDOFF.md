# Handoff: Luang Pi Peem "Expand Your Mind" Shorts (as of 2026-12-01)

Read this first, then `STATUS.md` (repo root, newest sections at the bottom), `CLAUDE.md`, the memory index, and the skill `.claude/skills/dan-shorts-chop/SKILL.md`. Dan's corrections are in `library/lessons/` and in memory (notably `interview-shorts-v2-rules`, `clean-cuts-no-repeats`, `captions-premium-v5`, `drive-revisions-v2-subfolder`, `shorts-length-and-curiosity`, `no-mit-content`, `monk-names-spelling`).

## What this project is
Six 9:16 monk Q&A Shorts (60-90 s each) cut from Dan's sunset temple conversation with **Luang Pi Peem** (spell it that way). Monk-robe style:
- night-style question opener (`qscene`): lowercase BodoniH kicker + giant Archivo question behind the cut-out monk;
- Public Sans Italic white captions with yellow key words, premium v5 (soft blur shadow, word-on-onset, phrases by meaning);
- giant Archivo yellow word behind the cut-out in some Shorts;
- black/yellow animated explainers;
- cinematic Storyblocks B-roll;
- rounded square two-shot card for reactions;
- "Watch the full episode on YouTube" outro (`v_outro_a`, 4.0 s).

| # | Title | Folder (V2 / V3) |
|---|---|---|
| 1 | What Happens When You Die | s1 / m1 |
| 2 | Is Hell Real | s2 / m2 |
| 3 | If You're Not Your Thoughts Who Are You | s3 / m3 |
| 4 | The Core Teaching of Buddhism Let Go | s4 / m4 |
| 5 | Your Thoughts Are the Thief of Your Happiness | s5 / m5 |
| 6 | Why Is the Mind So Negative | s6 / m6 |

## Where things stand
- **V2:** `out/2026-11-30/pending/LUANG-PI-PEEM-WISDOM-SHORTS-V2/`, also on Drive in `LUANG PI PEEM WISDOM SHORTS V2`.
  - Dan's fix round on S3, S4 and S5 replaced the files on Drive with his OK.
  - The old files are kept in `_before_v3/`.
- **V3 (latest):** `out/2026-12-01/pending/LUANG-PI-PEEM-WISDOM-SHORTS-V3/<n> <Title> V3.mp4`, also on Drive in `gdrive:DAN MEJIA/SHORT CONTENT/LUANG PI PEEM WISDOM SHORTS/LUANG PI PEEM WISDOM SHORTS V3/`. Uploaded and verified by size.
  - Lengths: 77.4 / 70.0 / 60.2 / 77.7 / 68.9 / 75.8 s.
  - QA all passed: sync OK, -15 LUFS, TP <= -1.5, High@4.2, 1-s peak <= 12.1 Mb/s, 0 black or freeze frames.
- **Waiting on Dan's review of V3.** Ask him to listen especially to:
  - the S2 joins at 0:26 and 0:42;
  - the S5 join at 0:13.

## What V3 changed (Dan's requests, 2026-12-01)
1. **Mirror + brighten so they feel like a new episode.**
   - Run with `MIRROR=1`. Footage only is flipped and lifted (gamma 1.2): camera, card, B-roll and cut-outs.
   - Captions, giant words, graphics and the outro are never flipped.
2. **Show only the person talking.**
   - Never cut to the silent listener.
   - Reactions appear only in the rounded square two-shot card.
   - Switches land in pauses or on existing joins, never mid-word.
3. **S2: remove the "heaven is a punishment" slip from the audio itself.** An on-screen correction is not enough.
   - Cut: "heaven is you know as a punishment… punishment what yeah".
   - Cut: Dan's "Hell, hell… did they say heaven? … got it".
   - It now reads "…accumulated good karma. Punishment, you know, if you do something bad… you go to hell. If you go to hell…".
4. **S5: remove the three reversed "the enemy of your thoughts is happiness" lines** and Dan's "What do you mean?".
   - Added the real follow-on conversation (source 531.7-558.67 s) to stay over 60 s.
   - It now ends on "…I don't think they're going to be like that."
5. **Rule: never splice words into a new order.** Only remove passages; keep real words in their original order.
6. **Cards must be clean and consistent.** Same size and position every time (`card_sq`, 1036x998, radius 48, mirrored crop `SQ_X0 = 1920-381-1122`).
7. **Drive versions:** each round goes in a new "<SET> V<n>" subfolder as "<n> <Title> V<n>.mp4". Never overwrite earlier versions unless Dan says so.

## How the build works
- Python: `P=/Users/aktorking/.ai-video-editor/venv/bin/python`. Working folder: `edits/expand-mind/`.
- Per Short `N` (s1..s6 for V2, m1..m6 for V3): `zsh work/rebuild.sh <N> <stages>`.
  - Stages: `qscene pic giant caps mix asm`.
  - Writes `BUILD-DONE N` or `FAILED <stage>` to `N/work/build.log`.
  - Output: `N/N<n> - <Title>.mp4`.
- Chains run in the background: `nohup caffeinate -i zsh work/mchain.sh & disown`, plus one waiter that greps for `M-CHAIN-DONE` in `work/mchain.log`. Don't poll.
- Timeline: 2.8 s question opener + cut body + 4.0 s outro (`v_outro_a`). The plan times are in cut time (SHOTS, SFX, GFXS, HIDE, GIANT, pins); final = cut + 2.8.
- **Re-cut workflow:**
  1. Edit `N/spans.json`, frame-snapped (x*30 is an integer).
  2. Run `work/remap.py N old_spans.json` to carry the plan times through.
  3. Run `work/voices.py N` (Whisper large-v3 → `voice.npy`, `work/tx_cut.json`, `words_out.json`).
  4. Fix PHRASES.
  5. Rebuild.
- **Caption phrase syntax:**
  - `{word}` = hidden transcript word.
  - `[word]` = display-only.
  - `[word@t]` = pinned to time t.
  - `*word*` = yellow.
  - A leading `#` hides the phrase under a graphic.
  - Tokens must match words_out in order, or caps fails with "phrase …: 'x' vs word i".
- **Audio edges:**
  - Place them using 10 ms energy plus the high-frequency (sibilance) share from `work/voice_clean.wav`. It's a float WAV: read it with ffmpeg f32le, not Python `wave`.
  - Whisper word ends run 0.1-0.3 s early on "-s" and "-ing", so verify by re-transcribing short voice-only windows padded with silence.
  - The "okay" Whisper sometimes reports at joins can be a hallucination; check with a narrow window.
- **Tools:**
  - `work/spkaudit.py N`: shots vs speaker words; "!!" flags a listener single shown over speech. The speaker labels in `work/spk.json` are noisy, so judge by meaning.
  - `work/spkwords.py N`: timed words with speaker marks.
  - `work/snap.py N t…`: quietest frame boundary within ±0.35 s.
  - `work/v2qa.sh N` (set `QA_DIR=…`): timing, joins, level, bitrate, loudness, `strip.jpg` and `head.jpg`.
- Backups: `build_bak_premirror.py`, `qscene_bak_premirror.py`, `sN/bak_v3/`, `m2/bak/`.
- Upload: `rclone copy` to the Drive path above, then compare `rclone ls` sizes. It prints a NOTICE about the shared rclone client_id being retired.

## Standing rules (from CLAUDE.md and memory)
- Nothing is posted automatically. Finals wait in `out/<date>/pending/`.
- Never edit `vendor/`. Never ask for or paste API keys.
- No MIT/AIT content. Spell iMonastery, Luang Pi River, Luang Pi Peem.
- Shorts run 60-90 s and are one complete thought with a hook, ending on a takeaway.
- Cut only real repeats, slips and awkward silences. Never cut an important word, and leave no doubled words at cuts.
- Final QA before every delivery. Report honestly that Claude can't listen, so Dan judges the sound.
- Permanent deletions need Dan's OK. Never spend Higgsfield credits without an estimate and a yes.
- Corrections that apply to future videos go into memory and the relevant skill the same day.

## Open items
- Dan's verdict on V3. Next fixes would go into a "V4" subfolder.
- Earlier: the Shanghai S4 fix, once Dan re-exports.
- Suggest Dan create his own rclone client_id, because the shared one is being retired.

- 2026-12-01: V2 build folders `edits/expand-mind/s1`-`s6` moved to the Trash (`~/.Trash/LPP-V2-build`) at Dan's request; V2 finals stay in `out/2026-11-30/` and on Drive. V3 builds are `m1`-`m6`.
