# Shorts QA gate

Run every item before a Short leaves the machine. Fix, re-run, then deliver. Report what you measured and what you only sampled; you can't hear the film, so Dan judges sound and feel.

## 1. Build asserts (built into sb.py)
- `edl`: prints every segment's text and the total with the outro: must be 60-90 s.
- `render`: every shot file has exactly its planned frame count (assert), `base.mp4` frames = plan (assert). Shots under 12 frames are merged.
- `asm`: final frames = body + outro frames (printed); check it.

## 2. Joins: the three-check audit (every join, every Short) [2026-11-19]
1. **Energy at both edges.** For each `edl.json` segment boundary, plot or print the 10 ms RMS of the clean voice (`vad.load2(clip)`) 0.3 s either side of `a` and `b`. Each edge must sit in a dip (≤ 30 % of the 85th-percentile speech level, aim below -60 dB). `tools/cut_energy_check.py` does this for the Great-Wall `cut.json` layout; for sb.py read `shorts/sN/edl.json` the same way.
2. **Splice test.** Build the candidate join from the build's own voice (`vad.load2`, 30 ms crossfade, as the `voice` stage does) and transcribe ~2 s either side with large-v3 (`$P shorts/txcheck.py <16k wav>`).
3. **Read the words.** Compare the join transcript and the whole Short's transcript (`tx_voice.json`) against the source words (`tx2/<clip>.json` over the same spans). Every missing word that is not a real repeat goes back in. Clipped endings show up as other words ("useful" → "used"), slivers of removed words as stray syllables before the next word.
The original join-audit helpers (joinaudit / eplot / splicetest) lived in a scratchpad and are gone; rebuild them from the three steps above when needed.

## 3. Picture
- `zsh shorts/qa.sh N`: 12-frame contact sheet (`shorts/sN/sheet.jpg`), blackdetect (0.25 s, 0.06) and freezedetect (n 0.002, 1.2 s), loudness → `shorts/sN/qa.txt`. Look at the sheet.
- `$P shorts/qa2.py N` → `shorts/sN/qa2.json`: black frames, single flash frames, held runs (micro-freezes) in the body (outro excluded), captions over bright background (`captions_weak`), LUFS, true peak, clipped samples in `mix.wav`, voice gaps over 1.1 s.
- `$P shorts/stills.py N` → first/middle frame of every shot. Check: Dan centred, whole body share, horizon flat, nothing over his face, graphics fully inside the frame.
- Face jerks / crop slides after cuts / 1-3 frame wrong-picture glitches: `tools/jerk_scan.py`, `tools/clean_cuts_check.py`, `tools/glitch_scan.py` (Great-Wall file layout; adapt the paths for sb.py builds). Read frames in order; `cv2` seeking on mkv is inaccurate.
- B-roll motion: a clip with near-zero motion reads as a hung screen; replace or push it.

## 4. Captions
- Every spoken word captioned, in order, no doubled words (diff `units.json` words against `tx_voice.json`), spellings fixed (`FIX`, names, iMonastery).
- Low-probability Whisper words re-checked.
- Fixed sizes (no per-phrase scaling), one position, inside the 760 px column centred on x 476, never over the face (`faces.json`).
- Safe box: nothing above y 288 or right of x 888 on any frame; every brand chip checked on the real picture (`dan-brand-callouts` QA).

## 5. Sound
- Loudness -15 LUFS ±1, true peak ≤ -1 dBTP, zero clipped samples, music audible from frame 0 to the end of the outro (per-second RMS has no dip to silence), SFX count 12-16 and never the same twice in a row (printed by the `mix` stage).

## 6. Playback
- `ffprobe`: H.264 high, level 4.2, 1080x1920, 30 fps, AAC 48 kHz; 1-s video bitrate peak ≤ 15 Mb/s (finals are capped at 14M). The bundle's `qa_generic.py` measures all of these.

## 7. Delivery
- Mac: copy the checked finals to `out/<date>/pending/<PROJECT>-SHORTS/` with `S<N> - <title>.mp4` names. Nothing is posted.
- Server: `out/qa.json` with `"pass": true`, then the piece goes to the swipe feed (`ready`).
- Then append the round to `STATUS.md` (Mac only; the server writes the database instead).
