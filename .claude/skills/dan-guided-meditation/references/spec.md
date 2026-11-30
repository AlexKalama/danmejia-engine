# Guided meditation: spec and lessons

Source of truth: memory `guided-meditation-format` (Dan, 2026-11-06 .. 11-09), `library/GUIDED_MEDITATION_SPEC.md` (measured on MONK, SUB, ROOT and PHAN; PHAN is the newest and wins where they differ), and the "Come to Awareness" build (`edits/awareness/`, delivered 2026-11-06 .. 11-07, Shorts in `out/.../COME-TO-AWARENESS-SHORTS/`). Monk robe, 16:9, ~15-20 min.

## Structure
| Part | Spec |
|---|---|
| Hook montage | 8-12 s, 2-3 voice lines pulled from later (open on the most relatable line, never the payoff), each over its own shot (Dan from the cut body, or calm B-roll), slow 5 % zoompan on a 3840-wide supersampled input, white flash 0.18 s between lines, white flash out. Text = non-monk Shorts style (YU-Helvetica white set-up line, Bodoni-H bold italic or Bodoni 72 Book italic yellow emphasis; SM 104 px tracking -0.075 em, emphasis 176 px; entrances rise / blur / softrise; out blur 0.2 s; block top y 620). Its own track. |
| Welcome | `DAN FREE MIND INTRO MEDITATION TABLE.mp4`, 0.12 s white fade in, **muted** (music only), no SFX. |
| Body | Greeting on camera; ~70 % B-roll; Dan for demonstrations (neck, posture), teaching lines, the blessing and goodbye. |
| CTA | HyperFrames: glass cards, Dan's avatar (from `DAN FREE MIND BLK END SUBSCRIBE.mp4`), subscribe click → Subscribed + ringing bell, like/share chips, UI sounds, on the empty side of Dan, under the captions, timed to "comments" / "subscribe". |
| End | `THANKS FOR WATCHING 2.mp4`, 0.3 s white flash in, music under it, fading over the last ~3 s. |

## Cutting
- Keep every pause. Trim: dead lead-in (start 0.8 s before the first word), the tail (1.6 s after the goodbye), fully silent stretches over 12 s (keep 12 s + ¼ of the excess, only when the cleaned voice has nothing above -60 dB inside), the face-wiping pause before the outro talk (keep a 1.2 s breath), and unintended repeats / restarts / fillers (a mispronounced first "So today", a stray "of", a filler "like"). Start a cut a few ms before the word onset or a fragment survives. Verify by re-transcribing the new audio.
- Joins covered by B-roll. Frame-exact (whole 1/30 s), audio 0.12 s fades.
- A finished body is trimmed by decoding to a pipe and dropping frame indices (`trim_video.py`), never with ffmpeg `select` (frame drift).

## Words
- Whisper drifts after long silences and drops quiet speech: transcribe block-wise on cleaned, boosted audio (`retranscribe.py`), drop prompt-echo hallucinations ("guided meditation by dan", "thank you for watching", ...), snap each block's first word to the energy onset. Captions must carry every spoken word.

## Body captions (negative words)
- Metropolis Extra Bold, lowercase, ~150 px at 1080p in the long-form (tracking -7), ONE size for every word; in Shorts `WORD_SIZE = 120` (140 was a little big; 170/128 mixed sizes were rejected).
- One word at a time; fast words grouped into a two-word line side by side (never stacked, never two units overlapping; a pair too wide plays as two single words).
- Position ~54 % of the height; over Dan on camera the lower third (~59 %) so the face is clear; on Shorts close-ups below the face.
- Effect: libass renders a white-on-black mask (`words_mask.ass`), ffmpeg negates the picture inside it (difference blend, "negative"), 3-frame blur-in. Render with `-filter_complex_threads 1` (a full-frame negation glitch appeared once in a long render).
- Mid-grey backgrounds (water, fog, overcast): the negative of grey is grey, the word vanishes. Inside the letters use a blue remap of the picture's own luma (`BLUE` in `shorts_recap.py`; long-form splice `lf_blue_patch.sh`, re-encoding keyframe to keyframe so the rest stays bit-identical), only on the words over that shot.
- No captions in silence.

## Cards (yellow Bodoni-H)
- #FCFC00, solid dark extruded shadow, ~150 px. Only for counted breath cues (Breathe in / Hold / Breathe out) and sacred / mantra lines (the blessing, two-line style). They replace the word captions while shown. Longer lines: a YU-Helvetica lead-in + one short Bodoni line. Not for ordinary key phrases.

## Picture
- iPhone raw is HLG / Dolby Vision BT.2020: tone-map to BT.709 (`zscale ... tonemap=mobius:param=0.3:desat=0 ... hue=h=8:s=0.88,eq=gamma=0.98`) and compare against macOS QuickLook (`qlmanage -t`); untagged conversion looks muted. Awareness crop: 2560x1440 at x 717, y 610 of the 4K frame (Dan at ~49 % x), scaled to 1920x1080.
- B-roll: calm nature, ocean, forest, people meditating, breathing close-ups; smile passages get smiling people (not Dan). Mean ~14 s, 7-26 s holds, long and slow in silent breathing, hard cuts at phrase gaps, no zooms on B-roll, never repeated, picked by the theme of the passage. Reject CGI-on-black, night / nebula clips, and shaky clips (phase-correlation jitter > 0.5). 24/25 fps stock through `framerate` blend, never `fps=30`.
- Dan: 3-5 slow zooms per video, 10-15 %, frame-exact with cv2 (mkv reader needs `-fps_mode passthrough`).

## Sound
- Voice: RNNoise (mix 1.0) + afftdn (nr 14, nf -50) + de-ess + EQ + compressor, then a word gate (everything outside words +0.30 s before / +0.45 s after muted with 0.2 s ramps) so pauses hold only music; pulled back 0.035 s for the chain delay.
- Music: one track for the whole meditation, looped on its steady middle with 2 s crossfades (stock mp3s fade themselves; a naive loop dipped to silence: check per-second RMS), no ducking, ~11 LU under the voice; a different track for montage + welcome; runs under the end screen and fades only the last ~3 s. Final about -18 to -19 LUFS (PHAN measured -23.2, MONK -18.5).
- No SFX over the welcome clip; CTA gets quiet UI sounds.

## Shorts from a meditation (2026-11-07)
- Up to 5, each under 90 s with the Shorts outro; same caption look; long pauses tightened (the long-form keeps them); one track for all except the Short holding the intro (before the meditation starts), which gets a different track.
- Dan cropped 9:16 straight from the 4K raw; B-roll re-cropped to 9:16 with per-shot subject centres (`SX`); check every B-roll's vertical crop on a contact sheet first.
- Encode the final at H.264 high level 4.2, maxrate 14M (the Shorts playback rule; `shorts_build.py` predates it).
