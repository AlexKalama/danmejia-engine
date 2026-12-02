# Dan Mejia house style: the whole system

This collects every style rule Dan has set from October to November 2026. Each rule comes from his own review notes. When something here conflicts with an older script, this file wins. Monk vs civilian is decided by outfit (the saffron robe).

## 1. Formats and structure

| Format | Order |
|---|---|
| **Long-form** (360 vlog, interview, monk talk), 16:9 | hook montage, about 10-13 s → welcome clip from DAN ESSENTIALS, muted, music only → title → body → THANKS FOR WATCHING 2, appended as is with a 0.3 s white flash in |
| **Shorts**, 9:16 | body + the Shorts outro `edits/book-doc/gfx/out/v_outro_a.mp4` (4.0 s, silent, plus its three soft SFX hits: whoosh 4 Low +0.05 s, HUD Screen - 01 +1.75 s, Flare two +2.55 s); SHORTS OUTRO FOOTAGE.mov is retired. No montage, no welcome clip. 60-90 s **including** the 4.0 s outro, so it can be promoted on Instagram. One complete thought, a strong hook, and curiosity toward @danfreemind |
| **Guided meditation** | its own recipe (memory `guided-meditation-format`): huge one-word negative Metropolis captions, about 70 % B-roll, pauses kept |

- **Music is never absent.** Long-form uses song 1 for the montage and welcome clip, then song 2 (or location beds) from the first body frame to the end, fading over the end screen in about 2 s. Shorts use one track from frame 0, easing out over the outro.
- The body must not start from nowhere: open on him introducing where he is or who is there.
  - Interview name tags: "Dan Mejia: host", "Luang Pi River: Teaching monk and meditation instructor".
  - Spellings: **iMonastery**, **Luang Pi River**. Lines thanking Luang Pi Duke are cut.
- **Content limits:**
  - Nothing about the MIT/AIT instructor training.
  - Every word on screen was said in that piece.
  - Licensed or own footage only.

## 2. Intro montage (long-form)

- **Lines:**
  - 2-3 lines, each a **short complete sentence** that sounds like an intro.
  - Never start mid-thought, with "because", or with "and".
  - Open with the most relatable or intriguing line, and don't give away the payoff.
  - Lines need not follow video order.
  - Check each line for mishearings: "from a nap" was really "from an app".
- **Picture:** real screen time on the people (Dan WIDE with a slow push, the speakers' close and two-shot from the 4K raw). A short literal insert is allowed.
- **Text:**
  - Every spoken word animated, centred lower-middle, never at the top.
  - YU-Helvetica Bold white lines, Bodoni-H Bold Italic yellow emphasis on its own line.
  - Tight tracking (-1 to -2, about -0.04 em) with a cool soft shadow and sci-fi in and out.
  - Words hold their final position while the line builds, so it never reflows.
- **Giant word:**
  - The punch word goes **behind** the speaker's head, in **Archivo Expanded Black** (wght 900, wdth 125, unstretched, -0.01 em).
  - Yellow #FFE300, ink texture, white-to-yellow wipe, glow and shine.
  - Two-word phrases over 9 characters are stacked. Keep it within about 1540 px on 4K long-form, or 780-960 px on vertical.
  - The cut-out is BiRefNet (key frames + optical flow + guided filter). Never colour-key near faces. Check that the word is legible and not hidden by the head.
- **Sound:**
  - A very short sunset flash plus one camera click between lines, and nothing else.
  - A flare riser that peaks exactly on the cut into the welcome clip.
  - No SFX over the welcome clip.
  - Each line is levelled on its own so all of them sit within about 1.5 dB.

## 3. Framing

| Footage | Rule |
|---|---|
| **360 vlog** | Dan always centred. **Level full-body** (stereographic, flat horizon, verticals upright) for 70-80 % of his time, WIDE 112° for variety, MEDIUM 98° rare, never CLOSE. In a conversation, no close singles (Dan, Temple r6: "feels low quality"); a zoom is the two-shot a little tighter (stereo hu 2.2), and no face is ever half out at the edge (run a face-at-edge scan). Dark interiors are lifted so they can be seen. Every splice changes size. Slow pushes on long takes. Smooth fast turns with a directional blur, never ghost copies. Opener centred from frame one. Hard cuts to real views ("rather a hard cut than long pans"). A look away from him is one held, composed shot, locked on its subject, with no cuts |
| **Locked interview (long-form)** | Centred two-shot anchored to the bottom of the frame. Zoom ladder 1.08 / 1.12 / 1.25 / 1.35 / 1.5. Jump cuts on editorial splices. A slow push on about 1 shot in 10. Every zoom has a reason |
| **Night/monk Shorts** | One fixed scale per camera. Holds of 3-6 s. Voice splices are same-framing jump cuts. No punch-ins or zoom ladder. Close camera: face width 0.38-0.41, face centre y 0.36. Wide camera: face width 0.22-0.26 |
| **Interview Shorts** | Only the person talking is on screen, the whole time they talk; never cut to the silent listener (Dan 2026-12-01). Reactions appear only inside the rounded square two-shot card (1036x998 at 22,412, radius 48, same size and place every time). Switch speakers only in a real pause or on an existing join |
| **All** | The subject sits 45-55 % across. Never skewed or distorted, never cropped out, faces never covered by text or graphics |

## 4. Captions

- **Long-form (every kind):** Public Sans Italic, about 47 px in 1080 space, pure white #FFFFFF, yellow occasionally on important words, soft black outline / very soft shadow (Dan 2026-12-02), on every spoken word, as phrases, bottom centre, no box, no hard shadow.
- **Monk Shorts:** Public Sans Italic 64 (56 read too small, 2026-11-29), pure white with occasional yellow key words, soft black outline / very soft shadow (2026-12-02), lines up to about 730 px.
  - At most one caps opening hook and 1-2 giant words.
  - The opening question is print style: Bodoni-H set-up line plus one giant Archivo word. Shorts: 2.8 s, then a clean cut into the answer (Dan 2026-12-02; the old 6-7 s hold is retired).
- **Civilian Shorts:** dynamic text on every word.
  - White YU-Helvetica about 85 px at -0.066 em.
  - Yellow Bodoni-H Bold Italic about 120 px at -0.09 em on a second line.
  - Line pitch about 94 px, chest height, blur and glow rise entrance.
  - Alternate with Bodoni 72 Book Italic, 124 px, soft shadow. No glitch entrances.
- **Civilian Shorts, Dan's notes 2026-11-18:**
  - Never synthetic-bold the YU-Helvetica Bold cut (ASS Bold=0), and set tracking to -7 px at 85.
  - ~~Rotate premium in/out effects: sci-fi scan box with corner ticks, blur-zoom, yellow frame, typed Bodoni with a caret, marker sweep, blur dissolve.~~ **Superseded 2026-11-28 (captions premium v5):** no scan boxes, corner ticks, marker sweeps or glitch on captions ("cartoony"); each word blurs in on its own spoken onset, the line breathes 2 %, key phrases settle from 112 %, the phrase blurs out. See `house-style.md` §Text.
  - Implementation: `shorts/sb.py` in the Shanghai work folder.
- **Civilian Shorts, re-measured 2026-11-18 (supersedes the sizes above):**
  - YU-Helvetica 106 px, ScaleX 92, spacing -14, word gaps 62 %, Bold off.
  - BodoniH 150 px.
  - Lines nearly touch; ONE fixed position (white top y 1185, yellow y 1272).
  - Every word reveals on its own spoken time; the line is laid out at once, like Dan's.
  - Times come from transcribing the Short's own cut voice.
  - Never move units to dodge the face; frame the face high instead.
- **Vertical from 360 (Dan 2026-11-18):**
  - Full body about 75 % of his on-camera time; the stick at the bottom is accepted. The rest is head-to-waist.
  - Under graphics or the giant word: full body smaller, with sky above.
  - Captions and graphics are face-checked (YuNet) and never sit on his face.
  - Every Short ends on a complete thought: a takeaway or closing line, suspense allowed, never hanging.
- **Guided meditation:** one word at a time, Metropolis Extra Bold, a difference ("negative") blend, one size for the whole video. Watch mid-grey shots, where the negative vanishes.
- **Caption checks:**
  - One Whisper pass is not enough. It drops "you know", "yeah" and "like", invents doubled words and mishears names.
  - Re-transcribe the finished voice, compare, and vote disputed words with several models on short clips.
  - Give Dan a table of anything still disputed.
- **Digits** in lists use Metropolis ExtraBold. Condensed Bodoni digits are unreadable.

## 5. Motion graphics

- **360 vlogs:**
  - Black and yellow **animated explainers**: yellow #FFE300, white and near-black on print textures, thin yellow rules, kinetic sci-fi text.
  - **Premium line icons that move** (Apple feel, never cartoony).
  - Phone mock-ups that play real steps.
  - Location stamps act as chapter markers.
  - Placement: the side thirds or the top band, never over Dan.
  - Timing: start after the spoken idea completes; elements land one by one on the words.
- **Interview long-form (print style):**
  - Giant word behind cut-out speakers, silhouettes on textured yellow with a drawn curve, words on arcs, printed lists with halftone images, paper cards and calendar flips, wave and timeline diagrams.
  - About 20-25 beats.
  - Dim, set-up line and punch word land within 0.3 s on the spoken word.
- **Never:**
  - frosted glass cards or one template reused everywhere ("plain");
  - skewed yellow sticker chips ("not professional");
  - filler graphics, where a plain shot or literal B-roll is better;
  - long explainer cards;
  - glitch entrances.
- **Reference vocabulary:** `MOTION GRAPHICS REFERENCES/` ref1-6. The palette is ours (yellow, white, black), not theirs.
- **CTA / subscribe:**
  - It is a real motion graphic: avatar, subscribe click to Subscribed with a bell, like and share chips, timed to his words.
  - The whole stack sits above the heads, on the same textures.
  - When he says "YouTube channel" in a Short, the print subscribe card plays on his chest.

## 6. B-roll and cutaways

- Choose by the **meaning of the whole passage**, as a literal positive image. "Healthy" is a happy, active person jogging, not a closed-eye close-up.
  - Test: would a viewer with the sound off get the line from this picture?
- **Sources:**
  - **360 vlogs:** turn the camera to the real place. Never stock of a place he is in. Concept stock only when it can't be mistaken for his location.
  - Dan's own B-roll (`DAN BROLL (Drive)`) for personal moments and to cover unreadable dark footage. Use the steadiest window, keep him centred, and use it sparingly.
  - Movie and anime clips are part of his style: short and sparing.
- **Quality:** cinematic, 4K, slow moves. Hold long enough to read; the first one runs about 5-6 s. No near-static clips, which read as a frozen screen.
- **Frame rate:** convert stock at 24/25 fps with the `framerate` blend, never `fps=30`.
- **Shorts B-roll:** full-screen 9:16 when the subject fits a vertical crop, otherwise the huge rounded card on black.

## 7. Sound

- **Voice:**
  - Close, clean, never over-processed. RNNoise, afftdn, de-ess and close-mic EQ.
  - Dereverb by place, with dry signal blended back. Light or none in vehicles ("eaten up").
  - Levelled phrase by phrase, with gentle compression.
  - Joins: 30 ms equal-power crossfades in real silence. A bed enters in a pause with about 0.4 s fade, never at full level on a first word.
- **Music:**
  - Dan's DAN SOUNDTRAX first, matched to the emotion: calm talk gets calm music.
  - Body beds must be drum-free; scan in 10 s windows.
  - Levels: long-form about 13 LU under the voice; Shorts about 7.5 dB under.
- **SFX:**
  - Dark and low: glitch, HUD, flare and dark risers, low whooshes, sub drops, reverse sweeps, soft impacts.
  - None of these: bells (outside a Short's outro), sparkles, pops, button chirps, or per-caption pops.
  - Every effect is tamed (`sfx_tame`: -5 dB, ≤ -16 dBFS peak, ≤ -25 dBFS RMS) and felt, never louder than the voice.
  - Amount: Shorts get 8-10, each well-timed and intentional on a deliberate moment, kept soft (Dan 2026-12-02; was 12-16), never the same one twice in a row. In the montage, any one effect is used 2-3 times at most.
  - Align each effect's loudest moment to its visual hit.
- **Loudness:**
  - Long-form about -15.8 to -18 LUFS, true peak ≤ -1 dBTP.
  - Shorts -15 LUFS, true peak ≤ -1.5 dBTP (current V3 builds).
  - Shorts encode: H.264 high@4.2, maxrate 10M, bufsize 6M (14M is retired), or players stall.

## 8. The edit

- **Never lose information.** Cut fillers, true repeats, restarts, false starts and stutters. Keep his reactions, CTAs, sign-offs and personal asides that carry meaning.
  - Remove a question when the answer moved on.
- **Cut on the waveform, not on Whisper times.**
  - No clipped endings, no leaked words, no audio played twice, no doubled words.
  - Where there is no clean silence, keep the filler: a natural "you know" beats a clipped word.
- **Pauses:** about 0.3 s at sentence ends, 0.16 s at commas, about 0.55 s at a speaker change, never over about 0.75 s.
  - Shorts trim anything over about 0.4 s.
  - Guided meditations keep the pauses.
- **Endings:** never end on a line that sounds cut off. Close on his own sign-off.
- **Re-ordered lines:** they must end on a finished thought. Rebuild the join from raw voice matched to its neighbour.

## 9. Process

- Send a plan and get agreement before executing big changes. Show a 60-90 s sample before a full render.
- "No video" or "I'm giving you information" means update the notes and memory only.
- Run the QA before every delivery (`workflow-360.md` §13), then deliver to `out/<date>/pending/`. Nothing is posted.
- Corrections become rules here, in memory and in the style bible the same day.

## 2026-11-24 house rules (Dan, Temple of Truth)
- **Subtitles:** Public Sans Italic, pure white #FFFFFF with yellow #FFE300 key words, every word. The cream #FFFBE6 / #FDF0CE versions are retired.
- **Graphics:** the book-doc episode 1 black/yellow HyperFrames kit (edits/book-doc/gfx: fonts, palette, icon motion) is the house style for every video. Premium, 3D-feeling depth and light, never cartoonish.
- **Health statements:** keep the speaker's words, add a small premium "Not medical advice" line in house style when a claim touches disease or treatment.
