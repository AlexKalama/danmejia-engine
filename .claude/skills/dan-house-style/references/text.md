# Dan Mejia house style: on-screen text and its animation

Handoff spec for Creator OS. It covers every piece of on-screen text, its look and how it moves. Every number comes from a file in the repo or from Dan's dated corrections, and each is cited as `path:line`.

- Repo paths are relative to the repo root (`danmejia-engine/`).
- `library/lessons/<file>` = Dan's dated corrections (one rule per file).
- When two sources disagree, the newest dated rule is given first and the older one is marked **superseded**.
- Written 2026-12-02.

**Reading the numbers**
- ASS colours are `&HAABBGGRR`. So `&H0000E3FF&` is **#FFE300** and `&H0000FCFC&` is **#FCFC00**.
- ASS alpha is transparency. Opacity = (255 - alpha) / 255, so `&H70&` is 56 %, `&H8C&` is 45 % and `&H6A&` is 58 %.
- Vertical (9:16) sizes are in a 1080x1920 frame. Long-form sizes are in a 1920x1080 frame, scaled up to 4K at compose.


> **Decided by Dan on 2026-12-02 (overrides this file where they differ):** hook montage = soft sunset flash + quiet camera click; 8-10 well-timed, intentional, soft SFX per Short; Shorts question opener 2.8 s; every Public Sans caption = white, occasional yellow on important words, soft black outline / very soft shadow (book-doc included). See SKILL.md.

## Contents
0. [Global rules (all text)](#0-global-rules-all-text)
1. [Monk captions (Public Sans, Shorts)](#1-monk-captions-public-sans-shorts)
2. [Civilian captions (YU-Helvetica + Bodoni-H, Shorts)](#2-civilian-captions-yu-helvetica--bodoni-h-shorts)
3. [Long-form captions](#3-long-form-captions)
4. [Meditation captions](#4-meditation-captions)
5. [Book-doc captions](#5-book-doc-captions)
6. [Giant word](#6-giant-word)
7. [Question opener](#7-question-opener)
8. [Hook montage text](#8-hook-montage-text)
9. [Dynamic / kinetic text](#9-dynamic--kinetic-text)
10. [Key lines on top](#10-key-lines-on-top)
11. [CTA / outro text](#11-cta--outro-text)
12. [Banned list](#12-banned-list)
13. [Contradictions and gaps](#13-contradictions-and-gaps)

---

## 0. Global rules (all text)

**Words**
- On-screen text is Dan's exact spoken words, landing on their spoken time. No invented hook lines and no paraphrase. Source: `library/lessons/onscreen-text-exact-words.md:8-13` (2026-11-22) and `library/lessons/faceless-doc-broll-rules.md:20`.
- Reword only where he misspoke (`library/lessons/faceless-doc-broll-rules.md:20`).
- A word never appears before it is said (`library/lessons/captions-premium-v5.md:14`, 2026-11-28).
- Caption units are sense units (`library/lessons/captions-sense-units.md:8-14`, 2026-11-22):
  - a clause or a whole quote;
  - never ending on a dangling connector;
  - never crossing a sentence end.

**Safe zone, vertical**
- Nothing above y 288 and nothing right of x 888 (`edits/temple-of-truth/work/shorts/tb.py:17-18`).
- Everything is truly centred on x 540, with an even 192 px margin each side (x 192-888) (`library/lessons/shorts-captions-centered-synced.md:15-17`, 2026-11-22).
- Captions are at most 690 px wide. A long line is split, never shrunk (same file, line 16).
- **Superseded:** a 760 px column centred on x 476, dated 2026-11-20 (`.claude/skills/dan-shorts-chop/references/spec.md:31`).

**Face and overlaps**
- Text never covers the face (`library/lessons/night-shorts-framing-measured.md:17`, 2026-11-12).
- On 360 footage, YuNet face boxes move any caption below the chin (`library/lessons/360-vlog-framing.md:66`).
- One text unit on screen at a time.
- No subtitles while a graphic or dynamic text is up (`library/lessons/held-framing-clean-switches.md:17`, 2026-11-25; `library/lessons/shorts-captions-centered-synced.md:11-12`).

**Fonts** (in `library/fonts/`; Dan's exact copies are in `library/fonts/dan-exact/`)

| Font | File |
|---|---|
| YU-Helvetica Bold | `YUHelveticaBold.ttf` |
| Bodoni-H Bold Italic | `BodoniHBoldItalic.ttf` |
| Bodoni 72 Book Italic | `Bodoni72BookItalic.ttf` |
| Public Sans Italic | `PublicSansItalic.otf` / `PublicSans-Italic.otf` |
| Archivo, variable (wght 900 / wdth 125) | `Archivo.ttf` |
| Metropolis ExtraBold and Medium | `Metropolis-ExtraBold.otf`, `Metropolis-Medium.otf` |

Which font family to use depends on the outfit (`library/lessons/caption-style-by-outfit.md:13-21`, 2026-10-18):
- Saffron robe share of 0.08 or more is monk footage: Public Sans.
- A share under 0.03 is civilian footage: YU-Helvetica + Bodoni-H.

**Palette**
- Yellow #FFE300 (`tools/cinematic/mg_build.py:7`, `edits/book-doc/gfx/kit.py:7`).
- White #FFFFFF.
- Near-black #0B0B0B or #0B0B0A.
- Grey #8A8A84 (`kit.py:7`).
- Civilian Bodoni yellow and meditation cards use #FCFC00 (see §2 and §4).

**Mirrored footage**
- When footage is mirrored, text, giant words, graphics and the outro are never flipped (`edits/expand-mind/HANDOFF.md:37-38`, 2026-12-01).

---

## 1. Monk captions (Public Sans, Shorts)
Current approved build: Luang Pi Peem V3, 2026-12-01, in `edits/expand-mind/build.py`, `caps()` (`:229-296`).

**Font and look**
- Public Sans Italic (`fonts/PublicSans-Italic.otf`), 64 px (`build.py:227`). Dan set 64 on 2026-11-29 because 56 read too small on a seated full-body frame.
- ASS style `C` (`build.py:291`):
  - white `&H00FFFFFF`, Bold 0, Italic -1;
  - ScaleX 100, ScaleY 100, Spacing 0;
  - Outline 0, Shadow 0;
  - Alignment 2, margins 192 / 192 / 292.
- Key words are yellow #FFE300 (`\1c&H0000E3FF&`, `build.py:277`).
- No outline. The shadow is a separate black copy of the line (`build.py:283`):
  - style `S`, 6 px lower, `\blur11`;
  - fades to alpha `&H70&` (56 % opacity) with the words (`build.py:280`).
- Line width is at most 690 px (`build.py:200`). The wrap is width-based, and two lines always get the most balanced split (`build.py:203-218`).
- More than 2 lines fails the build: split the phrase (`build.py:272`).
- Line spacing is the libass default; no override.

**Placement**
- `\an2\pos(540,1628)`: bottom-centre, with the bottom line 292 px above the frame bottom (`build.py:284`). The shadow sits at (540, 1634) (`build.py:283`).
- One fixed position for the whole Short.

**Words**
- Phrases are written by hand in `plan.PHRASES` (example: `edits/expand-mind/m2/plan.py:28-42`).
- The tokens must match `words_out.json` in order, or the build fails (`build.py:246`, `:255`).
- Phrase syntax (`build.py:236-248`; `HANDOFF.md:68-74`):

| Syntax | Meaning |
|---|---|
| `*word*` | yellow |
| `{word}` | spoken word, not shown |
| `[word]` | display-only fix, timed with the next real word |
| `[word@t]` | pinned to t seconds |
| leading `#` | whole phrase hidden (under a graphic or giant word) |
| `_` | a space inside one token |

- Timing comes from Whisper large-v3 on the Short's own cut voice (`work/voices.py:3-11`), mapped onto the source spelling (`mq.py:67-85`).
- Starts are then snapped to the voice onset (`mq.py:86-112`):
  - the threshold is max(85th-percentile energy - 26 dB, -50 dB) on 10 ms frames;
  - a word parked in silence starts where the voice comes back.
- Pin `[I@t]` on the first answer word after the question opener, and pin `[fix@t]` display words (`library/lessons/captions-premium-v5.md:31-35`, 2026-11-30). Audit with `edits/expand-mind/work/timing_audit.py`.
- `asm` refuses to burn a `caps.ass` older than `words_out.json` (`build.py:394-395`).

**Animation curve** (`build.py:261-284`)
- **Start:** the phrase starts at its first word onset minus 0.03 s.
- **Entrance:** the WHOLE phrase at once (`tw = 0`, `build.py:276`; Dan, 2026-11-30, `library/lessons/interview-shorts-v2-rules.md:15`). It goes from alpha FF and `\blur6` to fully visible and `\blur0` over 0–190 ms, and the shadow fades to 56 % in the same 190 ms.
- **Breathe:** a linear scale 100 → 102 % over the phrase's whole duration (`\t(0,D,\fscx102\fscy102)`, `build.py:281`).
- **Exit:** a blur-out over the last 230 ms (alpha to FF, `\blur9`), only when the gap to the next phrase is over 0.15 s and the phrase is longer than 600 ms (`build.py:270`, `:282`). Otherwise the next phrase simply replaces it.
- **Hold:**
  - end = min(last word end + 0.75, next start - 0.04, clip end - 0.05), and at least last word end + 0.10 when there is room (`build.py:264-265`);
  - a phrase followed by a hidden `#` line ends 0.08 s after that line starts (`build.py:262-263`);
  - graphics in `HIDE` cut a phrase at the graphic start - 0.02 s, or push its start to the graphic end + 0.02 s (`build.py:266-268`);
  - shorter than 0.2 s: dropped (`build.py:269`).
- **Superseded:** each word blurring in on its own onset (v5, 2026-11-28, `library/lessons/captions-premium-v5.md:14`) is overridden for monk Public Sans captions by the whole-phrase rule (2026-11-30).

**Superseded monk spec** (night monk Shorts, 2026-11-12/23)
- 56 px, cream #FDF0CE (`&H00CEF0FD`), 2 px outline + soft shadow, `\fad(90,90)`.
- Source: `edits/expand-mind/build_mq.py:221-238`, `library/lessons/night-shorts-framing-measured.md:33-38`.
- It is still printed in `.claude/skills/dan-shorts-chop/references/spec.md:37` and `SKILL.md:61`.

**Reproduce it:** `zsh work/rebuild.sh <N> caps` (or `build.py <N> caps`) in `edits/expand-mind/`. Write `PHRASES`, `HIDE` and `NOTES` in `<N>/plan.py` first.

---

## 2. Civilian captions (YU-Helvetica + Bodoni-H, Shorts)
Current: captions v5, 2026-11-28, "the font thing goes to all videos" (`library/lessons/captions-premium-v5.md:11`). Implementation: the `caps` stage of `edits/temple-of-truth/work/shorts/tb.py` (`:450-561`).

**Font and look** (ASS styles, `tb.py:456-502`)

| Style | Use | Font | Size | ScaleX / ScaleY | Spacing | Bold / Italic | Colour |
|---|---|---|---|---|---|---|---|
| `W` | white line | YU-Helvetica | 88 | 94 / 100 | -5 | 0 / 0 | #FFFFFF |
| `Y` | key line | BodoniH | 138 | 100 / 112 | -8 | -1 / -1 | #FCFC00 |
| `B` | alternate key line | Bodoni 72 | 110 | 100 / 108 | -3 | 0 / -1 | #FCFC00 |

- Never set Bold=-1 on YU-Helvetica Bold: libass adds synthetic bold (`library/lessons/civilian-caption-spec-measured.md:14`, 2026-11-18).
- No outline and no hard shadow (`tb.py:451-453`; v5 memory line 13). The soft shadow is a black copy of each line (`tb.py:538`, `:548`, `:554`):

| Line | Offset down | Blur | Opacity |
|---|---|---|---|
| white | 5 px | 11 | 58 % (`&H6A&`) |
| Bodoni-H | 6 px | 14 | 45 % (`&H8C&`) |
| Bodoni 72 | 6 px | 9 | 60 % (`&H66&`) |

- Widths (`tb.py:458-463`, `:536`, `:545`):
  - every line is at most 690 px;
  - a key phrase uses Bodoni-H if it fits in 690 px, otherwise Bodoni 72, otherwise white;
  - a white line over 700 px prints a warning.
- Names in the `INL` list and numbers go yellow inline (`tb.py:466`, `:513`).
- The first word of each sentence is capitalised (sentence case). A trailing `.` or `,` is dropped at the line end (`tb.py:531-535`).

**Placement** (`\an8`, top-anchored, x 540; `tb.py:459`, `:538-555`)
- White line top at y 1215.
- Bodoni-H second line at 1267, Bodoni 72 second line at 1275, white second line at 1289.
- A key phrase with no white line sits at 1205.
- ONE fixed position for the whole Short. Never move units: framing keeps the face clear (`library/lessons/civilian-caption-spec-measured.md:33`, 2026-11-18).

**Words**
- Phrases come from a hand-written plan, `phrases.json`: `l1` and `l2` index ranges into `capwords.json`, plus a `key` flag. Validate it with `shorts/phcheck.py` (`library/lessons/captions-premium-v5.md:18`).
- The plan must cover every word once, in order (`tb.py:476`). A phrase splits at a gap over 1.2 s (`tb.py:477-490`).
- Fallback when there is no plan: break at a pause over 0.4 s, at 3 words, at 690 px, or at punctuation (`tb.py:491-497`).
- Word text comes from the approved long-form captions, with these fixes (`tb.py:342-362`):
  - `uh` / `um` dropped;
  - stutters shown once (`_dedupe`, `tb.py:329-340`);
  - `capdrop`, `capsub` and `capadd` fixes.
- Word times come from Whisper large-v3 on the Short's own voice, aligned word to word (`tb.py:386-442`). Then `refine_onsets` (`tb.py:395-419`):
  - if a dip of 10 dB or more sits in the window [start - 0.15, start + 0.06], the start moves to the rise out of that dip (the first 10 ms frame at min + 6 dB);
  - if the start sits in silence (4 frames under -45 dB), it moves to the first frame over -38 dB;
  - a start is never earlier than the previous start + 0.03 s.
- Never shift every word back (`library/lessons/captions-premium-v5.md:16`).
- No captions under an explainer (±0.05 s) (`tb.py:445`).

**Animation curve**
- **Start:** the phrase starts at its first onset minus 0.03 s (`tb.py:522`).
- **Per-word reveal** (`tb.py:511-517`): each word stays invisible until its own onset - 0.03 s, then fades in and de-blurs over 190 ms. White words go from blur 6 to 0; key words from blur 10 to 0.
- **Breathe:** a linear scale to 102 % (ScaleX 94 × 1.02 = 95.9) over the whole phrase (`tb.py:537`).
- **Key phrase settle** (`tb.py:553`):
  - it starts at 112 % (ScaleY = its base × 1.12);
  - it settles to 100 % over 320 ms from its first word, with libass accel 0.55 (a decelerating ease).
- **Exit:** a blur-out over the last 220 ms (alpha to FF, `\blur9`), only if the phrase holds at least 0.3 s past its last word (`tb.py:530`). Otherwise the next phrase takes over.
- **Hold** (`tb.py:523-528`):
  - end = last word end + 0.75 s;
  - capped at next phrase start - 0.05 and at graphic start - 0.02;
  - at least last end + 0.08 and at least 0.35 s on screen;
  - never two phrases on screen at once.

**Superseded civilian rules**
- 2026-11-18 rotating effects: sci-fi scan box, yellow frame, typed Bodoni with a caret, marker sweep. Banned 2026-11-28 (`library/lessons/captions-premium-v5.md:24`).
- Hard olive shadow `\4c&H001C1E&` on Bodoni-H (`dan-shorts-chop/references/spec.md:28`).
- 106 px / ScaleX 92 re-measure (2026-11-18), replaced by "FINAL 2026-11-18 night": 88 / 138 / 110 (`library/lessons/civilian-caption-spec-measured.md:28-39`).
- Centre on x 476 (`spec.md:31`).
- Dark glow under bright pictures (`spec.md:34`): not present in `tb.py`.

**Reproduce it:** `tb.py <N> words`, then write `shorts/S<N>/phrases.json`, then `tb.py <N> caps` (in `edits/temple-of-truth/work/`).

---

## 3. Long-form captions
Current: Krabi Temple, 2026-12-02. Words come from `edits/krabi-temple/work/full_caps.py`; styling and animation from the `v5()` function in `full_assemble.py` (`:121-137`).

**Font and look** (1920x1080 space; `full_assemble.py:18-20`)
- Public Sans Italic 47 px, white `&H00FFFFFF`, Italic -1, Spacing 0.2, Outline 0, Shadow 0, Alignment 5.
- Key words: `{\c&H00E3FF&}` (#FFE300) from a per-project `YELLOW` set (`full_caps.py:106-108`, `:149`).
- Pure white since 2026-11-24 (`library/lessons/captions-white-public-sans.md:8-11`).
- Shadow: the same line in black at (960, 931), 3 px lower, `\blur9`, fading to `&H8C&` (45 %) (`full_assemble.py:132`, `:134`).
- Line length: a phrase over 38 characters with 4 or more words is split at the most balanced point. The split prefers a comma and is penalised above 40 characters or below 2 words (`full_caps.py:129-138`).

**Placement**
- `\an5\pos(960,928)`: centre point at y 928 of 1080 (`full_assemble.py:135`).
- Graphics keep clear of the caption band y 850-1005 (`library/WORKFLOW_360_VLOG.md:175`).

**Words**
- Words come from a large-v3 pass over the finished cut voice, remapped to the current cut (`edits/temple-of-truth/work/full_caps.py:11-26`).
- Then a phrase fix map `PH`, a proper-noun map `WORD`, and doubled-word removal (`edits/krabi-temple/work/full_caps.py:62-104`).
- Onsets move out of silence: a start under -45 dBFS for 40 ms moves to where the voice rises over -38 dBFS (`full_caps.py:109-122`).
- Phrases break at a sentence end or a pause over 0.35 s (`full_caps.py:123-128`).
- Sentence-case first word (`full_caps.py:148`).
- Before delivery, re-listen to odd lines with large-v3 both with and without a prompt (`library/WORKFLOW_360_VLOG.md:229`).

**Animation curve** (`full_assemble.py:121-136`)
- **Per-word reveal:** each word appears at its own onset with `\blur6` going to 0 and alpha going in over 190 ms.
- **Breathe:** the line scales to 102 % over its duration.
- **Exit:** a blur-out over the last 220 ms (alpha to FF, `\blur6`). It is skipped when the next phrase starts within 0.1 s.
- **Hold:** end = last word end + 0.12, capped at next start - 0.02, with at least 0.3 s on screen (`full_caps.py:141-143`).
- **Graphics:** subtitles are removed while any graphic is on screen (`clear_parts`, `edits/temple-of-truth/work/full_assemble.py:83-93`).

**Superseded long-form rules**
- Cream #FFFBE6 (`library/lessons/edit-polish-rules.md:29`, 2026-10-29). Still printed in `library/WORKFLOW_360_VLOG.md:184`, `style-system.md:59` and `library/STYLE_BIBLE.md:258`.
- Temple round 3 (2026-11-25): a thin outline (`\bord1.6`, black at `&H30&`, about 80 %) and no shadow at all (`edits/temple-of-truth/work/full_assemble.py:132-133`; `library/lessons/held-framing-clean-switches.md:30`). Superseded by v5 (2026-11-28, all videos).
- `STYLE_BIBLE.md:118-126` (Montserrat 500, beige #E5C093, no animation) is an early AI teardown and does not apply.

**Reproduce it:** `full_caps.py` writes `full/subs_body.json`; then `full_assemble.py body` burns it per chunk with `v5()`.

---

## 4. Meditation captions
Current: "Come to Awareness" (Phangan look), 2026-11-06/09, in `edits/awareness/`. Spec: `.claude/skills/dan-guided-meditation/references/spec.md:22-31`.

**Font and look**
- Metropolis Extra Bold, lowercase, tracking -7 at 150 px.
- Long-form size is 150 px at 1080p (`captions_build.py:67`).
- Shorts use one size for every word, `WORD_SIZE = 120`, with `\fsp` = -7/150 × size (`shorts_build.py:108-109`, `:157`). Dan found 140 a little big and rejected mixed 170/128 sizes (`library/lessons/guided-meditation-format.md:34`, 2026-11-09).
- The "negative" effect: libass renders a white-on-black mask, and ffmpeg runs `negate` + `alphamerge` (a difference blend) (`shorts_build.py:197`).
- On mid-grey shots, the inside of the letters uses a blue luma remap instead (`spec.md:27`; `library/lessons/guided-meditation-format.md:32`).
- A pair of words is at most 960 px wide (`shorts_build.py:146`, `:156`).

**Placement**
- Long-form: centred, y 585 of 1080 (54 %) over B-roll and 640 (59 %) over Dan (`captions_build.py:63`).
- Shorts: y 1020 over B-roll, 1230 over Dan, 1500 over face-close B-roll (`shorts_build.py:154`).

**Words**
- One word at a time. Words starting less than 0.34 s apart are paired into a two-word line, side by side and never stacked (`captions_build.py:43-56`).
- No captions in silence.
- Every spoken word is shown, from a block-wise re-transcription (`spec.md:20`).

**Animation curve**
- **Entrance:** `\blur9`, alpha in, scale 94 → 100 % over 100 ms (`captions_build.py:64`; `shorts_build.py:116`).
- **Exit:** `\fad(0,60)`.
- **Hold:**
  - a word holds until the next word if that comes within 0.9 s;
  - otherwise it holds 0.5-0.9 s (first word end + 0.25);
  - at least 0.24 s for one word and 0.36 s for a pair (`captions_build.py:60-62`).

**Cards** (only for breath cues and the blessing; `library/lessons/guided-meditation-format.md:15`, 2026-11-06)
- BodoniH 150, #FCFC00, italic, spacing -8, shadow 6 in dark olive `&H00001C1C` (`captions_build.py:83`).
- The two-line blessing adds a YU-Helvetica lead line: 104 px (long-form) or 100 px (Shorts), spacing -8, shadow 3.
- Entrance `\blur8`, scale 92 → 100 % over 130 ms, `\fad(0,120)`. The Bodoni line enters 0.10 s after the lead line (`captions_build.py:76-82`).
- Cards replace the word captions while they show.

**Reproduce it:** `edits/awareness/captions_build.py` (long-form) or `shorts_build.py` (Shorts). Re-burn with `shorts_recap.py`.

---

## 5. Book-doc captions
Current: ep 2 fix, 2026-12-02, in `.claude/skills/dan-book-doc/scripts/caps.py` (the same file as `edits/book-doc/caps.py`).

**Font and look**
- Public Sans 47, white `&H00FFFFFF`, Italic -1, Spacing 0.2, Outline 0 (`caps.py:55`).
- Shadow 3, a hard drop shadow: BackColour `&H64000000` (61 % black). This is not the v5 blur copy.
- Key words #FFE300 from the `KEY` set (`caps.py:7`, `:43`).
- Lower-case phrases. "I" and proper nouns are capitalised, and punctuation is stripped (`caps.py:8-13`).
- A line is at most about 38 characters, or 58 characters when it keeps a sentence tail together (`caps.py:31-32`).

**Placement:** `\an5\pos(960,928)` in 1920x1080 space (`caps.py:52`).

**Words**
- Words come from the VO word times in `timeline.json`.
- A phrase breaks at:
  - a sentence end;
  - a gap of 0.28 s or more (unless the sentence ends within the next 1-2 words);
  - 38 characters;
  - a comma at 20 characters or more (`caps.py:18-33`).
- Hidden per WORD under graphics, dividers and text overlays, so the next words come back the instant a graphic ends (`caps.py:15-17`; `library/lessons/faceless-doc-broll-rules.md:36-38`, 2026-12-02).
- Fragments of 1-2 words and orphan words next to a graphic are dropped (`caps.py:34-42`).

**Animation curve** (`caps.py:47-52`)
- **Entrance:** `\blur1.2` and alpha going to 0 over 90 ms.
- **Exit:** `\fad(0,80)`.
- **Hold:** end = last word end + 0.16, with at least 0.55 s on screen, capped at next start - 0.02. A phrase under 0.3 s is dropped.

**Superseded:** #FFFBE6 (`references/spec.md:43`, `SKILL.md:42`).

**Reproduce it:** `py caps.py` in the episode folder writes `caps.ass`, which `compose.py` burns per 60 s chunk.

---

## 6. Giant word
Archivo Expanded Black replaced stretched Bodoni on 2026-11-14 (`library/lessons/giant-word-font-archivo.md:11-19`):
- variable `wght 900` / `wdth 125`, not stretched, letter-spacing -0.01em;
- yellow #FFE300 with an ink-texture mask, a blur glow and a white-to-yellow wipe.

**Placement**
- Behind the cut-out speaker (BiRefNet matte) (`library/lessons/edit-polish-rules.md:27`).
- The word's bottom tucks just behind the top of his head, and the head may hide at most about 1/3 of the letters (`tb.py:599`; `library/lessons/vertical-360-pair-shorts.md:22`).
- It lands on the spoken word itself (`library/lessons/vertical-360-pair-shorts.md:25`, 2026-11-27).
- It holds through its sentence (`library/lessons/shorts-playback-and-graphic-timing.md:14`, 2026-11-12).

### 6a. Civilian / 360 Shorts: `tb.py` `giant` stage (`:563-635`)
- **Layout:**
  - one line, or two stacked lines when the phrase has a space and more than 9 characters (`:592`);
  - font size = min(400 × 690 / widest line at 400 px, 300); line height 0.9 × size (`:593`);
  - centred on x 540; the top stays at least 10 px under the y 288 safe line; the base is at most y 1000 (`:599`).
- **Timing:**
  - the clip runs from the word onset - 0.03 - 0.35 s;
  - it ends at min(onset + 2.4, sentence end + 0.2) and never runs into a cutaway (`:566-570`).
- **Animation curve** (`:617-631`):
  - scale 0.86 → 1 (cubic ease-out, plus a 2.5 % sine overshoot) over 0.34 s, with blur 12 → 0;
  - fade in 0.12 s and out over the last 0.25 s;
  - the yellow wipes up over the white from +0.08 s for 0.42 s, with an 18 px soft edge;
  - glow: Gaussian σ 18 at 32 %;
  - ink mask: alpha × (0.55 + 0.45 × ink);
  - the whole frame punches in 6 % over 0.22 s.

### 6b. Monk Shorts opener: `edits/expand-mind/giant.py` (plan: `GIANT = dict(kicker, lines, end, t)`, e.g. `m1/plan.py:25`)
- **Kicker:** YU-Helvetica Bold 54 px, white (`giant.py:51`).
  - Rows wrap at 760 px, with a row pitch of 66 px (`:57-64`, `:88`).
  - Each kicker word types on at its own spoken onset: cubic ease over 0.18 s starting 0.03 s early, rising 16 px, blur 6 → 0, with a σ 9 shadow at 55 % (`:112-117`).
- **Giant lines:**
  - Archivo 900/125, font size = min(100 × cap / width at 100 px, 260), where cap is 680 px for upper lines and 640 px for the last (`:53-55`);
  - line gap 16 px; block bottom at head top + 40; the block top is kept at y 296 or lower, scaling the lines down if needed (`:64-69`).
- **Slam:** each line lands on its own word, at onset - 0.04 s (`:119-131`):
  - scale 1.35 → 1 over 0.30 s with blur 12 → 0;
  - fade 0.10 s;
  - the wipe starts at +0.06 s and runs 0.34 s;
  - glow σ 22 at 38 %.
- **Behind him:** the world darkens to 50 % and cools, with a vignette (`:104-106`).
- **Light streak:** crosses on the first slam (`:107-110`).
- **Push-in:** a 3 % held push plus a 5 % punch that decays with τ = 0.35 s (`:132-137`).
- **Exit:** everything clears over the last 0.30 s before `end`, with up to 14 px extra blur (`:104`, `:122`), always before the first camera switch (`:7`, `:15`).
- **Measured onsets:** times in `t` (from an energy and splice test) override Whisper (`:32-34`).

### 6c. Long-form hook (HyperFrames): `.gx` in `edits/krabi-temple/work/hook4.py:97-133` (built through `tools/cinematic/mg_build.py`)
- **Font CSS:** `font-variation-settings:"wght" 900,"wdth" 125`, letter-spacing -0.01em, line-height 0.9 (`hook4.py:99`).
- **Size and lines:** fitted to 1560 px wide for one word or 1500 px for two, and to base - 40 tall. Two words are split into balanced lines (`:102-109`, `:133`).
- **Base position:** clamp(top of his head + 45, 250, 470) in 1080 space (`:131`).
- **Layers** (`:113-115`):
  - a yellow glow copy, blur 14 px, opacity 0.30, 16 px lower;
  - the white ink word;
  - the yellow ink word revealed by a wavy clip-path.
- **Motion** (`mg_build.py:41-44`, `hookback` `:198-202`):
  - the paper_k dim goes to 0.5 over 0.26 s, starting at the punch word - 0.14 s;
  - the word goes from scale 0.5 to 1 and y +50 to 0 over 0.62 s with `back.out(1.5)`, then drifts slowly to 1.04;
  - the wipe (`--p` -6 % → 112 %) runs 0.75 s with `power2.inOut`, starting 0.22 s after the punch.
- The punch word is the emphasised word, at onset - 0.05 s (`hook4.py:23-25`, `:132`).

### 6d. Book-doc giant (`edits/book-doc/gfx/g_text.py:145-167`; montage `g_montage.py:39-44`)
- Archivo class `.ar` (`kit.py:25`): font-stretch 125 %, letter-spacing -0.02em, line-height 0.88.
- The last line is yellow with a paper texture (`.tx`, `kit.py:35`); earlier lines are white.
- Size = min(230, 1460 / width, 700 / (0.88 × lines)), centred at y 520.
- `land()`: scale 1.22 → 1 and blur 18 → 0 over 0.5 s with `expo.out`.
- A 180 × 3 px yellow rule grows under the word over 0.6 s.

**Superseded:** Bodoni Moda 900 stretched tall (`mg_build.py:9-13`, `:19`, `:34-39`). It is still in `poster` / `q` / `title`, and in `.claude/skills/dan-cinematic-edit/SKILL.md:45`.

**Reproduce it:**
- civilian: `tb.py <N> giant`;
- monk: `giant.py <N>`;
- long-form: `hook4.py mg comp`;
- book-doc: `g_text.py` (style `giant`).

---

## 7. Question opener
Monk Q&A Shorts, 2026-11-23 (`library/lessons/qa-shorts-question-opener-and-story-graphics.md:12`). Implementation: `edits/expand-mind/qscene.py`, with the plan as `Q = dict(kicker, big, at, dur, cam)`, e.g. `m2/plan.py:23`.

**Words**
- The interviewer's question, with words chosen to be high-CTR: the exact curiosity the answer satisfies (`library/lessons/qa-shorts-...:25`).
- The kicker is written in lowercase in the plan; the big line is upper-cased by code (`qscene.py:49`).

**Font and look**
- **Kicker:** BodoniH Bold Italic, white. It starts at 84 px and shrinks 2 px at a time (minimum 48) until it is 680 px wide or less (`qscene.py:46-48`).
- **Rule:** a thin yellow rule, 3 px tall at y = block top + kicker size + 6. Its width = max(kicker width, big width) + 40, blended at 90 % (`:64`, `:104-106`).
- **Big line:**
  - Archivo 900/125, uppercase, yellow (255, 227, 0);
  - size = min(100 × 690 / width at 100 px, 230) per line, with a 12 px gap between lines (`:44-51`);
  - ink mask 0.55 + 0.45 × ink;
  - glow σ 24 at 40 % (`:71`, `:118-119`).

**Placement**
- The whole block sits above his crown: block bottom = min(head top + 6, 1100) (`:54`).
- The top never goes above y 270; the block scales down if needed (`:55-57`).
- The question is shown over a full-height crop of the listener, with the stupa sky above him (`:24-31`).

**Animation curve** (2.8 s = 84 frames; `m2/plan.py:23`)
- **Kicker words:** word by word from 0.16 s, 0.085 s apart. Each rises 18 px with blur 7 → 0 over 0.22 s (cubic ease-out), with a σ 10 shadow at 60 % (`:59`, `:98-103`).
- **Rule:** grows from the centre, starting at 0.21 s, over 0.45 s (`:104`).
- **Big lines:**
  - the slam starts at 0.16 + 0.085 × (kicker words) + 0.22 s, and each further line comes 0.26 s later (`:59`, `:71`);
  - scale 1.4 → 1.0 over 0.30 s (cubic), blur 13 → 0, fade 0.10 s;
  - the white-to-yellow wipe starts at +0.06 s and runs 0.34 s (`:109-120`).
- **World:** the frame × 0.36, cooled, under a vignette^1.6 (`:92`).
- **Light streak:** starts at the slam - 0.25 s and lasts 0.6 s (`:93-96`).
- **Dan:** the cut-out is kept lit at 0.92 (`:122-123`).
- **Zoom:** a slow 3 % push plus a punch peaking around +2.2 % (`:121`, `:126-127`).
- **Clean in and out:** no fade-in, no black first frame and no bloom into the answer; the answer comes in on a straight cut (`:125`, `:128`; `library/lessons/interview-shorts-v2-rules.md:16`, 2026-11-30).

**Superseded**
- The warm light-leak bloom into the answer (`qscene.py:9-11`; dan-shorts-chop `SKILL.md:82`).
- The 6-7 s print-style opening question (`library/lessons/interview-shorts-recipe.md:17`, 2026-11-09). V3 uses 2.8 s; see §13.

**Reproduce it:** `qscene.py <N>` writes `<N>/work/q.mp4`, which `asm` prepends.

---

## 8. Hook montage text
Long-form only. Shorts get no montage (`library/lessons/video-structure-intro-outro.md:19`, 2026-11-01). Each line is a complete spoken sentence; every word is captioned and animated; the text is centred lower-middle, never at the top (`library/WORKFLOW_360_VLOG.md:145-153`).

**360 vlog / interview long-form** (`tools/cinematic/mg_build.py` `hookfront`, `:180-197`, called from `hook4.py:117-124`)
- **White line:**
  - YU-Helvetica, fitted at 104 px or less to 1500 px, with letter-spacing -0.075em;
  - word gap 0.24em;
  - shadow `0 4px 12px rgba(0,0,0,.65), 0 0 3px rgba(0,0,0,.4)`.
- **Emphasis line** (on its own line):
  - BodoniH, fitted at 176 px or less to 1500 px, letter-spacing -0.05em, line-height 1.05, yellow #FFE300;
  - shadow `3px 4px 0 rgba(30,28,0,.9), 0 0 14px rgba(0,0,0,.6)`.
- **Position** (1080 space): top at 646 when there is an emphasis line, otherwise 742. The emphasis line's top = white top + size - 16.
- **Words:**
  - each word lands at its onset - 0.04 s; the first word is capitalised (`hook4.py:121-123`);
  - positions are fixed, so the line never reflows.
- **Animation curve:**
  - white word: opacity 0 → 1, y +30 → 0, blur 12 → 0, 0.24 s `expo.out`;
  - emphasis word: scale 1.25 → 1, blur 16 → 0, 0.30 s `expo.out`;
  - the unit leaves 0.13 s before the next one (opacity 0, blur 14, `power2.in`).
- **Between lines:** a sunset-flash PNG for 0.36 s (fade in 0.08 s, out 0.25 s) (`hook4.py:153-154`), plus a giant word per line (§6c).
- **Into the welcome clip:** a 0.12 s white fade-out (`:155`).
- **Giant words:** one per line, from `GIANT` in `hook4.py:22`.

**Book-doc montage** (`edits/book-doc/gfx/g_montage.py`)
- YU 74 px white, BodoniH 92 px yellow emphasis, word margin 0.14em, top at 770 (1080 space) (`:50-55`).
- Text shadow `0 6px 22px rgba(0,0,0,.6)`.
- Each word: y +26 → 0, blur 12 → 0, 0.32 s `expo.out`, at its onset - 0.03 s (`:57`).
- Each chunk leaves 0.17 s before the next one (y -14, blur 10, 0.16 s) (`:59`).
- One Archivo giant per segment: 200 px (150 px if over 11 characters), top 300, `land` over 0.55 s at its word - 0.04 s. It leaves 0.24 s before the segment cut: blur 18, scale 1.06, 0.22 s (`:41-44`).

**Meditation montage** (`dan-guided-meditation/references/spec.md:8`)
- Small line 104 px at -0.075em; emphasis 176 px; block top at y 620.
- Out: blur over 0.2 s; 0.18 s white flash between lines.

**Legacy fallback:** the `hook` stage of `edits/krabi-temple/work/full_assemble.py` (`:26-48`) builds a plain ASS hook: YU 68 / BodoniH 88 at (960, 800), blur 8 → 0 over 140 ms. Both it and `hook4.py comp` write `full/asm/hook.mp4` (see §13).

**Reproduce it:**
- vlog: `full_hook.py`, then `hook4.py shots|matte|mg|comp`;
- book-doc: `gfx/g_montage.py`, then `intro.py`.

---

## 9. Dynamic / kinetic text
The book-doc ep 1 kit is the house style for every video (`library/lessons/book-doc-graphics-house-style.md:3`, `:11`, 2026-11-24). It is used for:
- long-form "key moments" (about 5 per video, `library/STYLE_BIBLE.md:209`);
- thesis lines and quotes.

Implementation: `edits/book-doc/gfx/g_text.py`, with fonts and classes in `kit.py:12-36`:

| Class | Font | Letter-spacing | Line-height |
|---|---|---|---|
| `.yu` | YU-Helvetica | -0.03em | 0.92 |
| `.bh` | BodoniH | -0.02em | 0.95 |
| `.b72` | Bodoni 72 | -0.01em | n/a |
| `.ar` | Archivo | -0.02em | 0.88 |
| `.mm` | Metropolis Medium, uppercase labels | +0.24em | n/a |

| Style | Font and size | Position (1080 space) | Motion |
|---|---|---|---|
| `big` (`:119-142`) | YU 64 px white set-up (shrinks to 1400 px wide, min 44); BodoniH 130 px yellow key, split in two if over 1400 px (min 90) | block bottom at y 908 | `riseIn` (y 24, blur 14 → 0, 0.5 s `expo.out`) for the set-up; `zoomY` (scale 1.15 → 1, blur 16 → 0, 0.6 s) for the key |
| `giant` (`:145-167`) | see §6d | see §6d | see §6d |
| `quote` (`:193-216`) | Bodoni 72 Book Italic 70 px (min 50), line-height 1.16, white; key words of line 2 yellow | bottom at y 890 | phrase by phrase (2-4 words, `:170-181`), `riseIn` 0.55 s |
| `stack` (`:219-242`) | YU 110 px white lines; last line BodoniH yellow, its cap height × 1.08 | centred at y 560 | each line on its spoken word |

Shared to all styles (`:97-115`):
- a radial black scrim at 0.55, fading in over 0.5 s;
- the block drifts from scale 1 to 1.035 over its life;
- exit: opacity 0, blur 14, y -10, 0.35 s `power2.in` (`kit.py:47`). The exit shortens to 0.18 s or more when speech follows within 0.4 s (`g_text.py:87-93`).

**Timing**
- Every token is matched to the VO words by `Timer` (`:51-70`).
- A text overlay stays until its whole line is spoken (`library/lessons/faceless-doc-broll-rules.md:39`, 2026-12-02).

**Digits:** list numbers use Metropolis ExtraBold, never condensed Bodoni (`library/lessons/shorts-playback-and-graphic-timing.md:12`, 2026-11-12).

**Superseded**
- `mg_build.py` print beats (`poster`, `arc`, `chips`, `tags` and the rest, `:46-176`).
- Sci-fi scramble / glitch / black-band slams (`library/TEXT_BLUEPRINT.md:186`, `:197`; 2026-11-02).
- The AGG transitions: corner-tick box, typed caret, marker highlight, water-ripple (`TEXT_BLUEPRINT.md:210-215`).

**Reproduce it:** add `T` moments in `beats.py`, run `plan.py` to write `gfx/cues.json`, then `py g_text.py [tx_name]`, then `compose.py`.

---

## 10. Key lines on top
- Rule: at most 1-2 YU-Helvetica top key lines per Short, landing as he speaks (`library/lessons/shorts-graphics-restraint.md:15`, 2026-11-13).
- Text "up there" only when truly necessary (`library/lessons/shorts-captions-centered-synced.md:13`, 2026-11-22).
- Monk footage allows only one opening hook and 1-2 big caps words (`library/lessons/caption-style-by-outfit.md:13`).
- Today every V3 monk plan sets `HOOK = None` (`edits/expand-mind/m1..m6/plan.py`, e.g. `m2/plan.py:22`). The top band is carried by the question opener (§7) and the giant word (§6b).

**Last implementation** (`edits/monk-qa/build.py:225-228`, `:240-241`; same code in `edits/expand-mind/build_mq.py`)
- **H1:** YU-Helvetica 74, ScaleX 94, spacing -3, white, outline 5 (`&H64000000`), shadow 3. Placed `\an8` at (540, 300).
  - Motion: `\fad(220,260)`, blur 9 → 4 over 260 ms, scale 108 → 100 % over 320 ms.
- **H2:** BodoniH 150, ScaleY 108, spacing -6, yellow, outline 5, shadow 4. Placed at (540, 372), 0.45 s after H1.
  - Motion: `\fad(200,260)`, blur 10 → 4 over 300 ms, scale 118 → 100 % over 340 ms.
- These outlines and hard shadows predate v5 and would need the v5 soft blur-shadow treatment if the feature is revived.

**Retired correction note**
- `P.NOTES`: Public Sans 84, bold, yellow, bottom at y 1470, `\fad(180,220)`, 3 % breathe (`build.py:228`, `:285-288`).
- Retired 2026-12-01: a spoken slip is cut from the audio instead (`library/lessons/interview-shorts-v2-rules.md:32`).

**Long-form, old rule:** key text on the RIGHT of the frame in Metropolis (`library/lessons/edit-polish-rules.md:32`, 2026-10-29). Superseded by the vlog layout contract (graphics in the side thirds or the top band, `WORKFLOW_360_VLOG.md:176`) and by the book-doc dynamic text.

---

## 11. CTA / outro text

**Shorts outro: `v_outro_a`** (`edits/book-doc/gfx/v_outro.py:1-18`, `:119-155`; chosen on 2026-11-27, `library/lessons/vertical-360-pair-shorts.md:24`)
- Silent, 4.0 s at 1080x1920; `build.py` appends 120 frames (`edits/expand-mind/build.py:12`).
- It is laid out in the safe column x 64-888 (centre x 476).
- Text:
  - "WATCH THE FULL EPISODE": YU 60 px white;
  - "on YouTube": BodoniH 118 px yellow;
  - channel card: "DAN FREE MIND" in YU 58 px, and "MASTER YOUR MIND. LIVE FREE." in Metropolis Medium 21 px, uppercase, +0.24em, grey;
  - SUBSCRIBE button: YU 38 px, +0.1em, black on yellow paper; it flips to SUBSCRIBED in yellow on black;
  - LIKE chip.
- Timeline:
  - words in from 0.28 s, 0.06 s apart;
  - "on YouTube" from 0.55 s (scale 1.2 → 1, blur 14 → 0, 0.6 s);
  - card at 0.72 s;
  - cursor clicks SUBSCRIBE at 1.75 s and LIKE at 2.55 s;
  - exit from 3.5 s (blur 16, scale 1.06).
- Every Short in a set uses the same outro (`library/lessons/onscreen-text-exact-words.md:14-15`).
- **Superseded:** the old `SHORTS OUTRO FOOTAGE.mov`, 3.733 s (`dan-shorts-chop/references/spec.md:6`).

**Long-form subscribe CTA** (`edits/temple-of-truth/gfx/g_cta.py:1-4`, `:8-9`, `:40-47`; rule from `library/lessons/held-framing-clean-switches.md:31`, 2026-11-25)
- One black paper card, 992 × 136 px, at (48, 40) in the top-left band (1080 space).
- Contents: avatar, "DAN MEJIA" (YU 46), LIKE (30 px), and SUBSCRIBE (28 px) flipping to SUBSCRIBED (25 px).
- Timing:
  - it springs in on "if you like this content";
  - the cursor clicks LIKE on "like" and SUBSCRIBE on "subscribe";
  - it holds through "see you in the next one" and blurs out.
- The whole stack sits above the heads (`library/lessons/long-form-hook-and-sfx-rules.md:12`).

**Shorts subscribe card:** when Dan says "YouTube channel" in a Short, the print subscribe card plays on his chest (`.claude/skills/dan-cinematic-edit/SKILL.md:83`).

**End screen:** THANKS FOR WATCHING 2, appended as is, with a 0.3 s white flash in (`edits/krabi-temple/work/full_assemble.py:59`).

**Name tags:** "Dan Mejia: host"; "Luang Pi River: Teaching monk and meditation instructor" (`library/lessons/long-form-hook-and-sfx-rules.md:11`).

**Health line:** a small premium "Not medical advice" line in house style when a claim touches disease or treatment (`library/STYLE_BIBLE.md:269`, 2026-11-24). There is no implementation yet.

**Reproduce it:**
- `cd edits/book-doc/gfx && GFX_PORTRAIT=1 python3 v_outro.py a`;
- `edits/temple-of-truth/gfx/g_cta.py` for the long-form CTA.

---

## 12. Banned list
| Banned | Why | Date and source |
|---|---|---|
| RGB glitch in / out, glitch entrances | "not premium" | 2026-11-05 (`library/lessons/great-wall-shorts-pipeline-v6.md:14`); 2026-11-18 (`library/lessons/civilian-caption-spec-measured.md:23-25`) |
| Sci-fi scan boxes, corner ticks, marker sweeps on captions | "cartoony" | 2026-11-28 (`library/lessons/captions-premium-v5.md:24`, `:28`) |
| Outlines on captions; heavy black or olive hard shadows on yellow Bodoni | "cartoony", "not premium" | 2026-11-28 (`captions-premium-v5.md:13`). This also retires the 2026-11-25 `bord 1.6` |
| Cream / light-yellow ("brown") Public Sans: #FFFBE6, #FDF0CE | Dan prefers clean white + yellow | 2026-11-24 (`library/lessons/captions-white-public-sans.md:8`) |
| A box, dark glow (the "G" layer) or halo behind subtitles | looked boxed | 2026-10-29 (`library/lessons/edit-polish-rules.md:11`); 2026-11-23 (`library/lessons/qa-shorts-...:13`) |
| Skewed yellow sticker chips; anything tilted | "don't look professional" | 2026-11-13 (`library/lessons/shorts-graphics-restraint.md:13-14`) |
| Stretched tall Bodoni giant words | unreadable on phones | 2026-11-14 (`library/lessons/giant-word-font-archivo.md:11-13`) |
| Condensed Bodoni digits | a 4 reads as a 1 | 2026-11-12 (`library/lessons/shorts-playback-and-graphic-timing.md:12`) |
| Invented or paraphrased hooks, titles, "CHAPTER N" cards | muted viewers must read what he says | 2026-11-19 / 11-22 (`library/lessons/faceless-doc-broll-rules.md:19-20`; `library/lessons/onscreen-text-exact-words.md:8-13`) |
| A word shown before it is spoken; shifting all words earlier | "captions came before the words" | 2026-11-28 (`captions-premium-v5.md:14-17`) |
| Word-by-word reveal for Public Sans monk captions | lagged fast speakers | 2026-11-30 (`library/lessons/interview-shorts-v2-rules.md:15`) |
| Two phrases at once; captions over graphics or text overlays | "do not overlay the text on each other" | 2026-11-22 / 11-25 / 11-28 |
| Moving caption position between units; scaling words to fit; mixed sizes | "unprofessional", "jumping sizes" | 2026-11-18 (`civilian-caption-spec-measured.md:33`, `:41`); 2026-11-09 (`guided-meditation-format.md:34`) |
| Synthetic bold on YU-Helvetica Bold | too bold | 2026-11-18 (`civilian-caption-spec-measured.md:14`) |
| Public Sans on civilian Shorts; Bodoni-H punch phrases in monk captions | outfit rule | 2026-10-18 (`caption-style-by-outfit.md:13-16`; `TEXT_BLUEPRINT.md:25`) |
| Text on the face; text in the top 288 px or right of x 888 | platform UI, framing | 2026-11-12, 11-20, 11-22 |
| Fade, black first frame or warm bloom between the question opener and the answer | wanted a straight cut | 2026-11-30 (`interview-shorts-v2-rules.md:16`) |
| On-screen correction notes for a spoken slip | fix it in the audio | 2026-12-01 (`interview-shorts-v2-rules.md:32`) |
| Glass / frosted info cards; giant poster words mid-vlog | "plain" | 2026-11-16 (`library/lessons/vlog-graphics-black-yellow.md`; `WORKFLOW_360_VLOG.md:171`) |
| A single floating 3D icon as a CTA | "weak / childish" | 2026-11-07 (`guided-meditation-format.md:30`) |
| Flipping text when footage is mirrored | must stay readable | 2026-12-01 (`HANDOFF.md:37-38`) |

---

## 13. Contradictions and gaps
1. **Civilian per-word reveal vs. whole phrase.** v5 (2026-11-28) reveals each word on its own onset, and `tb.py` still does. The 2026-11-30 whole-phrase rule is scoped to "Public Sans monk captions" (`interview-shorts-v2-rules.md:15`). So civilian = per word and monk = whole phrase. The 2026-11-18 note "never word by word" (`civilian-caption-spec-measured.md:45`) is superseded by v5.
2. **v5 "all videos" is not in two places:**
   - book-doc subtitles (`caps.py:55`) still use a hard drop shadow (shadow 3, 61 %), a 90 ms blur-in and no breathe;
   - meditation captions are their own system.
   It is unconfirmed whether v5 should apply to them.
3. **Shadow opacity.** The memory says about 40-45 % (`captions-premium-v5.md:13`). The code uses 56 % (monk, `&H70&`), 58 % (civilian white, `&H6A&`), 45 % (long-form and civilian Bodoni-H) and 60 % (Bodoni 72).
4. **Yellows.** Monk, long-form and graphics use #FFE300. Civilian Bodoni-H, Bodoni 72 and inline yellow (`tb.py:501-502`, `:513`) and meditation cards use #FCFC00. There is no rule unifying them.
5. **Bodoni-H style sets Bold=-1** (`tb.py:501`) on an already-bold font. The no-synthetic-bold rule is only stated for YU-Helvetica.
6. **Centre x 540 vs x 476.**
   - Captions and the giant word use x 540 (2026-11-22).
   - `v_outro.py` (CX 476) and brand chips (`dan-brand-callouts/references/design.md:13`) are laid out on x 476. The kit's `GFX_SAFE_CENTER=1` rescale (`kit.py:68-73`) fixes this only if set, and the outro run command (`v_outro.py:9`) does not set it.
   - `dan-shorts-chop` `SKILL.md:60` and `spec.md:31` still say x 476.
7. **Outro length.** `v_outro_a` is 4.0 s (`v_outro.py:14`; `build.py` OF = 120). `expand-mind/HANDOFF.md:13` says 3.73 s, which is the old footage.
8. **Question opener duration.** V3 uses 2.8 s (`m*/plan.py`). The 2026-11-09 rule was 6-7 s (`interview-shorts-recipe.md:17`), and 2026-11-23 asked for "long enough to read" (`qa-shorts-...:18`). V3 is still awaiting Dan's review (`HANDOFF.md:31`).
9. **Long-form hook emphasis shadow.** `hookfront` keeps a hard olive shadow, `3px 4px 0 rgba(30,28,0,.9)` (`mg_build.py:191`), which v5 bans for captions. It is unconfirmed whether the hook counts as captions.
10. **Corner ticks.** They are banned in captions (2026-11-28), but book-doc dividers use a "corner-tick frame" (`dan-book-doc/references/spec.md:36`), which is house style from 2026-11-24.
11. **Two writers of `full/asm/hook.mp4`.** Both `hook4.py comp` (HyperFrames, current) and `full_assemble.py hook` (legacy ASS) write it. Running `full_assemble.py all` after `hook4.py` would overwrite the montage.
12. **Docs lag the code.** These still print retired values:
    - `dan-shorts-chop/SKILL.md:60-62` and `references/spec.md` (cream #FDF0CE, olive shadow, rotating effects, light-leak);
    - `dan-masterpiece-edit/references/style-system.md:59-67` and `WORKFLOW_360_VLOG.md:184` (cream #FFFBE6);
    - `dan-book-doc/SKILL.md:42` and `references/spec.md:43` (#FFFBE6);
    - `dan-cinematic-edit/SKILL.md:45-46` (stretched Bodoni Moda, sticker chips);
    - `edits/krabi-temple/work/full_caps.py:1` (docstring says "cream", but the output is white).
13. **Not found in the repo:**
    - the night-shorts code (`edits/night-shorts/beats.py` `K(...)`, `vmg.py`) referenced by the memory notes; the folder is gone;
    - any current name-tag renderer. The only one, `mg_build.py` `tags`, uses tilted sticker chips, which are banned.
14. **Meditation CTA** still specifies "glass cards" (`dan-guided-meditation/references/spec.md:11`). Glass cards were banned for vlogs on 2026-11-16; their scope for meditations is unconfirmed.
