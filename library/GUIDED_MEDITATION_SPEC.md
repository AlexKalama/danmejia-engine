# Dan Mejia guided-meditation format: measured spec

Read-only analysis of four reference cuts (all 1920x1080, 30 fps, HEVC/AAC), measured with ffmpeg (ebur128, silencedetect), frame differencing on 192x108 (10 fps), faster-whisper small.en word times, and viewed frames. Scratch (frames, npy, transcripts) lives in `library/reference_drive/guided/an/` (`an/s/` = arrays and transcripts, `an/f/` = contact sheets).

| Short name | File | Duration | Integrated loudness | True peak | Notes |
|---|---|---|---|---|---|
| MONK | GUIDED MEDITATION MONK LIFE.mp4 | 570.3 s | -18.5 LUFS (LRA 10.2) | +0.2 dBFS | 5-min, outdoor temple terrace, monk robe |
| SUB | 20 MIN GUIDED MEDITATION (sub).mp4 | 1203.7 s | -14.6 LUFS (LRA 19.8) | +0.6 dBFS | 20-min, stone wall, voice only, NO music |
| ROOT | 20 MIN GUIDED MEDITATION (root).mp4 | 1209.9 s | -13.1 LUFS (LRA 6.0) | +0.4 dBFS | download finished (1.72 GB). Same edit as SUB plus music (see below) |
| PHAN | GUIDED MEDITATION IN PHANGAN LATEST VERSION.mp4 | 1189.0 s | -23.2 LUFS (LRA 14.8) | -2.6 dBFS | NEWEST. Different look. Prefer it where it differs |

ROOT vs SUB: same shot order and same B-roll. Differences: ROOT has a continuous music bed (SUB has none); ROOT is framed about 10% wider (orange-robe area 0.107 vs 0.130 of the frame, so SUB is ~1.10x crop of ROOT); ROOT is 4.7 s longer in the first Dan stretch (SUB 49.1-200.2, ROOT 49.1-204.9) and has 0.6 s of black after the end card; ROOT lacks the "Breathe in / Hold / Breathe out" key text and the background desaturation that SUB has at 106-145 s. From 205 s on, ROOT time = SUB time + 4.7 s (+5.5 s near the end).

PHAN is a different format from the other three: Dan is mostly NOT on screen. See section 1 and the "PHAN" notes in each section. Where PHAN differs it is the target.

---

## 1. STRUCTURE (second marks)

### MONK (570.3 s)
- 0.0-8.2 s hook montage (Dan + two cloud B-roll, 3 key texts). VO lines pulled from later in the talk: "It can be a dark cloud... white cloud... one of the best things that I got from meditation".
- 8.2-12.7 brand card "DAN FREE MIND" (hard cut in and out, voice silent 8-12.4 s).
- 12.7-557.7 body. First body word 12.4 s ("Good morning"), Dan speaking to camera from 13 s.
- 551.3 and 557.4: two 0.3 s flash transitions, 557.7 end screen. End screen "THANKS FOR WATCHING" 557.7-570.3 (12.6 s). Audio keeps music and fades it out over the last ~3 s.
- Start: Dan on frame 0 with voice already running at 0.0 s. No black lead-in. Top-left COMMENT / top-right SUBSCRIBE overlay appears ONLY on the brand card (9-12.7 s).

### SUB (1203.7 s) and ROOT (+4.7 s from 49 s)
- 0-2.9 Dan hook line 1 ("So today I will be guiding you to the center of your body").
- 2.9-3.2 flash, 3.2-7.0 B-roll monk silhouette in window (line 2: "...an attitude of equanimity"), 7.0-7.3 flash, 7.3-11.9 Dan (line 3: "Everything is temporary, everything is impermanent"), 11.9-12.2 flash.
- 12.2-14.9 brand card (2.7 s, voice silent 12-17 s), 14.9-15.3 flash, 15-17 Dan walks into frame and sits (raw footage), first body line 17.2 s ("Another beautiful day to be hot in Bangkok").
- Body to 1190.9. 44.6-49.1 hoodie-woman B-roll with the same line "Guiding you to the center of Your Body" (welcome repeats the hook promise).
- Closing: 1171.3 flash (0.7 s white) into the teaser montage (1174-1183, rotating video cards "EXPECTATIONS RUIN YOUR HAPPINESS / YOU'RE NOT YOUR MIND"), then Dan goodbye 1183.1-1190.9 ("...subscribe, thanks"), 1190.9 flash, END SCREEN 1191.2-1203.7 (12.5 s). Audio is digital silence from 1190.95 to the end (12.8 s, silencedetect) in SUB; ROOT keeps music and ends on a hard cut.

### PHAN (1189.0 s)
- 0.0-5.8 hook on terrace (Dan seen from behind, golden tigers + back glow overlay, "Let's take a moment to spread Love & Kindness", "Repeat"), 5.8-8.0 Dan turned to camera ("Just like the Buddha said, come try for yourself"), 8.0-8.3 orange flash.
- 8.3-12.4 brand card (4.1 s), 12.4-13.0 flash. First body word 12.9 s ("Today is another beautiful day to meditate").
- 13.0-42.7 Dan on terrace, back view, one-word captions. 42.7 onward: B-roll almost continuously.
- Dan on camera again only at the end: 1139.3-1176.2 (outro "It's just amazing what you can do in 20 minutes...subscribe...I'll see you in the next one"), 1176.2 flash, END SCREEN 1176.5-1189.0 (12.5 s). Last voice word ends 1176.3 s; music is almost gone on the end screen (-45 to -50 dB).
- Share of runtime: Dan/terrace 152.9 s (12.9%), B-roll 1017 s (85.5%), brand card 4.1 s, flashes 2.4 s, end screen 12.5 s.

### End screen (all four, identical design)
12.5 s card: black background with animated dark-grey wave pattern; "THANKS FOR WATCHING" in white bold condensed italic, top-left, two lines; two rounded-rectangle white-outlined video slots on the right (x 56.8-93.8% of width; slot 1 y 11-46%, slot 2 y 54-89%, each about 710x376 px at 1080p); round avatar + red SUBSCRIBE pill with bell + "DAN FREE MIND" bottom-left. Entry is the flash: white, then a yellow-to-orange-to-red-to-black gradient sweep over about 0.5 s.

---

## 2. B-ROLL

Method: hard-cut detection (frame diff peaks) plus orange-robe/terrace classification, checked against contact sheets of every segment. Counts exclude hook, brand card, end screen. A "clip" is a segment between detected cuts, so two stock shots cut back-to-back may be counted as one (about +-3 in any count).

| | Clips | Total | Share of body | Mean / median / min / max length | Dan stretches between clips |
|---|---|---|---|---|---|
| MONK | 28 (+2 cloud hook clips, +1 scribble animation inside) | 265 s | 48.7% | 9.5 / 8.2 / 2.7 / 17.7 s | mean 8.9 s, max 35.5 s |
| SUB | 26 (24 body + 2 in end teaser) | 258 s | 21.9% | 9.9 / 9.1 / 2.4 / 20.7 s | mean 35 s, median 23 s, max 151 s |
| ROOT | 26 (same) | 258 s | 21.8% | same | max 155.8 s |
| PHAN | 43 | 1017 s | 87.4% of 13-1176 s | 23.7 / 22.5 / 7.1 / 44.5 s | Dan blocks mean 11.8 s |

Insertion lists (start(length in s)):
- MONK: 40.5(4.3) 51.9(2.7) 69.8(6.9) 94.1(8.4) 124.2(4.9) 154.9(5.9) 188.6(6.6) 230.7(7.9) 238.6(8.0) 252.2(15.1) 267.3(6.4) 281.5(13.0) 294.5(7.9) 302.4(12.9) 321.0(11.8) 332.8(13.5) 346.3(7.7) 361.1(5.3) 369.5(9.7) 379.2(8.3) 407.7(12.5) 420.2(17.2) 440.7(7.3) 448.0(6.3) 472.2(11.7) 483.9(14.1) 514.1(17.7) 535.2(11.4). Hook cloud clips about 1.0-4.0 and 4.0-5.1.
- SUB: 44.6(4.5) 200.2(8.2) 223.9(5.9) 229.8(10.1) 291.4(7.6) 371.6(5.9) 400.3(5.2) 405.5(15.6) 466.9(13.0) 515.9(5.2) 535.0(7.6) 591.0(9.7) 618.9(10.9) 659.2(12.6) 698.0(15.1) 717.7(12.6) 835.9(11.7) 916.4(8.5) 971.6(4.8) 988.6(20.7) 1017.5(18.8) 1053.7(15.0) 1089.9(12.2) 1124.1(7.8) + end teaser 1174.2(2.4) 1176.6(6.5). Hook B-roll 3.2-7.0. ROOT = same list, +4.7 s from 205 s.
- PHAN: 42.7(20.2) 62.9(14.4) 77.3(23.3) 100.6(16.9) 131.1(11.9) 143.0(13.8) 156.8(28.8) 185.6(12.5) 198.1(7.9) 206.0(34.9) 240.9(29.5) 270.4(27.1) 297.5(16.5) 314.0(10.9) 324.9(28.7) 357.7(15.1) 372.8(27.7) 400.5(32.7) 433.2(14.1) 450.8(29.3) 480.1(7.7) 487.8(22.7) 510.5(7.1) 532.9(15.0) 547.9(39.7) 587.6(31.1) 635.1(44.5) 679.6(22.1) 701.7(35.8) 737.5(34.3) 771.8(22.3) 807.8(20.8) 828.6(15.8) 844.4(25.2) 869.6(22.5) 892.1(32.7) 924.8(20.3) 945.1(22.2) 967.3(33.7) 1013.9(35.6) 1049.5(33.8) 1083.3(36.7) 1120.0(19.3). Dan terrace blocks: 13.0(29.7) 117.5(13.6) 353.6(4.1) 447.3(3.5) 517.9(15.0) 619.3(15.8) 794.1(13.7) 1001.0(3.5) 1004.8(9.1) 1139.3(5.8) 1145.1(31.1).

Footage kinds (what is on screen):
- Stock people meditating or breathing: woman in living room (blue hoodie, yellow top, black sports top), woman by lake, man on beach, old man in park, woman on deck, yoga on forest deck, hand-lotus close-ups, feet and hands on an acupressure mat, woman hands to chest, man with hands to chest, smiling faces, close-up faces with eyes closed.
- Nature and light: sunsets/sunrises (with silhouetted meditators), ocean waves, aerial island bays, fog valley, forest, clouds, Earth from space, stars/galaxy.
- Graphics/CGI: rotating brain mesh and glowing brain in x-ray body, neuron network, cyan energy body outline, blue-aura silhouette ("Samma Araham"), fire-sun silhouette, black-and-white scribble drawing (white screen, animated line tangle for "mental loops").
- MONK extra: dirty hands palms-up (41-44 s), crowd, dark smoke cloud, man praying hands, orange-robe hand close-up. SUB extra: monk silhouette in window, family silhouette at sunset, "By the power" sunset hooded figure.
- PHAN: CG sunset-over-sea loop (white sun, orange horizon band) at 42.7-62.9, otherwise stock people/nature/aerials; the terrace footage is a wide fish-eye shot with a white canopy and sea view.

Format facts:
- B-roll is always full-screen 16:9, no letterbox, no picture-in-picture, no split screen.
- It carries text: yes. MONK/SUB/ROOT: the same small cream body subtitle at the same position, plus the 2-line key-text cards and "Breathe in/out" on top. PHAN: one-word negative captions (section 3) and yellow key text.
- Transitions Dan <-> B-roll: hard cut at the frame (checked at 30 fps: one-frame change, no dissolve, no dip to black). The key text often appears on the very first frame of the new clip (blur-in over 2-3 frames). The only soft transitions are the "flash" (below) and in PHAN a dissolve between two terrace shots (about 24.8-25.4 s) and a 0.6-1 s dissolve of the tiger overlay.
- Flash transition (used 3-5x in hook/intro/outro, and in MONK mid-body at 146.0, 215.3, 281.2; PHAN at 8.0, 12.4, 517.8, 618.7, 1004.5, 1176.2; SUB/ROOT at 2.9, 7.0, 11.9, 14.9, 1131.9, 1171.3, 1190.9): about 0.3 s (9-10 frames) light-leak blow-out. 3-4 frames ramp the outgoing shot to a warm yellow/orange overexposure, 1-2 frames pure white at the cut, 4-5 frames burn-down into the incoming shot with the same warm tint. Not a dip to black. It frames the hook, brand card, end card and, in MONK, a few topic changes.
- Zoom / push-in: none added to B-roll (median zoom rate 0.45% per s, i.e. stock camera drift; a few stock shots drift up to 2-3% per s). Dan is locked off: SUB/ROOT zoom rate 0.05% per s, orange-area stable within +-3% inside every Dan stretch. MONK Dan is re-framed between shots (robe area 0.058 vs 0.088 of frame, about 1.0x vs 1.2x) with the change hidden behind a B-roll insertion, never an animated push. Only the MONK hook uses a fast zoom-through into the cloud (1-5 s).
- Overlay VFX in PHAN: golden glowing tigers walking onto Dan's back plus a glow emblem on his back (hook 0-6 s, 523-532 "chest is being expanded", 619-635 "present", 1009-1013), fading out over about 1 s.

---

## 3. CAPTIONS

### 3a. Body subtitle (MONK, SUB, ROOT, and PHAN's final on-camera outro)
- Font: italic humanist sans, consistent with Public Sans Italic (looks right at 1:1; not byte-verified).
- Colour: cream, median RGB (251, 239, 205) = about #FBEFCD, with a soft dark drop shadow (about 2 px down, blurred; exact values unsure).
- Size: MONK about 40 px (3.7% of frame height; 20.5 px per character), SUB/ROOT about 31 px (2.9%; 16 px per character), PHAN outro about 40 px.
- Position: horizontally centred (cx 50%). Vertical centre MONK 86.5% of height, SUB/ROOT 84% (text rows 893-919 px at 1080p), PHAN outro about 86%. Sits over Dan's lap/legs on Dan shots and at the same place on B-roll (it is not moved).
- Lines: one line, whole phrase at once (never word-by-word), 5-11 words (about 30-60 characters), width 32-68% of frame width, held about 2.5-4 s (spacing between phrase changes about 4 s in the stretches I timed; approximate). Entrance and exit: hard swap, no fade or motion visible at 0.1 s sampling (unsure whether a 1-2 frame fade exists).
- It stays on screen under the key text in SUB/ROOT (small line below the big text) but disappears when a MONK key text sits at its position ("Breathe out" frames at 234-266 s have no subtitle).
- No subtitle during silence; no subtitle on the hook, brand card, end screen.

### 3b. Key text ("title cards")
Two tiers.
1. Big word: heavy Bodoni-style italic (Bodoni 72 / Bodoni Moda Black Italic class). Colour yellow, measured RGB (253,254,0) in MONK/SUB, (247,252,0) in PHAN, i.e. about #FDFE00. Dark extruded drop shadow (solid, about 6 px right and down). Glyph height about 126-131 px = 11.7-12.1% of height, font size about 165-175 px (about 15-16% of height, estimate). Widths: "Breathe out" 55-57% of frame width, "Breathe in" 50%, "Hold" 24%. Centred at x 50%.
2. Lead-in line (optional): tight-tracked bold grotesque (Helvetica Neue Bold class; likely the "YU Helvetica" of the memory notes), white with dark shadow, about 4-5% of height, with emphasis words recoloured yellow ("Guiding you to the *center of*", "An *attitude* of", "Everything is", "Meditation refines the mind by teaching you to *observe thoughts*"). Sits above the big word.
- Position: two-line card: lead at about 65% of height, big word at about 79%. Single "Breathe in/out/Hold" card: yellow box 60.1-71.8% of height (centre 65.9%; MONK 67.2%), and on MONK the white secondary line "Slowly through the mouth" sits below it (about 80-86%) on the first one only (234 s). Side-text variant on B-roll: small 2-3 line white/yellow paragraph at the right (about 55-95% width) for definitions ("Sabai means being at ease, comfortable and relaxed", "Equanimity means staying calm and balanced", "Silence gives the mind space to heal", "Everything is temporary. Observe without judgment or commentary").
- Entrance: blur-in (ghost, text sharpens over 2-4 frames, a faint second line may ghost first); exit: blur-out/ghost over 2-4 frames. Hold: measured clusters MONK mean 2.3 s (0.5-4.1), SUB 3.5 s, PHAN 3.6 s (1.4-8.7); breath cards 2.7-4.0 s each.
- Count of yellow-text events (merged within 0.6 s): MONK 21, SUB 33, ROOT 30, PHAN 58.
- Typical SUB/ROOT vocabulary: hook words ("Guiding you", "Equanimity", "Temporary", "Impermanent"), section cards ("Your Body", "Gratitude", "Rest", "Mantra", "Body Scan", "Equanimity", "Samma Araham", "Love and Kindness"), loving-kindness lines ("May I be / Happy, Healthy, Wealthy, Peace" then "May they be ...", "May you be Well", "By the power of all Buddhas / Dhammas / Sanghas").
- MONK: "Dark Cloud", "White Cloud", "Best things", "Meditation", "Quick / 5-minute meditation", "An Attitude of Rest", "Breathe out" x4 + "Slowly through the mouth" (230-266 s), "Breathe in"/"Breathe out" x4 (369-385), "I am Healthy" (516-528).

Under every breath instruction?
- Not under every mention. Text appears on the explicit counted cues ("Breathe in / Hold / Breathe out", "Release"). Coverage by cue cluster (cue words in transcript): MONK 5 of 14 clusters, SUB 3 of 10 (the three 12-15 s cycles at 106-145 s: Breathe in / Hold / Breathe out, each cycle with the background desaturating, see 6), PHAN 23 of 30. PHAN's 12 breath cards in 44-111 s alone (Breathing in 44.5-48.3, Breathing out 49.1-53.1, ... Hold 78-81, And exhale 81-84, hold 104-107), then repeated at 160-180, 273-305, 496-516, 809-865.

### 3c. PHAN word-by-word NEGATIVE text (the huge one-word see-through look): YES, found only in PHAN
- One word at a time, every spoken word, appears on the word's onset and is replaced by the next (cadence 0.2-0.4 s per word in fast speech, up to about 1 s lingering on slow words). Entrance: about 3-frame blur-in; no exit animation. Nothing during silence.
- Look: heavy lowercase grotesque (Archivo Black / Helvetica Heavy class), tight tracking, about 125-130 px font (11-12% of height; "bringing" is 33.5% of frame width), centre x 50%, vertical centre about 41-42% of height (above the middle).
- Colour is the inverse of whatever is behind it: pure difference/negative blend with white. Measured at 149.9 s: background RGB (54,125,144) (teal sea), text RGB (207,130,110), and 255 minus background = (201,130,111). On blue sky the word is brown ("let's" 20 s); on orange sunset navy ("observe" 880.9, "tight," 690.7); on black-and-white footage plain white ("it" 322 s); on skin tones blue-grey. This is the "negative / see-through" caption.
- Not present in MONK, SUB or ROOT (their key text is opaque yellow/white).
- PHAN's second text type is the same yellow Bodoni "Breathe in / Breathe out / Hold / Release" card (60-72% height) plus a 2-line white/yellow lead-in only in the hook ("Let's take a moment to spread / Love & Kindness", "Just like the Buddha said / Come try for yourself") and a side paragraph at 484 s ("Samma Araham is a mantra that represents the path to enlightenment") and the closing blessing text block at 1129 s (6 lines, white with yellow emphasis).

---

## 4. PAUSES (silence handling)

Silences from word-time gaps (whisper) >= 4 s, cross-checked with audio level; silencedetect at -42 dB / 2.5 s found nothing in MONK, ROOT, PHAN (music bed) and one 12.8 s silence at the end of SUB.
- MONK: 13 gaps >= 4 s, 134 s in total; typical 5-8 s, max 29.5 s (407-437). On screen during them: B-roll 112 s, Dan 17 s. The long pauses are covered by B-roll (people breathing/ocean) with "Breathe..." text.
- SUB/ROOT: 32 gaps >= 4 s, 498 s total (about 41% of runtime). Typical 5-10 s; long ones 56 s (300-356), 74 s (778-852), 43 s (853-896), 33 s, 28 s, 26 s, 24 s. On screen: Dan with closed eyes 410 s, B-roll 76 s. So silences are kept long and the picture mostly stays on Dan (static, eyes closed), with B-roll or a mantra animation breaking it about every 20-35 s. Maximum silence kept: 74 s (SUB) / 62 s (ROOT, music continues).
- PHAN: 35 gaps >= 4 s, 461 s total. On screen: B-roll 426 s, Dan 18 s, brand card 4 s. Max 61 s (372-433 s), then 54, 41, 37, 36 s. Silence is filled with a slow B-roll clip (20-45 s long) and, where a breath is being held, yellow cards. No captions during silence.
- During silence audio: SUB = true quiet (noise floor about -43 dB RMS); ROOT/PHAN = music bed only.

---

## 5. AUDIO

| | Integrated | Voice-only portions | Gaps (music/ambience only) | Music |
|---|---|---|---|---|
| MONK | -18.5 LUFS | about -16.8 LUFS (100-140 s) | -25.5 LUFS (295-315 s) | yes: low drone, energy below 250 Hz, about 8-9 LU under voice; swells slightly in gaps |
| SUB | -14.6 LUFS | -11.9 LUFS (55-95 s) | -33.4 LUFS (300-356 s) = room tone, noise floor -43 dBFS RMS | none |
| ROOT | -13.1 LUFS | voice identical to SUB (xcorr gain 0.94-0.99) | -13.9 LUFS (305-360 s) | yes: continuous drone, dominant tone about 90 Hz, almost all energy 60-250 Hz, constant about -17.5 dBFS RMS (residual after subtracting SUB voice); about 2 LU under the voice-only loudness, with no ducking visible (residual stays flat under speech and in gaps) |
| PHAN | -23.2 LUFS | -17.8 LUFS (30-40 s), -16.1 (1140-1175) | -28.8 / -29.6 LUFS (380-430, 705-750 s) | yes: ambient pad, tonal 250-500 Hz (dominant 376 and 507 Hz), about 11-12 LU under voice, true peak -2.6 dBFS (quieter master than the others) |

- Fades: no fade-in on any (voice present at 0.0-0.04 s). MONK music fades out over the last ~3 s (-21 to -46 dB). ROOT runs full level to the final frame, no fade. SUB cuts to digital silence at 1190.95 on the flash into the end card. PHAN music is already almost gone (-45 to -50 dB) after the last voice word at 1176.3 and stays near silent through the 12.5 s end card.
- Voice is processed hot in SUB/ROOT (-12 LUFS speech, true peaks +0.4/+0.6 dBFS = slightly clipped); MONK -17, PHAN -17 (cleaner).
- SFX: I could not listen; from spectral bursts (>3 kHz, 20-45 dB above local level) in voice-free gaps there are whoosh/air-type sounds on the flash into the brand card (SUB 11.9 s +25 dB; PHAN 8.0 s +44 dB; MONK 8.2 s). The flash into the end screen carries one too (PHAN 1176.2 +65 dB, MONK 557.7 +47 dB, SUB 1190.9 +33 dB). Beyond those, no regular SFX per caption or per B-roll cut was found. Type/length of each sound: unsure.
- No bells or gongs identified by spectrum; PHAN's mid-band pad could contain bowls (unsure).

---

## 6. COLOUR / LOOK

- No letterbox bars, no vignette or film-grain overlay detected (edges not black; frame mean consistent with source footage). Grade: none obvious beyond natural saturated orange robe; subtle grade: unsure.
- Brand card (all four): dimmed video (about 55% darkened) of monks as background; "COMMENT" top-left and "SUBSCRIBE" top-right in small spaced caps (white, about 1.4% height, 6.5% margins, y about 12%); circular avatar (diameter about 28% of height, white ring) at y about 28%; "DAN FREE MIND" in Montserrat SemiBold white, cap height about 9.7% of height (font about 14%), y about 62%; "Welcome to my channel" Montserrat Light white at y about 80%; small URL at y about 91% (SUB shows www.depthme.com, MONK/PHAN www.depthme.app). The title resolves letter by letter with blur ("D   REE M" then "DAN FREE MIND"). The COMMENT/SUBSCRIBE overlay exists only on this card.
- SUB/ROOT breath sequence (106-145 s): the whole background (leaves, wall, floor) fades to monochrome while Dan's robe stays orange, during "Breathe in" and "Hold", then colour returns on "Breathe out" (saturation drops over about 1 s, holds about 5.5 s, returns over about 1 s). Three cycles: 108.6-114.3, 121.4-126.8, 136.4-142.1 s. In ROOT this effect is absent.
- Flash transitions are warm orange/yellow burn-outs (section 2). Hook montage in SUB uses the flashes to turn each line into a different shot; MONK uses a smoke-cloud zoom-through.
- PHAN terrace look: wide fish-eye, bright daylight; tiger overlay is golden with strong glow.

---

## 7. FIRST 60 SECONDS, second by second

Times are the second mark (frame at that instant). "T" = text. Captions are the small cream body subtitle unless said.

### MONK (0-60 s)
| s | Picture | Text |
|---|---|---|
| 0 | Dan wide on terrace, speaking | none |
| 1 | dark smoke cloud B-roll grows in at left | "It can be a" + yellow "Dark Cloud" |
| 2 | cloud fills frame, Dan at right edge | "It can be a" |
| 3 | Dan punched in huge and blurred, cloud behind | "Beautiful" |
| 4 | Dan left, bright cloud/sun rays | yellow "White Cloud" |
| 5 | white cloud full frame, cut to Dan at 5.1 | none |
| 6 | Dan wide | "One of the" |
| 7 | Dan | ghost yellow "Best things" |
| 8 | Dan, cut at 8.2 to brand card | "That I got from / Meditation" |
| 9 | brand card: avatar, COMMENT / SUBSCRIBE | "D   REE M", "Welcome to my channel" |
| 10 | brand card | "D  FREE MIND" |
| 11 | brand card | "DAN FREE MIND" |
| 12 | brand card, cut at 12.7 | same |
| 13 | Dan | caption "good morning" |
| 14 | Dan | none |
| 15-16 | Dan | caption "so today I just want to give you a quick five-minute meditation" |
| 17 | Dan | "Quick" (yellow) |
| 18 | Dan | "Quick / 5-minute meditation" |
| 19-23 | Dan | captions ("for those that don't have to meditate for 10 to 15 30 minutes") |
| 24-29 | Dan | "but remember the goal here is to become more conscious" / "the goal here is to train your mind" |
| 30-40 | Dan | captions: repetition, monastery, shower |
| 41-44 | hands-palms B-roll (cut 40.5 and 44.8) | "so for me not meditating is like I haven't take a shower" |
| 45-51 | Dan, tighter frame (about 1.2x) | "the same with the mind, the mind is stinky" |
| 52-54 | white screen, animated scribble tangle (cut 51.9, 54.6) | "these mental loops keep repeating" |
| 55-59 | Dan | "and you think this is important because it's familiar" |

### SUB (0-60 s) (ROOT identical to 49 s, wider crop, music on)
| s | Picture | Text |
|---|---|---|
| 0 | Dan seated, hands together | none |
| 1 | Dan | "Guiding you" (white lead, "Guiding" yellow) |
| 2 | Dan | "Guiding you to the *center of*" |
| 3 | 2.9-3.2 flash, then silhouette monk at window | blurred "The idea" |
| 4 | silhouette | "Is to have" |
| 5 | silhouette | fading "have" |
| 6 | silhouette | "An *attitude* of / Equanimity" (yellow) |
| 7 | 7.0-7.3 flash, Dan | blurred "Remember that" |
| 8 | Dan | "Everything is" |
| 9 | Dan | "Everything is / Temporary" |
| 10 | Dan | none |
| 11 | Dan | "Everything is / Impermanent" |
| 12 | 11.9-12.2 flash, brand card | "DAN FR E  ND" |
| 13-14 | brand card (COMMENT / SUBSCRIBE, avatar) | "DAN FREE MIND", "Welcome to my channel" |
| 15 | 14.9-15.3 yellow flash, robe fills frame | none |
| 16 | Dan sits down, robe sweeping | none |
| 17 | Dan adjusts robe, first body voice at 17.2 | none (caption starts 17.7) |
| 18-24 | Dan | "another beautiful day to be hot in Bangkok", "so today I'll be guiding you through a 10 minute meditation" |
| 25-32 | Dan | "...which I learned from the...", "and this is the way Buddhist monks meditate" |
| 33-44 | Dan | "so the way we use this meditation is to be calm / but to put all your attention in the center of your body" |
| 45 | hoodie woman B-roll (cut 44.6) | none |
| 46 | hoodie woman | "Guiding you" |
| 47-48 | hoodie woman | "Guiding you to the *center of* / Your Body" |
| 49 | cut back to Dan | caption "so first of all organize your body" |
| 50-52 | Dan | "make sure you're sitting in a comfortable position" |
| 53-55 | Dan | "that you can sustain at least for 10 minutes" |
| 56-58 | Dan | "make sure your back is straight" |
| 59-60 | Dan | "make sure you have an attitude of gratitude" (key text "An attitude of Gratitude" at 61-63) |

### PHAN (0-60 s)
| s | Picture | Text |
|---|---|---|
| 0 | terrace, Dan from behind, glow emblem on back | none |
| 1 | glow grows | none |
| 2 | golden tigers appear on his shoulders | white lead "Let's take a moment to spread" |
| 3 | tigers | + yellow "Love & Kindness" |
| 4 | tigers | yellow "Repeat" + ghost line |
| 5 | tigers walk out | none |
| 6 | Dan turned toward camera, reclining | "Just like the Buddha said" + ghost second line |
| 7 | Dan | "Just like the *Buddha* said / Come *try for yourself*" |
| 8 | 8.0-8.3 orange flash, brand card | none |
| 9 | brand card (two monks behind), avatar ring | "D   REE M" |
| 10 | brand card | "DAN FREE MIND" blurring in |
| 11-12 | brand card | "DAN FREE MIND", "Welcome to my channel", URL |
| 13 | 12.4-13.0 flash, terrace Dan seated reclining | negative word "so" |
| 14-17 | Dan | "is", "to", "meditate", "mind" |
| 18-23 | Dan | "here", "let's" (20) ... pauses |
| 24-25 | Dan, dissolve to back view (24.8-25.4) | "let's" |
| 26-29 | back view | "ready", "get", "comfortable" |
| 30-41 | back view | "try", "that", "for", "20", "minutes", "let's", "start", "breathing" (about 1 word per 1-2 s) |
| 42 | still terrace | "breathing" |
| 43-44 | cut (42.7) to CG sunset-sea B-roll | none |
| 45-48 | sunset sea | yellow "Breathe in" (44.5-48.3) |
| 49 | sunset sea | blurred yellow, then "Breathe out" |
| 50-53 | sunset sea | yellow "Breathe out" (49.1-53.1) |
| 54-55 | sunset sea | none |
| 56-59 | sunset sea | negative words "adjust", "body", "is", "position" (light blue-grey on dark water) |

---

## Rules to copy (numeric)

1. Open on voice at 0.0 s, no fade-in and no black lead-in; hook montage 8-12 s long (MONK 8.2, PHAN 8.0, SUB 12.2).
2. Hook = 2-3 VO lines pulled from later in the talk, each shown with its own key text; use 2.9-3.2 s style flash cuts between shots (SUB) or a cloud zoom-through (MONK).
3. Brand card after the hook: 2.7-4.5 s, dimmed monk video, "DAN FREE MIND" Montserrat SemiBold white (cap height about 9.7% of frame height, y 62%), avatar circle (28% of height, y 28%), "Welcome to my channel" Montserrat Light, COMMENT top-left and SUBSCRIBE top-right (y 12%, 6.5% margins), letter-by-letter blur reveal; voice silent for 4-5 s across it. This overlay only on the card.
4. First body voice about 12.4-17 s (MONK 12.4, PHAN 12.9, SUB 17.2); welcome clip is 2-3 sentences ("Good morning / another beautiful day...") then straight into setup.
5. Flash transition = 0.3 s (9-10 frames) warm blow-out: 3-4 frames up, 1-2 frames white, 4-5 down. Use it at hook cuts, into the brand card, out of the brand card, a few topic changes (MONK 3 times mid-body), and into the end screen. All other cuts are hard cuts (no dissolve, no dip).
6. B-roll is full-screen 16:9, no PiP, no zoom added. Clip length 5-20 s (SUB/MONK mean 9.5-10 s; PHAN mean 24 s, max 44 s).
7. Pick a B-roll rhythm: talky 5-min cuts about 49% B-roll share (28 clips, mean 9.5 s); 20-min cuts either about 22% B-roll (about 24 clips, long Dan stretches median 23 s, max 150 s, SUB) or the newest PHAN mode: 87% B-roll (about 43 clips of 7-45 s) with Dan only at the open, a few terrace beats, and the outro.
8. Keep Dan locked off: no animated zoom. Re-framing (1.0x vs 1.2x) is allowed only across a B-roll cut.
9. Body subtitle: Public Sans Italic, cream #FBEFCD, soft shadow, one line of 5-11 words, hard swap, 2.5-4 s each. Size about 40 px at 1080p in 5-min cuts (3.7% height, y centre 86.5%), about 31 px (2.9%, y 84%) in 20-min cuts. Same position on Dan and on B-roll.
10. No subtitle during silence, hook, brand card or end screen.
11. Key text card: big word in Bodoni-style heavy italic, yellow #FDFE00, solid dark extruded shadow, glyph height about 12% of frame height (font about 165-175 px), centred, box 60-72% of height for single words; two-line card = white tight bold-grotesque lead-in at 65% + yellow word at 79%. Emphasis words in the lead line recoloured yellow.
12. Key text enters and leaves with a 2-4 frame blur; hold 2.5-4 s (hook words 0.5-1 s); about 21-58 cards per video (MONK 21, SUB 33, PHAN 58).
13. Put the yellow "Breathe in / Hold / Breathe out / Release" card on every counted breath cue (PHAN 23 of 30 cue clusters), each card 2.7-4 s, 66% height.
14. In 20-min cuts, add a background-desaturation pulse during "Breathe in / Hold" (5.5 s hold, 1 s ramps, Dan's robe stays orange), colour back on "Breathe out"; repeat 3 cycles (SUB 108.6, 121.4, 136.4 s).
15. Newest PHAN caption mode: one word at a time, every word, heavy lowercase grotesque about 125-130 px (11-12% height), centre x 50%, y centre 41%, colour = inverse of the background (difference blend with white, e.g. (54,125,144) background gives (207,130,110) text), 3-frame blur-in, no exit; none during silence.
16. Silence is kept long (max 74 s SUB, 61 s PHAN). Fill it with Dan eyes closed (SUB, 410 of 498 silent seconds) or slow B-roll (PHAN, 426 of 461 s); break a Dan-only stretch with a B-roll clip or mantra animation every 20-35 s.
17. Mantra / affirmation beats ("Samma Araham", "May I be Happy/Healthy/Wealthy/Peace", "May they be...", "By the power of all Buddhas...") sit on cosmic/aura/sunset B-roll with the yellow Bodoni word and a white lead-in; a closing blessing block in PHAN is 6 white lines with yellow emphasis.
18. Mid-body definition cards on B-roll: 2-3 line white paragraph at right (55-95% width) with yellow key words ("Sabai means being at ease, comfortable and relaxed").
19. Audio: keep a continuous low music bed. MONK about 8-9 LU under voice, PHAN about 11-12 LU under voice (pad 250-500 Hz), ROOT drone about 90 Hz about 2 LU under. Prefer the PHAN/MONK ratio (10 LU) for new cuts; do not duck (bed is flat under speech).
20. Loudness target: PHAN -23 LUFS is the quietest (true peak -2.6); the others sit at -13 to -18.5 LUFS with +0.2 to +0.6 dBFS peaks (avoid clipping, keep peaks at or below -1 dBFS).
21. Music tail: fade out over the last ~3 s (MONK) or let it drop to near silence (-45 dB) under the end card (PHAN); never hard-cut full-level music.
22. Whoosh/air SFX only on the flash into the brand card and into the end screen (and MONK mid-body flashes); no SFX on captions or ordinary cuts.
23. End card: flash (0.3 s) into a 12.5 s "THANKS FOR WATCHING" card (white bold condensed italic top-left; two rounded video slots at x 56.8-93.8%, y 11-46% and 54-89%; avatar, red SUBSCRIBE pill, "DAN FREE MIND" bottom-left; black with moving grey waves); preceded by an on-camera goodbye ("subscribe...see you in the next one") and, in SUB, an 8-9 s teaser of other videos.
24. Total length for the 20-min cut about 1190 s of content + 12.5 s end card (1189-1210 s overall); 5-min cut 570 s.
25. Colour: no grade, no vignette, no letterbox, no grain; tiger/glow overlay and the warm flash are the only stylised looks.

Unsure / not verified: exact subtitle font identity (Public Sans Italic vs similar), exact drop-shadow offsets, subtitle 1-2 frame fade, SFX type, any subtle LUT, count of B-roll clips to +-3 (hard cuts between two stock shots inside one detected segment).
