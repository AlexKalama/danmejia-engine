# Dan Mejia on-screen text: blueprint

## v3 (current, from Dan): two modes by outfit. Overrides tiers A-E below (kept as history).

Fonts are Dan's own, in `library/fonts/dan-exact/` (copied to `library/dan-text/fonts/`): YU-Helvetica Bold,
BodoniH Bold Italic, Public Sans Italic. Measured pixel for pixel on @danfreemind Shorts at 1080x1920.
Sizes were fitted with each font's own metrics (PIL) to the ink boxes in his frames. Same-words renders beside
his frames are in `clips/img-5277/qa_modes.png`.

**Mode switch:** `make.cjs --mode monk|civilian`, otherwise auto. Auto reads the saffron outfit score of `base-nocap.mp4`
(`library/dan-text/outfit.py`: share of pixels with HSV hue 0.04-0.11, sat >= 0.6, val >= 0.45, mean of 8 frames;
>= 0.08 = monk). Check against `data/outfit_scores.json`: 2BUBRdP28tg 0.255 vs 0.205, GEl52SSpZow 0.206 vs 0.214,
KMyjJ3U1D-Y 0.004 vs 0.0, E7I6UW60bUs 0.016 vs 0.0. img5277-clouds scores 0.202 (monk); route pieces 0.004-0.008 (civilian).

### MONK (robe)
| element | font | size @1920 | tracking | colour | shadow | position | source |
|---|---|---|---|---|---|---|---|
| subtitle rail (every word) | Public Sans Italic 400 | 42 px (ink h 38 px incl. ascender/descender; x-height band 21 px) | +0.02em | #FFFBE6 (sampled FCFCEC-FCFCF4) | 0 0 1.5px black .9, 1px 2px 3px black .8, 0 0 8px black .35 | centred, box 62% wide (wraps like his), line 1 baseline 80.1%, line pitch 55 px, max 2 lines | na3UVU-ZgKM 5.5 s: line 1 x235-836, y1507-1545; line 2 x407-672, y1562-1599 |
| opening hook | YU-Helvetica Bold, caps | 60 px (cap 44 px) | -0.085em (letters touch) | #FFFFFF (yellow #FCFC00 variant exists) | 2px 2px 0 black .85, 4px 5px 2px black .6 | centred, box 75% wide, cap top 23.5%, pitch 68 px | na3UVU-ZgKM 1.5 s: line 1 x132-941, cap 452-496; line 2 x300-787, cap 520-563 |
| big caps word (1 for clips <= 25 s, else 2) | YU-Helvetica Bold | 150 px | -0.05em | white, faint glow | 0 0 18px white .3, 6px 8px 8px black .45 | behind the head at 30% (matte); front variant at 58% | YEX04XvxQQM 5.5 s "THE WILL"; danmejia3d SUFFERING / FREE |

- Rail motion: none. Cards hard-cut at the next phrase, max 46 characters / 10 words, break at . ? ! or a 0.5 s gap.
- Hook motion: per-word blur-in, 12 px to 0 in 0.22 s, scale 1.08 to 1. It holds until the sentence ends + 0.7 s (min 2.2 s), then blurs out in 0.16 s.
- Big word: blur-in 16 px, scale 1.15 to 1 in 0.22 s; holds about 1.2 s.
- No BodoniH, no punch phrases.

### CIVILIAN (normal clothes / shirtless)
| element | font | size @1920 | tracking | colour | shadow | position | source |
|---|---|---|---|---|---|---|---|
| phrase lines | YU-Helvetica Bold | 80-112 px per line, varied by phrase; one short word alone 120-150 px; floor 72 px | -0.11em | #FFFFFF, one keyword #FCFC00 | 3px 3px 0 black .55, 7px 8px 4px black .45 | block centred at 57% (median of UPZy2sPH9Vo text rows), line-height 0.86 | UPZy2sPH9Vo 1.5 s "If you are not happy": cap 72 px -> 98.6 px font, fitted tracking -0.11/-0.12em; "right now..." 150 px |
| emphasis lockup | BodoniH Bold Italic, Title case | 128-155 px | -0.08em | #FCFC00 | same | small YU line (58 px) above or below it | "Anything" 3.5 s: 615x119 ink -> 132 px (ours 619x119); "Eightfold" 17.5 s: 703x138 -> 153 px |
- Text ink-height spread in civilian Shorts (2 fps, first 30 s): median line band 56-86 px, p90 104-184 px
  (UPZy2sPH9Vo, rdf3hUbbP34, E7I6UW60bUs, KMyjJ3U1D-Y); text centred at 57-59% down.
- Phrases are split at . ? ! , or a gap over 0.3 s, at most 5 words, laid out 1-3 words per line. A lockup fires about every 6.5 s on a keyword of 5+ letters.
- Motion is deterministic per phrase and cycles four styles: blur-in (14 px to 0, 0.2 s), mask slide-up (yPercent 105 to 0, 0.24 s power3),
  scale-settle (1.25 to 1; the keyword 1.45 to 1 with back.out), and per-letter stagger (y 28, blur 6, 0.022 s stagger).
  The keyword gets a 1.08 kinetic pulse, and the BodoniH word pops in (scale 1.35 to 1, back.out 1.6, 0.32 s). The phrase cuts to the next one, or blurs out in 0.14 s when there is a gap.
- No Public Sans, no rail, no matte (front only).

## v1/v2 history (danmejia3d measurements)

Measured from @danmejia3d reels in `creator-teardowns/danmejia3d/video/` (720x1280 sources, 30 fps).
Pixel numbers are converted to % of frame height (H) and to px at 1080x1920. Frames were pulled with
ffmpeg (1 fps sheets for the whole reel, 10 fps over 2.4 s windows for motion) and pixels sampled with PIL.
Implementation: `library/dan-text/` (template.html holds every number below). Fonts: `library/fonts/`.

## Two text families (correction to the earlier notes)

1. **Sit-down monk reels** (DZBzfjLRdhD, DZH6BcTxOP-, DbYNqWeJ2ls, Dcip2UJxHZO, DdEFVxEIq5p): continuous
   small subtitle rail (A) all the time, plus a big punch (B or D) about every 6-10 s.
2. **Talk-to-camera / vlog reels** (DZMvoxPhJP2, DY-NrEgheEl): no rail; every word appears one at a time
   mid-frame in the B sans (small, about 3.6% H), with the yellow serif accent (C) about every 6-8 s and a
   giant D word behind the subject once or twice.
3. DZw9gLyhJD0 (handheld, two monks) uses neither: plain bold sans sentence captions mid-frame. Outlier.

The template implements family 1 (it fits our talking-head edits); family 2 is B+C with A switched off.

## Tier A: subtitle rail
- Font: humanist italic sans, regular weight. Closest free: **Fira Sans Italic 400** (it is NOT a serif;
  earlier note was wrong). Evidence: DZBzfjLRdhD 1.0 s ("my goal in life because I've been asking"):
  single-storey italic g, cursive f, open a — Fira Sans Italic matches letter for letter
  (`library/fonts/font-comparison.png`, last two rows).
- Size: cap height about 15 px of 1280 -> font about 1.9% H = **37 px @1920**. Line pitch 2.3% H.
- Colour: warm white **#FFFBEA**; soft dark shadow (0 2px 6px, 75% black). No stroke, no box.
- Position (Dan): centred, 2 lines, block centre **79.5% down**. Template v2 uses 2.6% H (50 px), weight 500 (Fira Sans Medium Italic), 72% down, shadow 0 2px 6px .85 + 0 0 2px .9, for phone legibility over robe/wall (DZBzfjLRdhD rows 1000-1040/1280; DZH6BcTxOP- 0-3 s same).
- Max: about 9 words / 44 characters per card, 2 lines; lower case as spoken (I capitalised).
- Motion: none. Cards hard-cut on the first word of the next phrase (DZBzfjLRdhD 0-3 s, 10 fps).
- Rule: runs under every word except while a B or C block is on screen (DZBzfjLRdhD 3.0-4.6 s the rail is off
  during "WHAT IS MY GOAL IN LIFE?"). It stays on during a D slam (11.5 s "SUFFERING" over the rail).

## Tier B: punch phrase
- Font: neo-grotesk bold with letters touching. Closest free: **Inter Tight 700, tracking -0.075em**
  (comparison row 2: matches "WHAT IS MY / GOAL IN LIFE?" width and joins; Helvetica Neue Bold is the source look).
- Size: cap height 46 px of 1280 = 3.6% H -> font **5.0% H = 96 px @1920**; line height 1.08
  (DZBzfjLRdhD 3.5 s, white rows 759-804 and 835-879).
- Colour: white #FFFFFF; key word yellow **#FCFC00** (sampled mode (252,252,0) in 1,700 px, DZBzfjLRdhD 3.5 s).
- Shadow: hard-ish drop to lower right, about 0.3% H offset, small blur, 55% black. No stroke.
- Position: centred, 2 lines, centre **64% down** (DZBzfjLRdhD 3.5 s: 62-69%; 5.5 s "my goal in life is to / enjoy existence" 64-69%).
  Earlier "40-45%" note was wrong for these reels.
- Case: ALL CAPS when the phrase is a question or the hook (WHAT IS MY GOAL IN LIFE?), else lower case as spoken
  ("my goal in life is to enjoy existence", 5.5 s).
- Max: 6 words, exactly one yellow word (the noun/verb that carries the idea: GOAL, enjoy, others, distract).
- Motion (10 fps, DZBzfjLRdhD 2.0-4.4 s): whole block blurs in from about 14 px blur + fade + slight scale-down
  in 0.2 s (2 frames), holds rock still, exits by blur + fade 0.2 s. In family 2 the same blur-in runs per word
  on the word's start time (DZMvoxPhJP2 2.2-4.6 s). Template: per-word blur-in at word start minus 0.04 s,
  `power2.out` 0.2 s; group blur-out `power2.in` 0.18 s.
- Hold: last word end + 0.6 s, minimum 1.4 s on screen.
- Density: one B every 8-12 s; the first one is the hook inside the first 4 s (DZBzfjLRdhD 3 s, 5 s, 22 s).

## Tier C: yellow serif accent
- Font: fat high-contrast italic serif with ball terminals (Cooper/Windsor-like display). Closest free:
  **Playfair Display Black Italic (900)** with a 3 px same-colour stroke to fatten it (comparison row 4;
  Bodoni Moda is too thin in the hairlines, DM Serif Display too light). Still narrower and less round than Dan's.
- Size: "Gratitude" ascender-to-baseline 77 px of 1280 -> font about **6.7% H = 128 px @1920** (DZMvoxPhJP2 3.3 s).
- Colour **#FCFC00**, dark drop shadow to the lower right (about 0.35% H), no stroke.
- Position: centre **57-60% down**, with a small white Inter Tight lead-in line (2-3 words, about 3.3% H)
  sitting on top of it, touching ("attitude ... of / Gratitude", "Connect with the attitude of / Gratitude",
  "Once you understand / Anicca", "It's a / Beautiful / Day").
- Word: Title-case single concept word, the clip's key idea, said more than once (Gratitude, Meditation,
  Anicca, Rumination, Commentary, Raining, Beautiful).
- Motion: blur-in 0.2 s with slight scale settle; holds 1-1.6 s; blur/smear-out 0.2-0.3 s (DZMvoxPhJP2 3.0-4.0 s).
- Density: family 2 about 1 per 6-8 s; family 1 at most 1-2 per reel (DbYNqWeJ2ls 31-34 s "Rumination",
  "Commentary"). Template: one per clip, on the most repeated content word, first use after 4 s.

## Tier D: single-word slam
- Font: Inter Tight 800 caps, tracking -0.07em (SUFFERING), white, soft drop shadow. Red #E5322D variant exists
  (MEN / WOMEN contrast pairs) - set `"red": true` in the tier plan.
- In front of subject: cap height 71 px of 1280 = 5.5% H -> font **7.6% H = 146 px**, centre **59% down**
  (DZBzfjLRdhD 11.5 s). Motion (10 fps, 9.6-12.0 s): blur 14 px -> 0 in 0.2 s with scale 1.15 -> 1, hold about 1.2 s.
- Behind subject: bigger and higher, at head height **about 30% down**, font about **9% H = 176 px**, with a faint
  white glow (Dcip2UJxHZO 10-12 s "FREE", 20-21 s "MEDITATION"; DY-NrEgheEl 30-32 s "ANICCA", DZBzfjLRdhD 3 s
  "WHAT IS MY GOAL" is partly behind the shoulder). The person matte covers the letters.
- Word: one content word that ends a sentence or is stressed (SUFFERING, FREE, MEDITATION, ANICCA, DON'T, THERE).
- Density: 1-3 per reel, never closer than about 3.5 s to another B/C/D (DZBzfjLRdhD: 3 s, 5 s, 11 s). The rail keeps running under it.
- Compositing order for behind: base -> D text -> matted person (only inside the D window) -> A/B/C.

## Tier E (seen, not built): top summary block
Dcip2UJxHZO 7-10 s and 22-27 s: yellow all-caps tight sans block, 3 lines, at 2-5% down ("IF YOU UNDERSTAND THESE
CONCEPTS ABOUT TRAINING YOUR MIND"). Also white two-line version with a yellow word (DZBzfjLRdhD 22 s).
About once per long reel; left out of the template.

## Promotion rules (template `make.cjs` auto plan)
1. Yellow word in B: a word with `emph` in plan.json captions if present, else the longest content word.
2. C: most repeated content word (emph counts extra), first use after 4 s, with up to 3 lead-in words.
3. D: up to round(duration/9) (1-3) content words that are emph or end a sentence / precede a pause > 0.3 s,
   >= 3.5 s from other blocks and not in the last 1.2 s. Marked `behind: true`.
4. B: a sentence opening at about 0 s, then every 10 s, max 5 words, not within 1.2 s of another block.
5. A: every other word, 9 words / 44 chars max, breaks at . ? ! or a 0.5 s gap.
Hand-edit `<edit>/dan-text/tierplan.json` (spans: tier, from, to word indexes, yellow, upper, behind, red)
then `build.sh <edit> --keep-plan`.

## v2 density (coordinator spec, applied in make.cjs)
Hook B always starts inside the first 3 s (caps only if it ends in "?"); then B every 5-7 s (target 6), C every 12-15 s (13.5),
D every 10-12 s (11), alternating behind/front (route pieces: DAN_D_FRONT=1, front only). Block windows never overlap (0.15 s gap).
B fallback when no clean clause: a 2-4 word phrase ending on a strong content word.

## B-roll rounded card (measured 2026-10-29 from UPZy2sPH9Vo, rdf3hUbbP34, E7I6UW60bUs, KMyjJ3U1D-Y, R_RBfU9hQWg)

- **Card:** about 96% of the frame width (x 2%, 1-2% side margin), top edge 19-23% down, height 52-62% of the frame, corner radius 40-55 px at 1080 wide (use 48 px). The background is pure black.
- **Full-screen or card:** if the B-roll subject survives a 9:16 crop, play it full-screen; if a 16:9 shot would lose its subject, use the card. Emotional moments lean full-screen; punchy, concrete moments lean card.

## Dynamic text system v0 (study of @robthebank and @consciously_ash, 2026-11-02; reels in library/study_creators/, study only)
Measured on 12 Rob reels and 5 Ash reels (1080x1920, all mastered at about -14 LUFS; cuts per reel 0-32, typically one B-roll cut every 3-6 s, up to 1 per 1.7 s on his fastest reel).

**Rob the Bank**
- Word-by-word captions: one to three words on screen at a time, centred, at about 40-50 % of frame height (over the action, not at the bottom).
- Hierarchy inside a caption: small connector words (the, only, who see, as a, and that) at about 34 px; the key word at about 3x size (about 100-110 px). Small words sit above the key word, which pops in below them. Words change on the spoken beat.
- Key-word entrance (30 fps): arrives blurred and grey for about 4 frames, sharpens and scales up with a slight overshoot while rising a few pixels, settles in about 0.25 s; the small words above it shift up to make room. Exit is a hard replace on the next word.
- Typeface: tight bold grotesque (Helvetica-like), tracking about -0.04 em, white, no outline, soft shadow only.
- Emphasis word: red or yellow italic serif/script (Bodoni-like) for a single word per sentence ("creating", "painters").
- A separate headline (white, 2 lines, top 5-8 %) for news-style explainers; poster-tile collages for B-roll.
- Full-screen cinematic B-roll under almost every line, graded dark/contrasty; sharp scale-ins on cuts.

**Consciously Ash**
- A small centred year/stat label ("2023", "2024") at about 80-88 % height, light weight, constant while shots change; B-roll cuts every 0.5-1 s on beat, colour grade shifts (B&W, saturated blue/red) to mark time and mood.

**Merged house style (to build, our fonts)**
1. Key-word hierarchy: small YU-Helvetica Bold connector words (34 px) + key word at about 100 px with blur-grey-to-sharp pop, rise, 0.25 s settle; one BodoniH Bold Italic yellow word per sentence as the emphasis; tracking -0.04 em.
2. Placement: centre, 40-48 % height, above his chest, never over the face; headline top 6-8 %.
3. Used for: the long-form intro montage, up to 5 key moments per long-form, and non-monk Shorts. Monk Shorts keep the Public Sans rail.
4. Label style (Ash): small centred stat/date label for time or number points.
5. Sound: mix at about -14 LUFS final; sound design study (music beds, SFX hits on key-word pops) still to be measured.

## Study addendum: Consciously Ash's dynamic reel (DewXS-qM4WA, 54 s) - the text-motion reference (additive; Dan's own references stay the main target)
Most of Ash's reels have plain boxed subtitles (not useful). This one is his dynamic-graphics style:
- **Caption band:** chest height, about 63-70 % of the frame, left-of-centre, two small lines. Base words small light sans (about 30 px, white).
- **Role-based typeface switching inside one phrase** (the key idea): small sans for connectors; bold sans for the key verb ("calls me out"); light serif italic for secondary words ("of my own", "for everyone", "like you"); gold/lime serif italic or heavy condensed caps for the punch word ("exactly", "AGENT", "EVERYONE", "TEXT", "TELEGRAM", "BRINGING OUT"); a lime highlight pill behind a noun ("APP"); a graffiti-script red for profanity. Words arrive on the spoken beat and leave as a grey ghost fade/blur; punch words appear 2-3x bigger below the line.
- **Top band motion graphics** (small, top-left or top, never on the face), each tied to the idea being said: live waveform with a "MATCH 31% -> 99%" counter, a gauge that swings to "DETECTED", a "NEW LAUNCH" pill, an app icon with a notification badge, a phone mock with chat bubbles typing in, an "ACCESS: EVERYONE" grid of people icons filling up, a face-scan reticle with a scan line ("CLONING"), a "v1.0 BETA" pill. They pop in with a spring, run their small animation, and fade out as the sentence ends.
- **Palette:** black UI cards + lime (#D7F23A) + white, red only for profanity. (We keep Dan's palette: warm yellow #F5F500/#FCFC00, white, saffron accents.)
- Speaker stays centred and large; graphics never cover the face except the scan HUD on purpose.

**Our adaptation (draft)**
1. Role-based mix in Dan's fonts: YU-Helvetica Bold for key verbs and punch words (caps on punch words), Bodoni italic for secondary words, BodoniH Bold Italic yellow for the single emphasis word, tracking -0.04 em.
2. Caption band at 62-70 % height for non-monk Shorts and montage; punch word 2-3x size below the line, ghost fade-out.
3. Top-band mini motion graphics (counter, gauge, pill, phone/chat, icon grid) used only for the 3-5 most important ideas per piece, in warm yellow/white on dark cards.
4. Sound for each pop and graphic: still to measure.

## FINAL DIRECTION (Dan, 2026-11-02) - supersedes the scraping plan above
- **Stop scraping both creators.** Their other reels are not references. The ONLY outside references are the 3 reels Dan picked (kept in library/study_creators/shared/): instagram.com/p/DeOAoVSvEHf (16:9, Ash, sci-fi text motion), /p/DeuULylykfE and /p/DW1onTvBsBE (Rob the Bank, B-roll and "negative" font effect).
- **Main reference and consistency target = Dan's own latest Drive videos** (his fonts, colours, framing, captions, music). The outside ideas are used SPARINGLY, never as a new look. Their music is not wanted (different topics); SFX ideas are welcome.
- No test videos until Dan has credits again; only notes.

**Ideas taken, and what they look like (from the 3 reels)**
1. **"Negative" text (Rob):** text drawn with a difference/invert blend so letters flip dark where the footage is light and light where it is dark, and half-transparent "ghost" words fade through the picture; the text reads on any background and seems to show through to the other side. Build: duplicate caption layer with blend mode difference (HyperFrames/CSS mix-blend-mode: difference) or an inverted-luma ASS/ffmpeg overlay. Use once in a while on a key word (about 1-3 per piece), never on all captions.
2. **Role-based type (Rob + Ash):** small sans connectors; the key word 2-3x bigger bold; a serif italic word for emphasis (yellow "abandoned", "it's time", red "down"). In our fonts: YU-Helvetica Bold + Bodoni italic + BodoniH Bold Italic yellow.
3. **Sci-fi motion (Ash, DeOAoVSvEHf):** punch words slam in as heavy yellow caps (condensed look, tight tracking), sometimes on a black band cutting across the frame ("FACEBOOK" on a black strip), small words stacked above/below, right-aligned beside a left-framed subject (the same layout as Dan's long-form right-side key text); lines hand over to each other with a blur-out/blur-in or a short character rotate/scramble ("So I" spinning, "dISAPPOINTEd" mixed-case glitch); ghost fade-out grey. Our palette already has the same warm yellow.
4. **B-roll (Rob):** cinematic, relevant B-roll under the line, moving camera, subject kept centred; framing and text sit around the chest, never over the face.
5. **SFX:** short pop/whoosh/glitch hits under each text slam, kept low (see sound rules).

**Rules of use**
- Monk Shorts and the long-form body keep Dan's exact locked style. These ideas go only on: the long-form intro montage, up to 5 key moments per long-form, and non-monk Shorts.
- Always Dan's fonts, Dan's colours, Dan's framing; tracking -0.04 em.

## Additional rules (Dan, 2026-11-02)
- **Tight tracking on everything**, in Dan's videos and ours: character spacing -1 to -2 (letters nearly touching; about -0.04 em, e.g. -4 px at 100 px in libass, -0.04em in CSS). It reads more cinematic.
- **Cool soft shadow** under all dynamic text (a diffuse dark drop shadow, not a hard outline).
- **Cinematic sci-fi text in/out effects** are part of Dan's own look: keep and extend them (blur-in, slide, ghost fade, glitch/scramble, black-band slams), always with tight tracking and shadow.
- **3D premium icons/elements:** when a topic has a clear object (medicine -> a 3D pill flying in, phone, brain, clock, coins), pop in a premium 3D icon with an Apple/iPhone feel: glossy, soft studio lighting, real depth and reflections, subtle spring pop-in and gentle float, soft shadow, then out. NOT cartoonish, flat or generic clip-art. Use sparingly, only on key ideas. Sources: HyperFrames/Three.js renders, or generated 3D assets (Higgsfield/image generation) with transparent background.
- Outside references are ONLY the 3 shared reels in library/study_creators/shared/; the other downloaded reels were deleted.

## MEASURED civilian-Short caption spec (v3, from KITE / DA NANG / BOTTLE BEACH Shorts; supersedes earlier guesses)
- Captions run on every word, in 2-5 word units, one unit at a time; the unit holds until the next one starts (cut, no long fade).
- Line 1: YU-Helvetica Bold white, ~85 px at 1080 wide, tracking -0.066em, sentence case, soft dark shadow `0 3px 8px rgba(0,0,0,.55)`. Inline keyword may be yellow (#FCFC00) in the same font.
- Line 2 (emphasis): BodoniH Bold Italic yellow #FCFC00, ~120 px, tracking -0.09em (<=7 chars up to 140 px). If it would exceed ~920 px wide: light Bodoni Italic (Bodoni Moda wght 500) ~112 px, tracking -0.05em, shrunk to fit.
- Baseline pitch line1->line2 ~94 px (tight; lines almost touch). Block top-anchored, centred, ~62-70% of height (chest); moves down only to clear the chin.
- Entrance: white line blur(6px)+rise 14 px, 0.22 s. Emphasis line enters ~0.28 s from +38 px below, blur 22 px with yellow glow -> sharp. One signature entrance; SFX varied per word, quiet.
- Rules from Dan: text never covers the face; line spacing tight; sizes follow one scale; emphasis = BodoniH (short) or Bodoni Italic (long).
Generator: edits/claude-vid-5agg/make_dyn.py (units DSL "line1|emphasis", *inline yellow*).

## Text in/out transitions (from his THE 5 AGGREGATES I-V edits, 30 fps, 1080x1920) - v4
- White line IN: translucent grey box with 8 white corner ticks wipes L->R (0.27 s) while the text is revealed under it; box fades ~0.16 s later.
- Yellow Bodoni line IN: typed left->right (stepped, ~0.045 s/char, 0.3-0.6 s) with a thin white caret; hard dark-olive offset shadow `3px 4px 0 rgba(30,28,0,.82)`.
- Key lines OUT: yellow marker highlight (lime box + glow, text turns black) then fade. Default OUT: water-ripple warp (SVG feTurbulence+feDisplacementMap scale 0->90, blur 0->5, ~0.28 s) then fade.
- His AGG edits measure ~67 px / -0.10em white text; v4 uses 76 px (= v3 minus 10% as Dan asked).
Generator: edits/claude-vid-5agg/make_dyn.py. Downloaded refs: /tmp/newref/raw/AGG1-4.mov (+ more in Drive 1D3kov..., 1OeDnE... "3 CHANNELS OF THOUGHT").
