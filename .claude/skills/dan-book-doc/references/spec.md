# Book documentary: spec and rules

Sources: memory `book-documentary-project` (2026-11-18/20), memory `faceless-doc-broll-rules` (Dan's review of ep 1, 2026-11-19), `edits/book-doc/PLAN.md` and `UPLOAD_NOTES.md`. The series: faceless Buddhist-wisdom documentaries from Dan's script and voice-over for his book *Your Perception Is F\*cking Up Your Life* (orange/black cover, `edits/book-doc/cover.png`).

## Structure (episode 1, 14:52 body + 21.5 s intro)
| # | Section | Picture |
|---|---|---|
| hook | three VO lines pulled from later (ep 1: "three months" / "barely notice" / "normalize"), 17 s | two fresh 4K clips per line (not used elsewhere), every word captioned, one giant Archivo print word per line on its spoken word, sunset flash + camera click on each cut, flare riser peaking on the cut into the welcome |
| welcome | `DAN FREE MIND INTRO MEDITATION TABLE.mp4`, 4.5 s, muted | music only, nothing else |
| 0 | cold open inside a concrete moment ("the car… the apartment…") | intimate B-roll of getting the thing; word-synced text on key nouns |
| 1 | the turn | the same kind of shots desaturating; "becomes normal" pairs; recurring motif #1 |
| 2 | question + one honest promise ("stay with me") | giant print question, dark pause |
| 3 | host intro ("Hey, I'm Dan Mejía") | Dan's own temple B-roll (`DAN BROLL (Drive)` E0010017 9.3-13.8 s, E0010005, A0010046), name tag |
| 4+ | concept → lived example, alternating (never > ~3 min of pure concept) | explainer graphics, dividers, B-roll |
| end | loop to the next episode / the book; CTA; "What a beautiful f\*cking day to be alive." | book cover (orange) reveal, book CTA, end |
A visual beat every 4-6 s, a bigger scene change every 2-4 min, a recurring motif (ep 1: the moving finish line, 4-5 returns, changing each time).

## VO
- Dan's read is used word for word. Only pauses change, by the punctuation before them: "…" 1.0 s, "?" 0.9 s, "." 0.72 s, "," 0.45 s, section start 1.4 s (`vo/edit.py`). Ep 1: ~330 pauses of 1-1.6 s, 17:48 → 14:52.
- Voice clean and close; final mix -16 LUFS, TP -1.5.

## B-roll (Dan, 2026-11-19)
- No clip used twice anywhere; the intro (before "Hey, I'm Dan") has its own clips. `shots.py` asserts it.
- Every shot matches the exact words over it; cinematography beats literal matching (for "rain", the most cinematic rain shot that fits the thought).
- 4K (3840x2160 MP4 2160p from Storyblocks), horizontal, real footage, clean: no cheesy stock acting, no visible brand badges or car logos, no text or watermarks, no near-black shots. Slow motion not required; calm, clean camera work.
- Lands ~1 s before its line to prime the viewer (`plan.py`: lead = min(1.0, 0.22 × previous beat, ...)); fast lists ("The car. The relationship.") ~0.3 s.
- Graded in `render.py`: `eq=contrast=1.07:brightness=-0.012:saturation=0.9:gamma=0.98`, colour balance warm highs, soft S-curve, vignette, grain 3; moves in / out / left / right / up (7-9 % over the shot, cosine eased), centred on the clip's `subject_x` (clamped 0.3-0.7). 24/25 fps through `framerate`, others `fps=30`.
- Dan's own B-roll only for his intro, the monastery line and the closing.
- Sourcing: `broll-brief.md` (Storyblocks search → thumbnails contact sheet → 4K check → license only the chosen clip → usable window + subject x → manifest).

## Graphics (HyperFrames, `gfx/kit.py`)
- Palette: yellow #FFE300, black #0B0B0B, white, grey #8A8A84, paper texture (`lumpi-river/mg/chaos/tex/paper_k.jpg`), vignette, grain, soft yellow glow. Fonts: YU-Helvetica (`.yu`), Bodoni-H (`.bh`), Bodoni 72 italic (`.b72`), Metropolis ExtraBold / Medium (`.me`, `.mm` labels with wide tracking), Archivo Expanded Black (`.ar`).
- Every timing inside a graphic comes from `Cue(name).at("phrase")`: the VO word times from `gfx/cues.json`. Words land on their spoken word.
- Explainers (ep 1): adaptation loop (WANT → GET → EXCITEMENT → ADAPT → WANT MORE, the ring speeds up on the second pass), moving finish line (recurring), money ladder ($5,000 → $50,000, "satisfied" one rung above), the smartphone (icons collapse into one spinning loader), two sentences side by side, the comparison equation (terms crossed out), the motivation fork, the disappearing calendar, the agreement contract, "THIS IS YOUR LIFE".
- Minimum on screen: full-frame graphics 7 s, dividers and cards 4 s (`plan.py` `MINDUR`). Chapter cards at 1.5-2 s were too short.
- Section dividers (`gfx/dividers.py` spec, `g_divider.py`): glow, corner-tick frame, big YU title with a yellow rule wiping under it and a light streak; optional small yellow `pre` line and a yellow `strike`. No "CHAPTER" label, no number, only words he says, each on its spoken word. Dan liked the TIME and COMPARISON look.
- Never invent titles or headings. Orange only for book moments.

## Dynamic text (`gfx/g_text.py`, `beats.T`)
- Styles: `big` (YU-Helvetica white set-up + Bodoni-H yellow key word), `giant` (Archivo print words, thesis lines), `quote` (two-line Bodoni italic), `stack` (words stacking, each on its spoken word). On-screen words are his exact words ("mentally somewhere else", not "elsewhere"); reword only when he misspoke. Alpha overlays (`.mov`) composed over the shots.

## Subtitles (`caps.py`)
- Public Sans Italic 47, pure white #FFFFFF, soft black outline / very soft shadow (Dan 2026-12-02; cream #FFFBE6 and the hard drop shadow are retired), centred at y 928 (1920x1080 space, scaled in the 4K compose), lower-case phrases, sentence-aware breaks; key words yellow (`KEY`); proper nouns capitalised. Hidden while a full-frame graphic, divider or text overlay is on screen.

## Sound (`mix.py`)
- One drum-free DAN SOUNDTRAX bed per act, picked with an HPSS percussion scan (ep 1: DARKEST HOUR, Lemon Voltage, COUSIN, Organlight Silences, WINGS TO FRY, SKY DADDY at -27.5 .. -30.5 LUFS before the mix), crossfaded in pauses, ducked under the voice, +2.5 dB swells at the turns (promise → "Hey, I'm Dan", "This is your life", the close).
- SFX through `tools/cinematic/sfx_tame.py`, never the same twice in a row, peak on the hit: low whoosh on graphics and dividers, reverse riser into the loop, Riser Dark + sub drop on a title, sub drops on giant words, HUD Screen on stacks, Flare two on big text.
- Master: two-pass loudnorm I -16, TP -1.5, LRA 11, then `alimiter=limit=0.84:level=false`. The intro joins with `alimiter ... level=disabled` (auto level made it -14.4 LUFS with +0.6 dB peaks).
- Hook audio: its own track (ep 1: SULTAN OF ABABUA from 24.6 s, its drop on the welcome cut), camera click on each sunset flash, one flare riser peaking on the welcome cut, nothing over the welcome clip; the body bed takes over after.

## Picture pipeline rules
- Native 4K segments with content-hash names; `normalize.py` gives every segment identical tags (SAR 1:1, limited range, BT.709) before concat; mixed tags made ffmpeg stop mid-film.
- `compose.py` slices `body.mp4` once into 60 s keyframe-aligned slices (1800 frames), overlays the text `.mov`s and subtitles per chunk, asserts each chunk's frame count, never seeks, never reuses a stale chunk; then concat + `mix.wav` → 4K master (+1080p for review).

## Delivery
- Drive `DAN MEJIA/YOUTUBE LONG VIDEOS/<new folder>`, 4K only (Dan 2026-11-20; ep 1 first went to SHORT CONTENT by mistake). Local `out/<date>/pending/BOOK-DOC-EP<N>/`. `UPLOAD_NOTES.md`: 2-3 title options, description (hook paragraph, book line + [BOOK LINK], chapters with times, his sign-off), tags, notes for Dan (music, VO handling, picture sources).
