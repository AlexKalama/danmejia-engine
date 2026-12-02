---
name: dan-house-style
description: Dan Mejia's complete, measured visual and sound house style in one place - every caption and text animation (monk, civilian, long-form, meditation, book-doc), the giant Archivo word, the question opener, the black/yellow HyperFrames motion-graphics kit (palette, fonts, icons, explainers, dividers, cards, CTA, Shorts outro), animation curves and timings, textures and overlays, B-roll choice and treatment, camera framing (360 and locked interviews), cutting rules, voice/music/SFX levels, structure per format, encode settings, the QA gate, delivery naming, and the dated list of everything Dan has banned. Read it before designing or reviewing ANY Dan, DepthMe-in-Dan-style or Creator OS video piece - captions, text motion, graphics, animations, B-roll, cards, transitions, music, SFX, framing - and whenever someone asks "what is our style", "what font / colour / size", "how do the captions animate", "which graphics do we use", "how is B-roll chosen", "what did Dan ban", or is handing the work to another editor or the Creator OS server, even if they don't name this skill. The format recipes (dan-masterpiece-edit, dan-shorts-chop, dan-cinematic-edit, dan-book-doc, dan-guided-meditation) say HOW to build; this skill says WHAT it must look and sound like.
---

# Dan Mejia house style (as of 2026-12-02)

Every rule here came from Dan correcting a cut on screen. Each number in `references/` is copied from the code that builds the approved finals, or from Dan's dated corrections in `library/lessons/`, and cited as `path:line`.

**Precedence when sources disagree:**
1. The newest dated rule in `library/lessons/` wins.
2. Then this skill.
3. Then the format skill.
4. Then code comments.

Approved finals per format are listed in `library/REFERENCES.md`. Compare against them before delivering.

| Read | When |
|---|---|
| `references/text.md` | Captions for every format, the giant word, the question opener, hook/montage text, dynamic and kinetic text, CTA/outro text. Fonts, px sizes, colours, shadows, positions, phrase rules, word timing, entrance and exit curves, the phrase syntax. |
| `references/graphics.md` | The HyperFrames kit: palette, fonts, icons, explainers, dividers, cards, location stamps, brand chips, overlays (grain, glow, vignette), textures, the animation vocabulary table (about 30 helpers with values and eases), timing, transitions, CTA, Shorts outro, welcome clip and end screen, and the render commands. |
| `references/broll-framing-sound-qa.md` | B-roll choice and treatment, 360 and interview framing, what may be cut and how joins are made, voice chain, music and SFX levels, loudness, structure and durations per format, encode table, the QA checklist, delivery and Drive naming. |

## The rules that matter most (summary; the details and sources are in references/)

**Look**
- **Palette:** yellow #FFE300, near-black #0B0B0B, white #FFFFFF, grey #8A8A84.
  - Civilian Bodoni lines and meditation cards use #FCFC00.
  - Never flat fills on graphics: everything has light, depth, grain and glow. It must look premium and 3D, never cartoonish.
- **Fonts:**
  - **Public Sans Italic:** subtitles.
  - **YU-Helvetica Bold** (never synthetic bold): civilian text.
  - **Bodoni-H Bold Italic and Bodoni 72 Book Italic:** kickers and key phrases.
  - **Metropolis ExtraBold:** digits, which must be clear sans; and meditation captions.
  - **Archivo Expanded Black** (wdth 125, wght 900): every giant word. Never stretched Bodoni.

**Subtitles: captions premium v5 (2026-11-28, all videos)**
- **Public Sans captions (every format, Dan 2026-12-02):** pure white #FFFFFF, yellow #FFE300 only occasionally on the important words, and a soft black outline / very soft shadow: a thin blurred dark edge that lifts the letters, never a hard stroke or heavy drop shadow.
- Civilian YU-Helvetica/Bodoni captions: no outline, only a soft blurred drop shadow. No box, glow or halo behind any caption.
- Phrases are set by meaning and never end on a dangling word. Each line stays under 690 px.
- The text says exactly the spoken words, on their spoken time, taken from this piece's own cut voice.
- Motion: a soft blur-in, the line breathes 2 %, key phrases settle from 112 %, and the phrase blurs out.
- No glitch, scan boxes, corner ticks or marker sweeps on captions.

**Captions by format**
- **Monk/interview Shorts:** Public Sans Italic 64 at (540, 1628), bottom-centred, white with occasional yellow, soft black outline / very soft shadow. The whole phrase appears on its first word.
- **Book-doc and long-form subtitles:** Public Sans Italic 47 (1080 space), same white / occasional yellow / soft outline look (book-doc's hard drop shadow is retired, 2026-12-02).
- **Civilian Shorts:** YU-Helvetica 88 (ScaleX 94, spacing -5), Bodoni-H 138 (ScaleY 112) or Bodoni 72 110, top at y 1215. Every word fades in on its own onset.
- **Guided meditations:** one huge lowercase "negative" Metropolis word at a time.

**9:16 safe box**
- Nothing above y 288 or right of x 888, because the TikTok/Reels/Shorts buttons sit there.
- Text centres on x 540 with 192 px side margins (2026-11-22).
- Graphics are laid out in x 64-888 and then rescaled to sit centred on x 540.

**Graphics**
- The book-doc ep 1 HyperFrames kit is the style for every video (`edits/book-doc/gfx/kit.py`, `gx8.py`; HyperFrames + GSAP 3.14.2).
- Line icons draw on inside glowing yellow rings.
- Each graphic explains an idea and starts on the spoken word, never on a black wait. It holds at least 4 s (full-frame doc graphics 7 s).
- At most 2 top key lines per Short.
- Black and yellow only: no glass cards, no skewed sticker chips, no stick figures.

**Cards**
- The B-roll card is 1036 px wide with a 48 px radius.
- The interview reaction card is a rounded square two-shot, 1036x998 at (22,412), r48, with the same size and place every time.

**Shorts outro**
- `edits/book-doc/gfx/out/v_outro_a.mp4`, 4.0 s (120 frames): "Watch the full episode on YouTube".
- Silent: its three soft hits are mixed in (whoosh 4 Low +0.05 s, HUD Screen - 01 +1.75 s, Flare two +2.55 s).
- The old 3.733 s `SHORTS OUTRO FOOTAGE.mov` is retired. Every Shorts builder in this repo was switched to `v_outro_a` on 2026-12-02; a server that still shows the old outro is running old code or its own copy (pull, re-sync).

**Framing**
- **360 vlogs:**
  - Dan centred, level full body 70-80 % of his time, flat horizon, 30 fps, never close.
  - Every splice changes size. Smooth turns with no ghosting.
  - Turn the 360 to show the real place instead of using stock.
- **360 conversations:** a held, centred two-shot. A zoom is just the two-shot tighter (hu 2.2). No close singles, and no half faces at the frame edge.
- **Interview Shorts (2026-12-01):**
  - Only the person talking is on screen, for as long as they talk.
  - Reactions appear only in the square card.
  - Speaker switches land in a real pause or on an existing join.
  - Each camera has one fixed scale.

**B-roll**
- Chosen for the meaning of the whole passage. Literal, positive images with the subject centred.
- Storyblocks 4K. Dan's own B-roll folder is used sparingly, for personal moments.
- Shorts get 1-2 cinematic clips of 3.5-5 s on their words. The first B-roll runs about 5-6 s so it reads, never a flash under 3 s. B-roll also covers rough jump cuts.
- Book docs get one unique clip per beat, landing about 1 s before its line.

**Cutting**
- Cut only real repeats, fillers, stutters, false starts and long silences. Never cut an important word.
- Every cut sits in real silence on the voice energy, snapped to the frame. Whisper times are 0.1-0.5 s off.
- A spoken slip is fixed by removing the passage in the audio, never by putting words in a new order and never with an on-screen correction.

**Sound**
- Cleaned close voice.
- One drum-free DAN SOUNDTRAX bed: Shorts about 7.5 dB under the voice, through the outro.
- **SFX (Dan 2026-12-02):** 8-10 per Short, soft and tamed, each well-timed on a deliberate moment (a cut, a graphic, a stressed word), never filler, never the same one twice in a row, no per-caption pops, and no SFX over the welcome clip.
- **Hook montage (Dan 2026-12-02):** a soft sunset flash plus a quiet camera click between lines, easy on the SFX (no extra whooshes), then the flare riser into the welcome clip.
- **Question opener (Shorts):** 2.8 s (kicker, yellow rule, giant Archivo question), then a clean cut into the answer.
- **Loudness:** Shorts -15 LUFS with true peak ≤ -1.5 dBTP. Long-form about -16 to -18 LUFS with true peak ≤ -1 dBTP.

**Structure**
- **Long-form:** hook montage (3 short complete sentences), then the muted welcome clip, then the body, then the CTA, then the end screen.
- **Shorts:** 60-90 s including the outro, no montage, one complete thought, hook first, ending on a takeaway.

**Encode**
- Shorts: H.264 high@4.2, crf 18, maxrate 10M, bufsize 6M, g 60, AAC 256k/48k. Higher levels stall phone and laptop players.

**QA**
- Run the whole gate in `references/broll-framing-sound-qa.md` before anything is sent:
  - frame and fps asserts;
  - black and freeze scan;
  - join audit by re-transcribing;
  - loudness and true peak;
  - level and 1-s bitrate peak;
  - contact sheets that you actually look at.
- Claude can't listen, so Dan judges the sound.

**Delivery**
- Finals go to `out/<date>/pending/<SET>/` and are never posted automatically.
- Each fix round goes to a new Drive subfolder `<SET> V<n>` as `<n> <Title> V<n>.mp4`.

## Decided by Dan on 2026-12-02 (these override anything older in references/)
1. **Montage transitions:** sunset flash + camera click, soft and easy on the SFX. The Temple r3 flare-streak + whoosh variant is retired; the flare riser into the welcome clip stays.
2. **SFX per Short:** 8-10 is right, as long as every one is well-timed, intentional and soft.
3. **Question opener in Shorts:** 2.8 s.
4. **All Public Sans captions** (Shorts, long-form, book-doc): white, yellow occasionally on important words, soft black outline / very soft shadow. This also settles the shadow-opacity question and moves book-doc subtitles off the hard drop shadow.

## Still open (sources disagree; ask Dan, don't guess)
1. **Corner ticks:** banned on captions (11-28) but part of the approved book-doc panels and dividers. Read so far as "captions only".
2. **Outro and brand chips:** still laid out on the old x 476 centre. Check the outro render centring.
3. **Meditation captions:** their own Metropolis "negative" system, outside v5.
4. **Long-form music level:** about 13 LU under the voice in the docs, 10.5 LU in the Shanghai code.
5. **Drum-free beds:** CHERUBIM, DARKEST HOUR and SKY DADDY are labelled "rhythmic" but were used as beds.

Each reference file ends with its full contradictions and gaps section.

## Keeping this true
- **When Dan corrects something:**
  1. Write the rule the same day to Claude memory and `library/lessons/<name>.md` (same file name).
  2. Update the matching line in `references/` here and in the format skill.
  3. Mark the old rule **superseded** with its date; don't delete it.
- **Then publish:** commit and push to `github.com/AlexKalama/danmejia-engine`, which Creator OS pulls (`deploy/CREATOR_OS_HANDOFF.md`).
- **Sync the VPS:** run `VPS=root@<ip> deploy/vps/sync_engine.sh`, which sends skills, lessons and memory.
- **Sync RunPod:** if any asset changed (fonts, textures, the graphics kit, music, SFX), run `deploy/runpod/upload_library.sh` to update the RunPod volume.
