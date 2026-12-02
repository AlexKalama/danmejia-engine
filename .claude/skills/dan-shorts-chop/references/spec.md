# Dan Shorts: measured spec

All numbers were measured on Dan's own videos or set by his review notes (dates in brackets). Canvas 1080x1920, 30 fps. Fonts: `library/fonts/` (YUHelveticaBold.ttf, BodoniHBoldItalic.ttf, Bodoni72BookItalic.ttf, Archivo.ttf variable, Metropolis-ExtraBold.otf) and `library/fonts/dan-exact/` (Public Sans Italic from the CapCut cache). Longer history: `library/TEXT_BLUEPRINT.md`, `library/STYLE_BIBLE.md`.

## 1. Length and story
- Total 60-90 s **including** the Shorts outro: since 2026-11-29 the house-style card `edits/book-doc/gfx/out/v_outro_a.mp4` (4.0 s, 120 frames; "Watch the full episode on YouTube"). The old 3.733 s `SHORTS OUTRO FOOTAGE.mov` is retired. Over 90 s can't be promoted on Instagram. Aim 62-85 s of content. [2026-11-02]
- Shorts get no montage and no welcome clip: body + Shorts outro only. [2026-11-01]
- One complete thought, a hook first, curiosity toward @danfreemind at the end ("I have more videos about meditation, about the mind"). Ends on a takeaway or his sign-off; re-order passages so it does. A suspenseful close is fine; hanging is not. [2026-11-18]
- Monk footage: no MIT / AIT content at all; iMonastery; Luang Pi River; cut Luang Pi Duke lines. [2026-11-11]

## 2. Cutting
- Allowed cuts: (1) a real repeat, keeping the more natural copy; (2) a long awkward silence, shortened (sb.py: any quiet run over `squeeze` 0.85 s, 0.6 s for busy scenes, becomes ~0.35 s). Nothing else: no tightening, no dropped clauses. [2026-11-18]
- Stutters ("my my my", "so- so") are real repeats: remove. Pauses over ~0.4 s inside a thought in interviews get shortened. [2026-11-13]
- Every join sits in an energy dip (5 ms / 2 ms frames, aim below -60 dB); start a passage before its first word's onset on the energy curve (Whisper put "So" 0.65 s late once); end 0.1-0.2 s after Whisper's end, in the dip. 20-30 ms crossfades. Spans snapped to whole frames (`round(a*30)/30`). No source time is ever played twice. [2026-11-05 .. 11-19]
- A line moved from elsewhere must end on a finished thought; when Dan says "it jumps", restore what comes next if it carries meaning.
- Re-ordered joins: rebuild the phrases either side from the raw clean voice matched to the neighbour's level; keep ~0.45 s of breath at a join; music beds enter in a pause with a ~0.4 s fade; limiter so peaks stay ≤ -1 dBTP. [2026-11-15]

## 3. Framing
- **360 vlog (sb.py):** Dan centred 45-55 % across, whole body ~75 % of his on-camera time (sizes FULL hu 2.62 / FULL2 2.40, face pinned at 0.19-0.21 of the height), one closer WAIST shot (hu 2.05, face at 0.28) only while the closer share is under 25 %, never two in a row, never over 8 s; every cut changes size. Under a graphic or the giant word: FULLG (hu 3.1-3.4, face at 0.50) so the graphic keeps its size and nothing touches his face. Real 360 turns for places; a look-away moment is one held, locked shot. Flat horizon, no shot under 12 frames.
- **Two-camera interview (night monk Shorts, measured on 17 of his):** close camera face width 0.38-0.41 of the frame, centre x 0.50, face y 0.36; wide camera face width 0.22-0.26, x 0.50, y 0.45. One fixed scale per camera per Short, no punch-ins, no zoom ladder (median in-shot zoom 0 %/s). Holds median 3.5 s (2-6 s, up to 8-10), 2.2-3.3 cuts per 10 s, 4-12 angle switches, ~3 same-framing jump cuts per Short. Screen time close 40-60 %, wide 30-50 %, B-roll cards 5-30 %. On the facing camera centre between the face and the robe centre and re-centre per shot. [2026-11-12/13]
- **Interview Shorts:** show ONLY the person talking, the whole time they talk; never cut to the silent listener. A reaction is shown only inside the rounded square two-shot card (1036x998, radius 48, same size and place every time). Switch speakers only in a real pause or on an existing join. [2026-12-01; replaces the 2026-11-09 "listener gets reactions" rule]
- Face never covered by text or graphics; the text keeps ONE position and the framing (`face_at`) keeps the face clear.

## 4. Captions
### Civilian (non-monk) dynamic text: FINAL approved S1 direction [2026-11-18 night]
- Styles (ASS, PlayRes 1080x1920; `sb.py` caps stage):
  - `W` YU-Helvetica 88 px, ScaleX 94, Spacing -5, **Bold 0** (libass adds synthetic bold on the Bold file otherwise), white.
  - `Y` BodoniH 138 px, ScaleY 112, Spacing -8, bold italic, yellow &H0000FCFC, hard olive shadow (`\4c&H001C1E&\4a&H2E&\xshad3\yshad4`).
  - `B` Bodoni 72 (Book Italic) 110 px, ScaleY 108, Spacing -3, yellow: the alternate second line.
- Position: white line top y 1215; yellow line y 1264 (Y1+49); Bodoni-72 second line y 1269; second white line y 1277; stacked Bodoni-H line step 97 px. ONE fixed position for the whole Short.
- 760 px column centred on x 540 with 192 px side margins (2026-11-22; the 2026-11-20 x 476 column is retired), never under the right-hand buttons. A white line too long splits into two lines at the same size; a yellow phrase too long becomes two stacked Bodoni-H lines (two-word phrases) or Bodoni 72 at its fixed size. Never scale to fit.
- Phrases of up to 3-4 words appear on their spoken time (never word by word); a phrase never crosses a sentence start, never ends on a small connecting word (I, the, to, a, and, of, that, so, but, you, in, is, at, for, with...), never crosses a pause over 0.40 s. Every other two-line phrase switches its second line to yellow Bodoni 72. Names and numbers can go yellow inline.
- In-effects rotate, never the same twice in a row: rise (14 px, blur 6→0, 0.22 s), smooth blur-zoom (blur 14→0, scale 110→100, 0.32 s), sci-fi scan box (smoked box + white corner ticks wiping L→R), yellow frame drawing around the key words, typed Bodoni with a white caret. Out: blur-dissolve (0.24-0.26 s) or yellow marker sweep turning the words black. **No RGB glitch in or out** (Dan dislikes glitch). Out animations are dropped when speech is fast (next phrase within 0.2 s, or a phrase on screen under 0.7 s).
- One phrase on screen at a time (gone 0.07 s before the next). A soft dark glow (black, alpha A8, blur 40) behind the words only where the picture under the caption band is bright (mean > 135 or > 22 % near-white).
- Word times: a large-v3 pass on the Short's own cut voice, aligned word-to-word to the corrected caption text (`timed_words`). Words with Whisper probability under ~0.4 are suspects ("just run" was "just rot").
### Monk (saffron robe) subtitles [2026-11-12]
- Public Sans Italic 400, size 64 (libass; 56 read too small, 2026-11-29), spacing 0, pure white #FFFFFF with yellow #FFE300 occasionally on important words, soft black outline / very soft shadow (Dan 2026-12-02; cream #FDF0CE and the hard outline are retired), centred, lines up to ~730 px (~40 characters), 1-2 lines, bottom line at y 1585-1640, phrase chunks (not 2-3 word lines).
- On top only: one opening hook (the question-opener scene, 2.8 s then a clean cut into the answer, Dan 2026-12-02; was 6-7 s) and 1-2 big caps words. Top key-sentence lines (YU-Helvetica landing as he speaks) at most twice per Short. [2026-10-18, 11-13]

## 5. Giant word and graphics
- Giant word: Archivo Expanded Black (`Archivo.ttf`, variation wght 900 / wdth 125), not stretched, yellow #FFE300 with the ink texture (`edits/lumpi-river/mg/tex/ink.png`), Gaussian glow (σ 18, 32 %), white-to-yellow wipe up over 0.42 s, scale 0.86→1 settle with blur 12→0 over 0.34 s, 6 % punch-in of the whole frame; width ~760 px (font ≤ 300 px), centred on x 476, top never above y 288, phrases with a space and over 9 characters stack on two lines; bottom tucked behind the top of his head (BiRefNet cut-out of Dan over it). Starts 0.35 s before its word, holds to the end of the sentence (+0.2 s, max 2.4 s after the word), never runs into a cutaway. [2026-11-14]
- Graphics: black/yellow explainers with moving premium icons (Apple-like 3D, never cartoonish), cropped to their drawn box and scaled into the safe box: x 64-888, from y 288 (the top 288 px stay empty for the platform UI) down to 30 px above his face (max y 1248, min 380 px tall), with a top shade (alpha 150 → 0 over 900 px). Under a graphic Dan's face sits at 0.54 of the height (0.56 for the closer BEAT size) so the graphic keeps its size. Dan whole and small beneath; never the close shot under a graphic. Explainers short and clear; when no graphic makes the point at a glance, use literal B-roll. No sticker chips (yellow skewed labels), nothing skewed. [2026-11-13]
- A full-screen card starts on the word it illustrates; Dan stays on camera until then. Numbers in Metropolis ExtraBold, never condensed Bodoni. [2026-11-12]

## 5b. Safe box and brand chips (2026-11-20)
- Nothing above y 288 or right of x 888 on any frame: captions, graphics, giant word, chips. Text centres on x 540 with 192 px margins (2026-11-22). Dan's own framing stays centred on the picture. Research and sources: `.claude/skills/dan-brand-callouts/references/safe-zones.md`.
- Brand chips (real logo tile + name on a black pill, yellow hairline, 100 px tall, spring-in with life, gone with the sentence): `.claude/skills/dan-brand-callouts/references/design.md`.

## 6. B-roll
- Picked by the meaning of the whole passage; would a viewer with the sound off get the line? Literal positive images (healthy = a happy active person, gratitude = arms raised). Mind talk → cinematic mind footage; meditation → his own footage (`DAN FREE MIND HUB/DAN BROLL (Drive)/`, sparingly, steadiest window, centred). Never random filler; no near-still clips (motion ~0.13 read as frozen).
- Rounded card on black: width 1037, radius 48 (Luang Pi: 1037x998 at x 21, y 403), or full-screen 9:16 when the subject fits. Subject centred, never cropped out. First B-roll 5-6 s, through the whole thought. 24/25 fps stock converts with `framerate=fps=30`, not `fps=30`.

## 7. Sound
- Voice: the long-form chain (sb.py voice stage: per-phrase level ride to -22 dB, gate, compressor 2.2:1, loudnorm I -19). Clean, close, every word audible.
- Music: one track from `DAN SOUNDTRAX/` from frame 0 through the outro, normalised to -26.5 LUFS (~7.5 dB under the voice), 0.35 s fade in, easing out over the outro (cos² to 10 %). Music matches the emotion of the talk. Never drops out.
- SFX: 8-10 per Short (Dan 2026-12-02: fine as long as each is well-timed, intentional and soft; was 12-16), never the same sound twice in a row, every one through `tools/cinematic/sfx_tame.py` (-5 dB, peak cap -16, RMS cap -25), felt never louder than the voice. Roles: flare at 0 s, riser into the giant word + a sub drop on it, HUD screen on each graphic, low whoosh / reverse riser or a soft glitch on each cutaway, a felt low hit on every fourth emphasis line (never within 2.5 s of another effect), quiet glitch ticks on a few jump cuts. No per-caption pops, no whoosh on every card. Palettes in `sb.py` mix stage and `tools/sfx_plan.py`. [2026-11-04, 11-09]
- Final mix: loudnorm I -15, TP -1.5, LRA 9, then a 0.84 limiter; AAC 256k 48 kHz.

## 8. Encode (playback)
`-c:v libx264 -preset slow -crf 18 -profile:v high -level:v 4.2 -maxrate 10M -bufsize 6M -g 60 -pix_fmt yuv420p -movflags +faststart`. A 50 Mb/s peak at level 6.2 stalled laptop players for ~2 s at the giant-word moments. [2026-11-12] On the server the same flags go through `$DAN_VENC` (the bundle's ffmpeg shim).
