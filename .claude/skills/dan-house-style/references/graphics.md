# Dan Mejia house style: motion graphics, explainers, cards, transitions, CTA and outro

Handoff spec for Creator OS. Every number is quoted from a file and cited as `path:line`.
Path prefixes:
- Repo paths are relative to `danmejia-engine/`.
- `library/lessons/<x>.md` = Dan's dated corrections (one rule per file; newest wins).

Precedence rule used in this file: when two sources disagree, the newer dated rule wins and the old one is marked **SUPERSEDED**.


> **Decided by Dan on 2026-12-02 (overrides this file where they differ):** hook montage = soft sunset flash + quiet camera click; 8-10 well-timed, intentional, soft SFX per Short; Shorts question opener 2.8 s; every Public Sans caption = white, occasional yellow on important words, soft black outline / very soft shadow (book-doc included). See SKILL.md.

## Contents
1. [The one rule: book-doc kit is the house style](#1-the-one-rule)
2. [Palette](#2-palette)
3. [Fonts](#3-fonts)
4. [Icons](#4-icons)
5. [Canvas, safe boxes, sizes per format](#5-canvas-safe-boxes-sizes-per-format)
6. [Graphic types](#6-graphic-types) (explainer, divider, dynamic text, kinetic word overlay, giant word, question opener, location stamp, brand chip, notice, print-style beats)
7. [Cards: B-roll card, square two-shot card, foreshadow card](#7-cards)
8. [Animation vocabulary (table)](#8-animation-vocabulary)
9. [Overlays: glow, grain, vignette, scrim, film](#9-overlays-and-their-opacities)
10. [Textures (table)](#10-textures)
11. [Timing rules](#11-timing-rules)
12. [Transitions](#12-transitions)
13. [CTA, Shorts outro, welcome clip, end screen](#13-cta-outro-welcome-end-screen)
14. [Reproduce it: files and commands](#14-reproduce-it)
15. [Banned list (with dates)](#15-banned-list)
16. [Contradictions and gaps](#16-contradictions-and-gaps)

---

## 1. The one rule

- From **2026-11-24**, every new video (vlogs, conversations, Shorts) reuses the book-doc episode 1 graphics: HyperFrames + GSAP, black/yellow #FFE300/white/near-black, YU-Helvetica + Bodoni-H + Archivo, moving premium icons; "premium, professional and 3D-feeling: depth, light, parallax, real motion. Never childish or cartoonish" (`library/lessons/book-doc-graphics-house-style.md:8`).
- Build explainers from `edits/book-doc/gfx` "instead of the older mg_build print-style beats" (`library/lessons/book-doc-graphics-house-style.md:11`). The same rule is in `.claude/skills/dan-masterpiece-edit/references/style-system.md:172` and `library/STYLE_BIBLE.md:268`.
- For Shorts explainers specifically (2026-11-23): "opaque black paper + grain, letter-spaced yellow labels with a rule, white YU caps with lowercase BodoniH yellow accent words, icons in glowing rings, numbered tick panels, centred. NOT transparent over a blurred shot" (`library/lessons/qa-shorts-question-opener-and-story-graphics.md:23`).

## 2. Palette

| Token | Hex / value | Use | Source |
|---|---|---|---|
| Y (yellow) | `#FFE300` | accents, rules, key words, fills | `edits/book-doc/gfx/kit.py:7` |
| K (near-black) | `#0B0B0B` | background, ink | `edits/book-doc/gfx/kit.py:7` |
| WH (white) | `#FFFFFF` | main type, icons | `edits/book-doc/gfx/kit.py:7` |
| GR (grey) | `#8A8A84` | dimmed values (e.g. ladder rungs) | `edits/book-doc/gfx/kit.py:7`, `edits/book-doc/gfx/g_money.py` |
| Panel fill | `rgba(14,14,14,.92)` over paper_k | panels | `edits/book-doc/gfx/kit.py:29` |
| Card fill | `#121211` over paper_k, 1 px border `rgba(255,227,0,.62)` | CTA / outro cards | `edits/book-doc/gfx/g_cta.py:11`, `edits/book-doc/gfx/v_outro.py:21` |
| Off-white paper | `#F4F1EA` + paper_w | bell tile, white pill | `edits/book-doc/gfx/kit.py:34` |
| Glow | `rgba(255,227,0,.20)` → 0 at 65 % | ambient glow disc | `edits/book-doc/gfx/kit.py:21` |
| YouTube red | `#FF0000` (real Simple Icons mark) | outro only | `edits/book-doc/gfx/v_outro.py:14` |
| Orange | the book cover image only | "Orange only for book moments" | `.claude/skills/dan-book-doc/references/spec.md:37` |

- Not their reds: the reference reels' palette is replaced by yellow/white/black (`library/lessons/motion-graphics-references.md:8`).
- Separate, older yellow: guided-meditation breath cards use `#FCFC00` (`library/lessons/guided-meditation-format.md:14`); keep it only inside that recipe.

## 3. Fonts

All in `library/fonts/` (loaded by `edits/book-doc/gfx/kit.py:9`, `:12-15`).

| Kit class | Font file | Setting | Role |
|---|---|---|---|
| `.yu` | `YUHelveticaBold.ttf` | letter-spacing -.03em, line-height .92 (`kit.py:22`) | white caps headlines, body lines |
| `.bh` | `BodoniHBoldItalic.ttf` | -.02em, line-height .95 (`kit.py:22`) | yellow accent words, usually lowercase |
| `.b72` | `Bodoni72BookItalic.ttf` | -.01em (`kit.py:23`) | quotes |
| `.me` | `Metropolis-ExtraBold.otf` | -.01em (`kit.py:24`) | digits, counters |
| `.mm` | `Metropolis-Medium.otf` | +.24em, uppercase (`kit.py:24`) | small tracked labels |
| `.ar` | `Archivo.ttf` (variable) | weight 900, stretch 125 %, -.02em, line-height .88 (`kit.py:25`) | giant print words |

- Digits: Metropolis ExtraBold, never condensed Bodoni ("a 4 looks like a 1") (`library/lessons/shorts-playback-and-graphic-timing.md:12`).
- Giant word = Archivo Expanded Black, wght 900 / wdth 125, unstretched, -.01em, up to 960 px wide on 1080 vertical (`library/lessons/giant-word-font-archivo.md:12`); two-word phrases over 9 characters stack (`:13`).
- Bodoni Moda 900 stretched tall (`tools/cinematic/mg_build.py:8`, `.claude/skills/dan-cinematic-edit/SKILL.md:45`) is **SUPERSEDED** by Archivo (2026-11-14, `library/lessons/giant-word-font-archivo.md:19`).

## 4. Icons

- **Line icons, 24-unit viewBox, stroke drawn on.** The kit set: phone, camera, map, pin, music, msg, video, globe, car, heart, home, plane, body, dollar, briefcase, eye, clock, user, check, x, pen, flag, spark, arrow, book, lotus (`edits/book-doc/gfx/kit.py:104-131`). Each path has `pathLength="1"` and `stroke-dasharray:1 1`, so `draw()` animates `strokeDashoffset` 1 → 0 (`kit.py:53`, `:132-134`). Default stroke white, width 1.6 (`kit.py:132`).
- Icon entrance `ico_in`: draw 0.8 s + scale .7 → 1, opacity 0 → 1, 0.45 s `back.out(2)` (`kit.py:135-136`).
- **Icon in a glowing ring** (Shorts explainers): 2 px ring `rgba(255,227,0,.85)`, `box-shadow 0 0 24px rgba(255,227,0,.35)`, inset glow .18, fill `rgba(10,10,10,.6)`, icon 1.1 r wide, stroke 1.4 (`edits/monk-qa/gfx/scenes2.py:72-76`); in: scale .5 → 1, 0.5 s `back.out(2.2)`, stroke draws from +0.1 s over 0.7 s (`:77-80`). Extra icons added there: head, cloud, bowl, robe, moon, hourglass, people, term (`:18-27`).
- **"3D" means depth, light, parallax and real motion**, not toy renders (`library/lessons/book-doc-graphics-house-style.md:8`). The approved fix for a "cartoonish and childish" head icon + scribble (2026-11-23) was a deterministic canvas point-cloud head with orbiting depth-blurred words, an implosion and a shockwave (`edits/monk-qa/gfx/scenes2.py:118-122`, `STATUS.md:555`).
- Apple-like premium icons, never cartoonish (`library/lessons/great-wall-shorts-pipeline-v6.md:15`, `library/lessons/vlog-graphics-black-yellow.md:11`). A single floating 3D icon as a CTA was judged "weak/childish" (`library/lessons/guided-meditation-format.md:29`).
- No emoji-like drawings (`edits/book-doc-ep2/gfx/GFX_BRIEF.md:23`).
- **Brand logos**: only the brand's real mark (Simple Icons / official / Dan's file), never drawn or AI-generated (`.claude/skills/dan-brand-callouts/references/design.md:35`). Files in `library/brands/`.

## 5. Canvas, safe boxes, sizes per format

| Format | Canvas / render | Safe box | Text sizes | Source |
|---|---|---|---|---|
| 16:9 doc explainer (opaque) | 1920x1080 composition, 30 fps, scaled to 4K in compose | keep inside a 96 px margin; nothing < ~24 px | labels 24, headlines 118-230 | `edits/book-doc-ep2/gfx/GFX_BRIEF.md:16`, `:24`; `edits/book-doc/gfx/g_divider.py:14`; `g_hedonic.py:25` |
| 16:9 alpha overlay (vlog, dynamic text) | 1920x1080, `.mov` alpha; vlog mg2 renders `--resolution 4k` ProRes 4444 | vlog: left third x 40-625, right third x 1295-1880, or top band; Dan x ~650-1270; captions y 850-1005 | stamp 54 / sub 28 | `edits/shanghai-wisdom/work/mg2_build.py:1-6`, `:126-127`, `:579` |
| 16:9 title-safe (platform UI) | | x 192-1728, y 108-972 (10 % inset) | | `.claude/skills/dan-brand-callouts/references/safe-zones.md:24` |
| 9:16 graphic (current) | 1080x1920, `GFX_PORTRAIT=1 GFX_SAFE_CENTER=1` | lay out in x 64-888, y 288-1600; the kit scales the layer .8447 about (888, 288), landing at x 192-888 (centred x 540), y 288-1396; centre of mass y 750-950 | headline 70-130, body ≥ 44, labels ≥ 26 | `edits/book-doc/gfx/kit.py:64-73`; `edits/temple-of-truth/gfx/PORTRAIT_BRIEF.md:16-18`, `:23`; `edits/expand-mind/gfx2/GFX_BRIEF.md` (Layout, Sizes) |
| 9:16 graphic (older brief) | same | x 64-888, y 288-1150, caption band y 1180-1500 reserved, centre x 476 | labels ≥ 34, body 44-60, titles 90-140 | `edits/book-doc/gfx/VERTICAL_BRIEF.md:12-15` (**SUPERSEDED** for centring by 2026-11-22, below) |

- **Keep empty on 9:16**: everything right of x 888 and above y 288 (`.claude/skills/dan-brand-callouts/references/safe-zones.md:17`).
- **Centring (2026-11-22)**: "Everything truly centred on x 540 (captions, graphics, outro, CTA) with an even 192 px margin both sides (x 192-888)" (`library/lessons/shorts-captions-centered-synced.md:15`). This supersedes the centre x 476 in `safe-zones.md:18-21` and `VERTICAL_BRIEF.md:14`.
- Shorts giant word / kicker width: giant lines fit `SAFE_W = 680` (`edits/expand-mind/giant.py:12`, `:54-55`), question-scene big line fits 690 and caps at 230 px, kicker fits 680 (`edits/expand-mind/qscene.py:47`, `:50`).
- **Max on screen**: one graphic at a time; captions hide under it (§11). Brand chips: max 4 per Short, one at a time (`design.md:31`, `:39`). Top key lines: at most 1-2 per Short (`library/lessons/shorts-graphics-restraint.md:14`). Long-form print beats: 15-20 (`library/lessons/motion-graphics-references.md:13`) or 20-25 (`.claude/skills/dan-cinematic-edit/SKILL.md:47`). Vlog explainer: about one beat every 40-60 s (`library/WORKFLOW_360_VLOG.md:177`). Long-form dynamic-text emphasis moments: at most about 5 (`library/lessons/dynamic-text-references.md:10`).

## 6. Graphic types

### 6.1 Full-frame explainer (book-doc kit) — the default
- **For**: a concept, a list, a number, a comparison, a diagram, told on the spoken words. Ep 1 set: adaptation loop, moving finish line (recurring motif), money ladder, smartphone, two sentences side by side, comparison equation, motivation fork, disappearing calendar, agreement contract, "THIS IS YOUR LIFE" (`.claude/skills/dan-book-doc/references/spec.md:34`). Ep 2 briefs: wind split, EVENT → MEANING panels, frames stack on an eye, waveform, ripple rings, layers on REALITY, lens checklist, node chain, 2x2 practice cards (`edits/book-doc-ep2/gfx/GFX_BRIEF.md:37-82`).
- **Structure** (16:9 example `edits/book-doc/gfx/g_hedonic.py`): top-left tracked label (`label("PSYCHOLOGY", 96, 88, …, 24)` + 200 px yellow rule at y 126, `:23`); Archivo term 230/200 px centred (`:25-26`); a panel 1420x400 at (250, 500) with corner ticks and a 4 px yellow top bar, a 5 px yellow quote bar, YU 74 px sentence, BH 92 px yellow key word with a 3 px rule (`:12`, `:16-18`, `:30-32`); a streak; the term block shrinks to .52 and moves up 178 px to make room, 1.0 s `expo.inOut` (`:42`).
- **Shorts version** (`edits/monk-qa/gfx/scenes2.py`): header = Metropolis tracked yellow 32 px + 240 px centred rule 58 px below (`:55-60`); lines = YU caps white with BH lowercase yellow accents at 1.45x size and `text-shadow 0 0 40px rgba(255,227,0,.35)` (`:63-69`); numbered panels with corner ticks, 22 px yellow number and a hairline `rgba(255,227,0,.45)` (`:82-84`); whole layer translated down 230 px (`dy`) and an ambient glow at (476, 860) 1300 px (`:418`).
- **Panel** `.pn`: radius 18, fill `rgba(14,14,14,.92)` + paper_k, shadow `0 22px 60px rgba(0,0,0,.6)`, 1 px inner hairline white .07; `.top` adds a 4 px yellow bar (`edits/book-doc/gfx/kit.py:29-31`). Corner ticks 16x16, 2 px yellow, opacity .9, inset 12 (`:32`, `:85-87`).
- **Breathing frame**: the whole frame keeps moving (ambient push + glow drift) so it never looks frozen; exit cleanly near the end, last ~0.3 s may hold (`edits/book-doc-ep2/gfx/GFX_BRIEF.md:25-26`); the frame is never empty for more than ~1 s (`:32`).

### 6.2 Section divider (replaces chapter cards, 2026-11-20)
- No "CHAPTER N", no number, no invented title; only words he says, each on its spoken word (`library/lessons/faceless-doc-broll-rules.md:18`; `edits/book-doc/gfx/dividers.py:1-3`).
- Spec per divider: roles `pre` (small yellow tracked line), `main` (big YU title + yellow rule), `strike` (yellow line through the title) (`edits/book-doc/gfx/dividers.py:2-11`).
- Layout: tick frame 1420x470 centred (34 px ticks), glow 1000x960, title YU 118 px (scaled down when over 14 characters), rule 3 px at 46 px below with a 16 px yellow glow, pre label 26 px (`edits/book-doc/gfx/g_divider.py:14-29`).
- Motion: camera push 1 → 1.045 over the divider; a light sweep crosses the frame in 0.9 s (`power2.inOut`); ticks snap in from scale 1.8 (0.55 s `expo.out`, stagger .04); title letters on the word −0.05 s (stagger .02, 0.45 s); rule wipes 0.6 s `expo.inOut` at +0.15 s; streak at +0.3 s; tracking relaxes −.03 → −.015em over the whole divider; exit blur 16, scale 1.03, 0.35 s (`g_divider.py:11`, `:36-54`).
- Dan liked the TIME and COMPARISON look (`.claude/skills/dan-book-doc/references/spec.md:36`).

### 6.3 Dynamic text overlay (alpha `.mov`, `g_text.py`)
White YU + yellow BodoniH, Archivo giants, Bodoni 72 quotes; four styles (`edits/book-doc/gfx/g_text.py:1-4`, `:253`). Centred column 1500 px, bottom margin 120 (`:14-15`). Every overlay sits on a radial scrim (`:97-99`), the block pushes 1 → 1.035 (`:111`), exits with a 0.35 s blur-out, shorter (≥ 0.18 s) when the next words follow in under 0.4 s (`:87-93`).

| Style | Type | Size | Position | Entrance | Source |
|---|---|---|---|---|---|
| `big` | YU white set-up + BH yellow key (2 lines if > 1400 px) | 64 (min 44) / 130 (min 90) | block bottom at y 908 | riseIn / zoomY | `g_text.py:119-142` |
| `giant` | Archivo, last line yellow paper texture | ≤ 230, line height .88 | centred y 520, 180x3 rule under | `land` (scale 1.22, blur 18) | `g_text.py:145-167` |
| `quote` | Bodoni 72 italic white, line-2 key words yellow, phrase by phrase | 70 (min 50) | bottom at y 890 | riseIn .55 | `g_text.py:193-216` |
| `stack` | YU 110 white words, last BH yellow | 110 / cap-matched ×1.08 | centred y 560 | riseIn / zoomY | `g_text.py:219-242` |

### 6.4 Kinetic word overlay over the speaker (Shorts, alpha)
- Words before the key in YU white (fit 66), the key word BH yellow up to 180 px with a 50 px glow, the rest below (fit 60); key zooms in on its word −0.06 s, a press 0.45 s later (`edits/monk-qa/gfx/scenes2.py:394-409`).
- Backed by a top-down black gradient pool .55 → .22 → 0 (`:414-416`).

### 6.5 Giant word behind the speaker (montage, Shorts opener)
- Archivo Expanded Black, yellow #FFE300, ink texture mask, blur glow, white-to-yellow wipe, shine, streak, Bodoni-H italic set-up line above (`library/lessons/giant-word-font-archivo.md:12-14`). Behind the head, legible, never hidden by the head (`.claude/skills/dan-masterpiece-edit/references/style-system.md:36-40`); within ~1540 px on 4K long-form, 780-960 px vertical (`:39`).
- Shorts opener (`edits/expand-mind/giant.py:1-7`): YU kicker typed word by word, giant lines slam in on their own word (scale 1.35 → 1 over 0.30 s, blur 12 → 0) (`:122`), world behind darkens and cools, light streak on the first slam, frame punches in on each slam, clears before the first camera switch.
- Lands on the spoken word itself, not the sentence start (`library/lessons/vertical-360-pair-shorts.md:24`) and stays up until the sentence ends (`library/lessons/shorts-playback-and-graphic-timing.md:14`). Dim, set-up line and punch word land within 0.3 s (`library/lessons/long-form-hook-and-sfx-rules.md:18`).

### 6.6 Question opener scene (Q&A / interview Shorts)
- Small lowercase BodoniH italic kicker typed word by word, thin yellow rule, giant yellow Archivo word(s) behind his crown, wide shot of him listening, darkened world (`library/lessons/qa-shorts-question-opener-and-story-graphics.md:11`); questions are high-CTR curiosity lines (`:24`).
- Kicker 84 px, shrinking to fit 680 (min 48) (`edits/expand-mind/qscene.py:46-47`); big line fit 690, max 230 (`:50`); kicker starts 0.16 s, 0.085 s per word, rule +0.05 s growing from centre over 0.45 s, slam +0.22 s after the last kicker word (`:59`, `:104`); block bottom tucked 50 px behind the crown, top never above y 300 (`:43`).
- Current plans use `dur=2.8` (`edits/expand-mind/m2/plan.py:23`, `m3/plan.py:20`, `m4/plan.py:21`).
- Straight cut into the answer: the warm light-leak bloom is off ("no bloom / weird fade into the answer, a clean cut", `qscene.py:124-125`; `library/lessons/interview-shorts-v2-rules.md:15`).

### 6.7 Location / chapter stamp (360 vlogs)
- Icon disc 72 px (#0b0b0b, 2 px yellow border, 40 px yellow icon), yellow print block YU 54 px (padding 12/22/7, radius 6), black sub chip YU 28 px caps, streak; on a soft dark corner radial (1000x330) (`edits/shanghai-wisdom/work/mg2_build.py:121-130`).
- Motion: corner fades 0.35 s, disc popIn 0.45 s, icon draws at 0.1 s, block clip-wipes 0.55 s `expo.out` at 0.12 s, streak at 0.16 s, sub wipes at 0.4 s, 6 px drift, out at dur −0.36; default 3.6 s (`:463-469`). Used as chapter markers (`library/WORKFLOW_360_VLOG.md:178`). Still used on Krabi Temple (2026-12-01, `edits/krabi-temple/work/mg2_krabi.py`).
- Name tag variant: "DAN MEJIA" yellow block YU 76 px with ink mask, pin + "SHANGHAI, CHINA" YU 34 px (`mg2_build.py:132-145`).

### 6.8 Brand chip (any brand Dan names)
- Pill 100 px tall, radius 50, black at 86 %, 1.5 px yellow hairline at 55 %; 72 px logo tile radius 18; YU-Helvetica 40 px white label, -.02em; 3 px yellow underline; ~5 % of frame height, ≤ ~520 px wide; low anchor chip bottom y 1150 or high anchor top y 300; 16:9 is 0.9x (`.claude/skills/dan-brand-callouts/references/design.md:6-14`).
- Motion table, timing (lands on the brand word −0.08 s, holds to sentence end, 1.8-3.2 s; first mention only; max 4 per Short; never with a full graphic, giant word or B-roll card) and the "not slop" checklist: `design.md:16-41`.

### 6.9 Notice line ("Not medical advice")
- Added when a claim touches disease or treatment (2026-11-24, `.claude/skills/dan-masterpiece-edit/references/style-system.md:173`). Temple build: alpha, top-left, thin yellow circled "i" draws in, NOT MEDICAL ADVICE in Archivo white, TALK TO YOUR DOCTOR tracked yellow, 0.6 s de-blur in, "deliberately quiet" (`edits/temple-of-truth/gfx/g_disclaimer.py:1-2`).

### 6.10 Print-style beats (Luang Pi River era, `mg_build.py`) — mostly SUPERSEDED
- Templates: hookfront, hookback, poster, silhouette, arc, chips, map, wave, stack (paper cards), bar, calendar (page flips), spiral, q, title, tags (`tools/cinematic/mg_build.py:203`). Vocabulary from Dan's six reference reels (`library/lessons/motion-graphics-references.md:10`).
- Still valid ideas: giant word behind cut-out, printed lists, calendar flips, wave/timeline diagrams, words on arcs.
- Superseded parts: Bodoni Moda giant (→ Archivo, 2026-11-14), `chips` and `tags` rotated −2/−3° (`mg_build.py:85`, `:175`) (→ banned 2026-11-13), and the whole template set as the default (→ book-doc kit, 2026-11-24).

## 7. Cards

| Card | Size / radius / position | Background | Motion | Source |
|---|---|---|---|---|
| Rounded B-roll card (9:16) | 1036x582 mask, radius 48, overlaid at (22, 620) | the same clip, `boxblur=40:3`, `brightness -0.25, saturation 0.8` | 4 % cosine push inside the card | `edits/expand-mind/build.py:104-117` |
| B-roll card (spec) | "CWID 1037, radius 48, black bg" | black | | `library/lessons/great-wall-shorts-pipeline-v6.md:12` |
| B-roll card (measured from Dan's videos) | ~96 % width, top 19-23 %, 52-62 % tall, radius 40-55 (use 48) | pure black | | `library/TEXT_BLUEPRINT.md:139` |
| Square two-shot card (interview Shorts) | 1036x998, radius 48, overlaid at (22, 412); crop 1122 wide centred between speakers (`SQ_X0 = 381`) | same frame blurred and darkened (as above) | **held still, no push** | `edits/expand-mind/build.py:86-101`; `library/lessons/interview-shorts-v2-rules.md:12-13` |
| Square card (older constant) | 1037x998 at (21, 403), radius 48 | black | | `tools/cinematic/shorts_render.py:18` |
| Foreshadow (flash-forward) card | centred, slightly rounded, soft drop shadow | white mesh/grid | | `library/lessons/360-vlog-framing.md:37` |
| Baked title clip | rounded card, 60 px margins | full-screen grunge mesh | | `library/lessons/great-wall-shorts-pipeline-v6.md:26` |

- Never the 16:9 rounded rectangle for the two-shot; never zoom-cut-zoom inside one shot (`library/lessons/interview-shorts-v2-rules.md:13-14`). No card shorter than ~2 s (`library/lessons/interview-shorts-v2-rules.md:31`).
- Full-screen 9:16 B-roll when the subject fits the vertical crop, else the card (`library/lessons/edit-polish-rules.md:22`). Full-screen B-roll push: 5 % cosine (`edits/expand-mind/build.py:150`); Shorts covers 2-7 % with 0.2 s soft fades (`library/lessons/shorts-broll-covers.md:21`).
- `MIRROR=1` flips and lifts footage (cards, B-roll, cut-outs) only; text and graphics stay readable (`edits/expand-mind/build.py:26-30`).

## 8. Animation vocabulary

All GSAP 3.14.2 on one paused timeline `tl` (`edits/book-doc/gfx/kit.py:42`, `:77`). Times are seconds from the graphic's start.

| Helper | From → to | Duration | Ease | Source |
|---|---|---|---|---|
| `blurIn` | opacity 0, y +22, blur 14 → 0 | .45 | expo.out | `kit.py:43` |
| `fadeIn` | opacity 0 → 1 | .6 | power2.out | `kit.py:44` |
| `popIn` | opacity 0, scale .6, blur 10 → 1 | .55 | back.out(2.0) | `kit.py:45` |
| `zoomIn` | opacity 0, scale 1.25, blur 18 → 1 | .7 | expo.out | `kit.py:46` |
| `out` (exit) | → opacity 0, blur 14, y −10 | .35 | power2.in | `kit.py:47` |
| `dim` | → opacity .28, blur 1.5 | .5 | power2.out | `kit.py:48` |
| `wipe` / `wipeUp` | clip-path inset 100 % → 0 (left→right / bottom→up) | .55 | expo.out | `kit.py:49-50` |
| `grow` (rules, bars) | scaleX 0 → 1 | .6 | expo.inOut | `kit.py:51` |
| `letters` | per glyph: opacity 0, y +34, blur 10; stagger .03 | .5 | expo.out | `kit.py:52` |
| `draw` (strokes) | dashoffset 1 → 0 | .7 | power2.inOut | `kit.py:53` |
| `count` (numbers) | value a → b, thousands separators | caller | power2.out | `kit.py:54-55` |
| `streak` | x0 → x1, scaleX .3 → 1 for 60 %, then fade 40 % | .6 | power2.in / out | `kit.py:56-57`; style `kit.py:38-39` |
| `push` (camera) | scale 1 → 1.05 over the whole graphic | dur | none (linear) | `kit.py:58` |
| `drift` (glow) | x 0 → x, y 0 → −14 | dur | sine.inOut | `kit.py:59` |
| `press` (buttons) | scale .9 in .09 s, back to 1 | .09 + .32 | power2.in, back.out(3) | `kit.py:60` |
| `flash` | opacity → .55 in .06, out .5 | .56 | power2.out | `kit.py:61` |
| `panel_in` | clip from bottom (round 18) + blur 8 → 0 | .6 | expo.out | `kit.py:90-92` |
| `words_in` | per word: opacity 0, y +30, blur 12; stagger .07 | .55 | expo.out | `edits/book-doc/gfx/gx8.py:22-24` |
| `words_on` | each word on its own spoken time, −.06 lead | .55 | expo.out | `gx8.py:62-66` |
| `ambient` | camera push 1 → 1.05; glow x −120 → 140, y 40 → −30, opacity .45 → 1 | dur | sine.inOut | `gx8.py:45-47` |
| `riseIn` / `zoomY` / `land` (text) | y 24 / scale 1.15 / scale 1.22, blur 14-18 → 0 | .5 / .6 / .5 | expo.out | `edits/book-doc/gfx/g_text.py:102-104` |
| 3D card entrance | y 70, scale .86, rotateY −24°, rotateX 8° → rotateY −4°, then sways to +3° | .8 | back.out(1.5), sine.inOut | `edits/book-doc/gfx/g_cta.py:71-72` |
| Cursor click | move .45-.5 s power3.inOut; press scale .82; ring scale .4 → 4.2-4.4, .5-.55 s | | | `edits/book-doc/gfx/v_outro.py:77-88`; `g_cta.py:77-81` |
| Bell ring | rotations 26/−22/17/−12/7/−3/0 over ~.9 s, origin 50 % 10 % | | sine.inOut | `g_cta.py:87-89` |
| Like burst | 10-16 particles, radius 110-180, .6-.7 s | | power3.out | `v_outro.py:102-111`; `g_cta.py:107-110` |
| Text exit, whole frame | opacity 0, blur 16, scale 1.03-1.06 | .3-.5 | power2.in | `g_divider.py:53`; `v_outro.py:114-115`; `scenes2.py:420` |

Rules on top of the table:
- Things enter on their word (blurIn / letters / draw / wipe), hold, and the frame keeps breathing (`edits/book-doc-ep2/gfx/GFX_BRIEF.md:25`).
- Text in-effects allowed on Dan's text: wipe, type, blur, softrise, rise; **no glitch entrance** (`library/lessons/great-wall-shorts-pipeline-v6.md:14`).
- Captions (for reference, not graphics): blur in 6 → 0 over 0.19 s, line grows 2 % while on, key Bodoni settles from 112 %, blur-out 0.22 s (`library/lessons/captions-premium-v5.md:19-22`).
- Brand chips have their own motion table (`.claude/skills/dan-brand-callouts/references/design.md:16-26`).

## 9. Overlays and their opacities

| Layer | Value | Source |
|---|---|---|
| Paper background | `#0B0B0B` + `paper_k.jpg` 1920x1080 | `edits/book-doc/gfx/kit.py:18` |
| Vignette | radial at 50 % / 46 %: clear to 38 %, black .72 at the edge | `kit.py:19` |
| Grain | `paper_k.jpg`, `mix-blend-mode: overlay`, opacity .22, jitters x 14 / y −9 every 0.12 s (`steps(1)`) | `kit.py:20`, `:81` |
| Grain (vlog mg2) | overlay, opacity .18 | `edits/shanghai-wisdom/work/mg2_build.py:36` |
| Glow disc | `rgba(255,227,0,.20)` → 0 at 65 % | `kit.py:21` |
| Text shadow (labels) | `0 4px 18px rgba(0,0,0,.55), 0 1px 3px rgba(0,0,0,.6)` | `kit.py:28` |
| Yellow key-word shadow | `0 10px 30px rgba(0,0,0,.62), 0 3px 8px rgba(0,0,0,.38)` | `g_text.py:139` |
| Scrim behind alpha text | radial, black .55 → .43 (42 %) → .17 (74 %) → 0 | `g_text.py:97-99` |
| Divider light sweep | gradient up to `rgba(255,255,255,.16)` | `g_divider.py:23-24` |
| Explainer over live shot (SUPERSEDED) | shot `gblur sigma 26`, brightness −.20, saturation .55, slight blue | `edits/expand-mind/build.py:174` |
| Film look on montage | `noise=alls=6:allf=t,vignette=PI/6` (Lumpi) / `vignette=angle=0.32,noise=alls=4:allf=t` (current template) | `tools/cinematic/hook3.py:35`; `.claude/skills/dan-masterpiece-edit/scripts/template/full_assemble.py:15` |
| Film-edge marks | `filmedge.png` at .75-.8 | `tools/cinematic/mg_build.py:40`, `:93` |

## 10. Textures

Generated procedurally by `tools/cinematic/textures.py` (seeded, `rng = default_rng(7)`, `:5`), 1920x1080. The book-doc kit links `edits/lumpi-river/mg/chaos/tex/` into every composition as `tex/` (`edits/book-doc/gfx/kit.py:10`, `:138-142`).

| File | What | Generator settings | Applied as | Source |
|---|---|---|---|---|
| `paper_k.jpg` | near-black paper (13,13,12) | grain .75, fibre .25, cloud .55, vignette .65, specks (150,145,130) | `.bg` background; `.grain` overlay .22; panel and card fills | `textures.py:25`; `kit.py:18`, `:20`, `:29` |
| `paper_y.jpg` | yellow paper (255,226,0) | grain .05, fibre .035, cloud .05, vignette .28, specks (70,55,0) | `.yb` yellow blocks/buttons; `.tx` text fill (background-clip text, 900x520) | `textures.py:24`; `kit.py:33`, `:35` |
| `paper_w.jpg` | off-white paper (240,236,225) | grain .035, fibre .03, cloud .04, vignette .25 | `.wb` white tiles (bell, channel pill) | `textures.py:26`; `kit.py:34` |
| `ink.png` | white RGBA ink break-up (holes + dry patches) | noise thresholds 2.0 / 1.15 | CSS mask `.ink` on giant words and name blocks; numpy mask in Shorts giant word / question scene | `textures.py:28-31`; `mg2_build.py:35`; `edits/expand-mind/giant.py:89`; `qscene.py:73` |
| `filmedge.png` | film-edge marks, YU 15 px yellow at 150 alpha ("DAN FREE MIND 5219", "SAMADHI REEL 03") | rows at y 14 and 1050 every 300 px | full-frame overlay at .75 in print beats | `textures.py:33-38`; `mg_build.py:40` |
| `t0-t3.jpg` | 45° halftone stills, yellow ink on (12,12,11), cell 7 | 760x320 from B-roll frames | printed list images | `textures.py:40-53` |
| `sunset.png` | warm radial sunset with a horizontal light band at y 430 | made in `hook3.py` if missing | montage sunset flash, welcome-clip flash in | `tools/cinematic/hook3.py:29-33`; only in `edits/lumpi-river/mg/tex/` |
| `flare_lr.mov` / `flare_rl.mov` | branded anamorphic light streak, ProRes 4444 alpha, 3840x2160, 18 frames | §12 | switch transition, montage line transitions | `edits/temple-of-truth/work/make_flare.py:1-29` |

## 11. Timing rules

1. **Every on-screen word is his exact word, landing on its spoken time.** Times only from the voice-over word times through `Cue(name).at("phrase")` (`edits/book-doc/gfx/kit.py:170-181`; `.claude/skills/dan-book-doc/references/spec.md:33`). A 0.05-0.1 s lead is fine (`edits/book-doc-ep2/gfx/GFX_BRIEF.md:14`). Never invent headings, labels or numbers he does not say (`GFX_BRIEF.md:19-20`).
2. **Start on the word it illustrates**, not on the lead-in sentence; keep Dan on camera until then (`library/lessons/shorts-playback-and-graphic-timing.md:11`). Finish the spoken word and the idea before a graphic beat starts (`library/lessons/vlog-graphics-black-yellow.md:13`).
3. **Never a black wait.** "A black card with only a small kicker line reads as dead air" (`library/lessons/shorts-playback-and-graphic-timing.md:11`). Explainer cards fade up from black: skip the near-black lead (`card_lead`, measured as > 70-luma pixel share) (`library/lessons/vertical-360-pair-shorts.md:14`); alpha overlays are trimmed to 0.3 s before their text (`:16`). The clip must not open on a black first frame or a fade-in (`library/lessons/interview-shorts-v2-rules.md:15`).
4. **Minimum holds.** Docs: full-frame graphics 7 s, dividers and cards 4 s (`MINDUR = {"ch": 4.0, "g": 7.0, "dv": 4.0}`, `.claude/skills/dan-book-doc/scripts/plan.py:29`; "at least 4 s", `library/lessons/faceless-doc-broll-rules.md:15`). Shorts: graphics ≥ 4 s, B-roll ≥ 2.5 s, no sub-second slivers (`library/lessons/qa-shorts-question-opener-and-story-graphics.md:27`). Brand chip 1.8-3.2 s (`design.md:29`). Stamps 3.4-4.2 s (`mg2_build.py:471-477`). Duration = `Cue(name).dur` exactly (`edits/book-doc/gfx/VERTICAL_BRIEF.md:16`).
5. **A text overlay stays until its whole line is spoken** (match the last 1-3 words as a run) (`library/lessons/faceless-doc-broll-rules.md:39-40`). A giant word holds through its sentence (`library/lessons/shorts-playback-and-graphic-timing.md:14`).
6. **Captions vs graphics.** No subtitles while a graphic or dynamic text is on screen (`library/lessons/held-framing-clean-switches.md:16`); captions hide under full-frame explainers (`library/lessons/shorts-captions-centered-synced.md:11`); captions end at a card's start (`library/lessons/vertical-360-pair-shorts.md:19`); they come back the instant the graphic ends, hidden per word, no leftover 1-2 words (2026-12-02, `library/lessons/faceless-doc-broll-rules.md:36-38`).
7. **Visual rhythm in docs**: a visual beat every 4-6 s, a bigger scene change every 2-4 min, a recurring motif (`.claude/skills/dan-book-doc/references/spec.md:16`).
8. **Graphic switches** sit in a real pause (quietest frame within 0.35 s) or exactly on a span join (`library/lessons/interview-shorts-v2-rules.md:31`).

## 12. Transitions

| Transition | Where | Spec | Source |
|---|---|---|---|
| **Sunset flash** | between hook-montage lines (long-form, book-doc) | `sunset.png` full-frame, 0.34 s, alpha fade-out from 0 over 0.32 s, placed on each cut and the cut into the welcome clip; camera click −24 dB at t −0.02 | `.claude/skills/dan-book-doc/scripts/intro.py:16`, `:40-43`, `:85` |
| Sunset flash (masterpiece template) | montage | 0.36 s, alpha in 0.08 s, out from 0.1 s over 0.25 s, starts 0.08 s before the cut; whole hook fades to white over the last 0.12 s | `.claude/skills/dan-masterpiece-edit/scripts/template/full_assemble.py:42-46` |
| **Branded flare streak** | every switch conversation ↔ solo piece (360 conversations); montage lines on Temple r3 | white core + #FFE300 anamorphic glow + warm bloom peaking on the cut frame + amber light-leak edge; 18 frames, cut at frame 9; alternate L→R / R→L; montage copy at alpha .72 | `edits/temple-of-truth/work/make_flare.py:1-23`; `full_assemble.py:127-130`; `hook4.py:178-180` |
| Flare sound | | whoosh whose peak lands exactly on the cut frame, a low sub under it | `library/lessons/held-framing-clean-switches.md:15`; `edits/temple-of-truth/work/full_audio.py:112` |
| Welcome clip in | cut from montage | sunset.png over the welcome clip's first 0.32 s, alpha fade 0.3 s; flare riser peaks on this cut; no SFX over the welcome clip | `template/full_assemble.py:53-55`; `library/lessons/long-form-hook-and-sfx-rules.md:9` |
| End screen in | THANKS FOR WATCHING 2 | 0.3 s fade from white | `template/full_assemble.py:59-61` |
| White time-jump flash | night → morning cut | white at alpha .85, in 0.1 s, out 0.3 s, peak on the cut | `edits/temple-of-truth/work/full_assemble.py:123-126` |
| Question card → answer | Shorts | straight cut; no bloom, no cream fade | `library/lessons/interview-shorts-v2-rules.md:15` |
| Graphic in/out (inside the graphic) | all kit graphics | blur-out exit 0.3-0.35 s; divider light sweep 0.9 s on entry | §8 |
| B-roll | Shorts covers | 0.2 s soft fades + soft whoosh on entry | `library/lessons/shorts-broll-covers.md:21` |
| Whip-blur | reference vocabulary only | "whip-blur transitions between set-ups" | `library/lessons/motion-graphics-references.md:10` |

- Montage sound: Temple r3 (2026-11-25) moved to "one clean sci-fi whoosh into each light-flare transition, one quiet HUD tick as the montage opens; no camera clicks" (`edits/temple-of-truth/work/full_audio.py:97-99`; `library/lessons/held-framing-clean-switches.md:20-21`). The book-doc ep 1 intro still uses sunset flash + camera click (`intro.py:3-4`). See §16.
- Opening SFX on interview Shorts: one simple riser peaking on the key moment; no flare + sub drop + riser stacks (`library/lessons/interview-shorts-v2-rules.md:16`; `edits/expand-mind/build.py:318`, `:370-375`).

## 13. CTA, outro, welcome, end screen

### 13.1 Long-form subscribe + like card (book-doc `g_cta.py`)
- Card 1120x210 at (400, 384), radius 4, yellow hairline; avatar 140 px circle with a 4 px yellow ring; DAN MEJIA YU 66; SUBSCRIBE button 360x104 (yellow paper, YU 36, tracking .1em) → SUBSCRIBED (black paper, yellow text, inset yellow 2 px); bell tile 104 (white paper) with yellow ring arcs; LIKE chip 340x110 at y 708 (`edits/book-doc/gfx/g_cta.py:6-29`, `:46-53`).
- Lead line words land on his words; card 3D-springs in (§8); a sheen crosses at +0.25 s; cursor clicks SUBSCRIBE on "subscribe", bell turns yellow, scales 1.18 then `elastic.out(1,.45)`, rings; LIKE pops on "like", fills yellow, thumb jumps −22°, 16 yellow/white particles (`g_cta.py:69-110`).
- Placement rules: never covers anyone; the whole stack above the heads, on the same textures (`library/lessons/long-form-hook-and-sfx-rules.md:12`). On a 360 conversation: top band, clicks on "like" and "subscribe" (`library/lessons/held-framing-clean-switches.md:30`). Temple variant: one card 992x136 at (48, 40) [avatar | DAN MEJIA | LIKE | SUBSCRIBE | bell] over the outro (`edits/temple-of-truth/gfx/g_cta.py:1-8`).
- Vlog variant (Shanghai, older): ASK ME IN THE COMMENTS pill 600x86 + SUBSCRIBE pill 400x80 at the top, cursor press (`edits/shanghai-wisdom/work/mg2_build.py:535-552`).
- **SUPERSEDED**: guided-meditation CTA "glass cards" (`.claude/skills/dan-guided-meditation/references/spec.md:11`, 2026-11-07) by the 2026-11-16 glass ban and the 2026-11-24 house style.
- Book CTA (docs only): cover straight-on with slow float, THIS ENTIRE SERIES COMES FROM MY BOOK, yellow LINK IN THE DESCRIPTION chip with a down arrow (`edits/book-doc/gfx/g_bookcta.py:1-2`).

### 13.2 Shorts outro (current: `v_outro_a`, 4.0 s)
- Three print-style variations at 1080x1920, 4.0 s, replacing the black `SHORTS OUTRO FOOTAGE.mov`: **a CARD** (logo + ring pulse, WATCH THE FULL EPISODE / on YouTube, channel card, SUBSCRIBE + bell + LIKE row), **b HERO**, **c KINETIC**; safe column x 64-888, y 288-1480 (`edits/book-doc/gfx/v_outro.py:1-9`, `:14`).
- Use **"a"** on every Short, the same outro for a set, no book mention (2026-11-27, `library/lessons/vertical-360-pair-shorts.md:23`; `STATUS.md:509`, `:595`). Builds reference it as `OUTRO = …/v_outro_{}.mp4; OF = 120` (`edits/expand-mind/build.py:12`) with `OUTRO = "a"` (`edits/expand-mind/m2/plan.py:4`).
- Layout of "a": YouTube mark 190 px at y 405 with two ring pulses; WATCH THE FULL EPISODE YU 60; "on YouTube" BH yellow 118; channel card 800x190 at (76, 880), avatar 128, DAN FREE MIND YU 58, MASTER YOUR MIND. LIVE FREE. 21 px tracked; row at y 1120: SUBSCRIBE 470x104, bell 104, LIKE 186x104 (`v_outro.py:119-136`).
- Beats of "a": logo spring 0.08 s (back.out 2.4), words from 0.28 s, card 3D-flip in at 0.72 s, SUBSCRIBE press 1.75 s, bell 1.9 s, LIKE 2.55 s, blur-out exit from 3.5 s (`v_outro.py:138-155`, `:114-115`).
- Sound hits laid by the build: "a" = whoosh 4 Low at 0.05 s (−14), HUD Screen 01 at 1.75 s (−12), Flare two at 2.55 s (−16) (`v_outro.py:16-18`). Music carries on under it, easing to 10 % (`edits/book-doc/shorts/build.py:177`).
- **SUPERSEDED**: the 3.733 s `DAN ESSENTIALS/SHORTS OUTRO FOOTAGE.mov` ("Watch the full episode on YouTube") appended as is (`.claude/skills/dan-shorts-chop/references/spec.md:6`; `.claude/skills/dan-masterpiece-edit/references/style-system.md:10`). Those two files still say 3.7 s; Shorts length math must use 4.0 s now.

### 13.3 Welcome clip and end screen (long-form)
- Order: hook montage 10-13 s → welcome clip from DAN ESSENTIALS (muted, music only) → body → THANKS FOR WATCHING 2 appended as is (`library/lessons/video-structure-intro-outro.md:8`; `.claude/skills/dan-masterpiece-edit/references/style-system.md:9`). Book-doc: 17 s montage + 4.5 s `DAN FREE MIND INTRO MEDITATION TABLE.mp4` (`intro.py:15`, `:31`); ep 2 ships with no montage (`NOMONTAGE=1`, `intro.py:14`).
- End screen: 0.3 s white flash in; music fades over its last ~2 s (`library/lessons/video-structure-intro-outro.md:10`; `library/WORKFLOW_360_VLOG.md:23`, 12.8 s).
- Shorts get no montage and no welcome clip (`library/lessons/video-structure-intro-outro.md:19`).

## 14. Reproduce it

**Toolchain.** HyperFrames CLI renders the HTML/GSAP compositions; Python writes them. The kit calls a pinned npx binary:
`cd gfx/<name> && hyperframes render --format mp4|mov --resolution landscape|portrait --fps 30 --quality delivery --workers 3 --quiet -o ../out/<name>.<ext>` (`edits/book-doc/gfx/kit.py:147-154`). Vlog overlays: `npx --yes hyperframes render --format mov --resolution 4k --fps 30` (`edits/shanghai-wisdom/work/mg2_build.py:579`). GSAP loaded from `cdn.jsdelivr.net/npm/gsap@3.14.2` (`kit.py:77`). Python: `~/.ai-video-editor/venv/bin/python`; ffmpeg `~/.local/bin/ffmpeg`.

**One new explainer (16:9 doc):**
1. Put the words under the graphic in `gfx/cues.json[<name>]` (`dur`, `words` = [word, start, end] from the VO) (`kit.py:170-175`).
2. Write `gfx/g_<name>.py`: `from gx8 import *` (which imports `kit`), `c = Cue("<name>")`, build `body` HTML from kit classes (`.yu .bh .ar .mm .me .pn .rule .glow .streak`, `panel()`, `label()`, `ico()`), `js` from the helpers in §8, every time from `c.at("phrase")` / `times(c, "phrase")`.
3. `write(name, body, js, c.dur)` → `gfx/<name>/index.html` with `fonts/` and `tex/` symlinked (`kit.py:138-145`); `render(name)` → `gfx/out/<name>.mp4`; `stills(name)` → 8-frame contact sheet `gfx/qa/<name>.jpg` (`kit.py:156-165`).
4. Look at the sheet; check exact words, nothing clipped, nothing < 24 px, frame never empty > 1 s (`edits/book-doc-ep2/gfx/GFX_BRIEF.md:30-34`). Never edit `kit.py` or `gx8.py` (`GFX_BRIEF.md:8`).

**Vertical version (9:16):** write `v_<key>.py` (or `g_<name>_p.py`), keep the same `Cue("<original>")`, re-layout in x 64-888 / y 288-1600, run
`cd gfx && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 PATH=$HOME/.local/bin:$PATH python3 v_<key>.py` (`edits/book-doc/gfx/VERTICAL_BRIEF.md:21`; `edits/temple-of-truth/gfx/PORTRAIT_BRIEF.md:16-21`).

**Other builders:**
| Piece | Command / file |
|---|---|
| Dividers | spec in `gfx/dividers.py`, `python3 g_divider.py [dv_name ...]` (`edits/book-doc/gfx/g_divider.py:58-60`) |
| Dynamic text | `py g_text.py [tx_name] [--no-render]`, styles from `cues.json` `style`/`text` (`edits/book-doc/gfx/g_text.py:5-6`) |
| Shorts outro | `cd gfx && GFX_PORTRAIT=1 PATH=$HOME/.local/bin:$PATH python3 v_outro.py [a b c]` (`v_outro.py:9`) |
| Long-form CTA | `python3 g_cta.py` (`edits/book-doc/gfx/g_cta.py:114-115`) |
| Q&A Short story scenes | `scenes2.py nN [name]`, specs in `nN/plan.py` `GFXS` (`edits/monk-qa/gfx/scenes2.py:1-6`) |
| Shorts giant opener / question scene | `giant.py nN`, `qscene.py nN` (`edits/expand-mind/giant.py:1`, `qscene.py:1`) |
| Cards, B-roll, graphic pieces into a Short | `edits/expand-mind/build.py nN pic caps mix asm` (`build.py:1-3`) |
| Vlog explainers + stamps + CTA | `mg2_build.py [--render name,…|all] [--sheet]` (`edits/shanghai-wisdom/work/mg2_build.py:6`); Krabi beats in `edits/krabi-temple/work/mg2_krabi.py` |
| Flare transition | `python make_flare.py` → `full/fx/flare_lr.mov`, `flare_rl.mov` (`edits/temple-of-truth/work/make_flare.py`) |
| Textures | `python tools/cinematic/textures.py` (writes `mg/tex/`) |
| Brand chips | `dan-brand-callouts` skill, `scripts/callout.py` (`.claude/skills/dan-brand-callouts/references/safe-zones.md:27`) |

**Compose.** Opaque graphics replace the picture for their window (`gfx_piece`, `edits/expand-mind/build.py:161-164`); alpha `.mov` overlays are laid with `movie=` + `overlay` in the 4K compose (`edits/temple-of-truth/work/full_assemble.py:121-122`; `library/WORKFLOW_360_VLOG.md:206`). Book-doc compose overlays text `.mov`s per 60 s chunk and asserts frame counts (`.claude/skills/dan-book-doc/references/spec.md:53`).

## 15. Banned list

| Banned | Date | Why (Dan) | Source |
|---|---|---|---|
| Skewed / tilted yellow sticker chips (START SMALL, EIGHT HOURS…), anywhere | 2026-11-13 | "don't look professional" | `library/lessons/shorts-graphics-restraint.md:12` |
| Anything skewed at rest | 2026-11-13 | straighten or remove | `shorts-graphics-restraint.md:13`; chips settle "perfectly straight" (`design.md:20`, `:36`) |
| Filler graphics; long or unclear explainer cards (2019 route card, compare bars) | 2026-11-13 | a plain shot or literal B-roll is better | `shorts-graphics-restraint.md:12`, `:15` |
| Frosted glass info cards; one card template reused everywhere | 2026-11-16 | "the video looks very plain" | `library/lessons/vlog-graphics-black-yellow.md:9`, `:15` |
| Giant-word poster (Bodoni set-up + big word) in vlogs | 2026-11-16 | remove that font and style in vlogs | `vlog-graphics-black-yellow.md:10` |
| Stretched tall Bodoni giant word | 2026-11-14 | client could not read it | `library/lessons/giant-word-font-archivo.md:11` |
| Condensed Bodoni digits | 2026-11-12 | "a 4 looks like a 1" | `library/lessons/shorts-playback-and-graphic-timing.md:12` |
| Full-screen card starting before its word; black card with only a kicker | 2026-11-12 | dead air | `shorts-playback-and-graphic-timing.md:11` |
| Glitch entrances / video glitches | 2026-11-04/05 | not premium | `library/lessons/great-wall-shorts-pipeline-v6.md:14` |
| Glitch, sci-fi scan boxes, corner ticks, marker sweeps on captions | 2026-11-28 | "cartoony", "not premium" | `library/lessons/captions-premium-v5.md:23`, `:27` |
| Cartoonish / childish drawings (head icon + scribble), emoji-like drawings | 2026-11-23 | "cartoonish and childish" | `STATUS.md:555`; `library/lessons/book-doc-graphics-house-style.md:8`; `edits/book-doc-ep2/gfx/GFX_BRIEF.md:23` |
| Single floating 3D icon as a CTA | 2026-11-07 | "weak/childish" | `library/lessons/guided-meditation-format.md:29` |
| Transparent explainers over a blurred shot (Shorts) | 2026-11-23 | not premium | `library/lessons/qa-shorts-question-opener-and-story-graphics.md:23` |
| "CHAPTER N" cards; invented titles or headings | 2026-11-19/20 | the episode title was not his book's title | `library/lessons/faceless-doc-broll-rules.md:18` |
| Subtitles over graphics; blur shadow / halo behind subtitles | 2026-11-25 | "do not overlay the text on each other" | `library/lessons/held-framing-clean-switches.md:16` |
| Caption glow/shadow box | 2026-11-23 | | `qa-shorts-question-opener-and-story-graphics.md:12` |
| Zoom-cut-zoom; the 16:9 rounded rectangle for a two-shot | 2026-11-30 | looks broken | `library/lessons/interview-shorts-v2-rules.md:12-14` |
| Black first frame, fade-in, warm bloom / cream fade into the answer | 2026-11-30 | | `interview-shorts-v2-rules.md:15` |
| Stacked opening SFX (flare + sub drop + riser) | 2026-11-30 | busy | `interview-shorts-v2-rules.md:16` |
| On-screen correction note for a spoken slip | 2026-12-01 | fix it in the audio instead (supersedes the 2026-11-30 "*hell" note) | `library/lessons/interview-shorts-v2-rules.md:32` vs `:20` |
| Montage text parked at the top of the frame | 2026-11-08 | keep his lower-middle position | `library/lessons/long-form-hook-and-sfx-rules.md:8` |
| CTA covering anyone | 2026-11-08 | | `long-form-hook-and-sfx-rules.md:12` |
| Bright SFX on graphics (bells outside the outro, sparkles, pops, chirps, per-caption pops) | 2026-11-08 | dark palette only | `long-form-hook-and-sfx-rules.md:10`; `style-system.md:141` |
| Drawn or AI-generated logos; tilted chips; sponsor-looking chips | 2026-11-20 | slop | `.claude/skills/dan-brand-callouts/references/design.md:35-41` |
| AI tells: purple-blue gradients, neon on black, glow halos, flat saturated backgrounds, Montserrat display titles | teardown | | `library/STYLE_BIBLE.md:166-171` |
| Religious symbols or war imagery in the ep 2 "sound" graphic | 2026-12 | respectful, abstract only | `edits/book-doc-ep2/gfx/GFX_BRIEF.md:27-28` |
| Stick figures | — | no rule found in any source (closest: the "cartoonish" head icon and "emoji-like drawings") | — |

## 16. Contradictions and gaps

1. **Montage transition sound.** Long-form rule = sunset flash + camera click (`library/lessons/long-form-hook-and-sfx-rules.md:9`, 2026-11-08; `.claude/skills/dan-masterpiece-edit/references/style-system.md:42`; book-doc `intro.py:85`). Newer Temple r3 (2026-11-25) = light sun-flare streak + one clean whoosh, no camera clicks (`edits/temple-of-truth/work/full_audio.py:97-99`). The newest rule is the flare version, but the masterpiece template and the book-doc intro still use sunset flash + click. Ask Dan which is the default.
2. **Corner ticks.** Banned on captions (`captions-premium-v5.md:23`, 2026-11-28) but a core part of the approved book-doc panels and dividers (`kit.py:32`, `g_divider.py:18-22`, 2026-11-24). Reading: the ban covers caption/text effects only. Not confirmed by Dan.
3. **Glass.** Banned 2026-11-16, yet Temple `full_gfx.py` still defines a "dark glass card" panel (`edits/temple-of-truth/work/full_gfx.py:40`) and the ep 2 "frames" brief asks for "thin tinted glass layers" (`edits/book-doc-ep2/gfx/GFX_BRIEF.md:51`). Treat as dark paper panels unless Dan approves.
4. **Shorts outro length.** `dan-shorts-chop/references/spec.md:6` and `style-system.md:10` still say the 3.733 s footage; current builds use the 4.0 s `v_outro_a` (`STATUS.md:493`, `:595`).
5. **Square card numbers.** 1037x998 at (21, 403) (`tools/cinematic/shorts_render.py:18`, `style-system.md:54`) vs 1036x998 at (22, 412) (`edits/expand-mind/build.py:92-96`, the newest). B-roll card "CWID 1037" vs mask 1036 wide at (22, 620).
6. **9:16 centring.** `safe-zones.md:18-21` and `VERTICAL_BRIEF.md:14` centre on x 476; 2026-11-22 rule centres on x 540 with 192 px margins via `GFX_SAFE_CENTER` (`shorts-captions-centered-synced.md:15`). Portrait text minimums differ: labels ≥ 34 (`VERTICAL_BRIEF.md:15`) vs ≥ 26 (`PORTRAIT_BRIEF.md:23`, newer).
7. **Question opener hold.** 6-7 s (`library/lessons/interview-shorts-recipe.md:16`, 2026-11-09) vs `dur=2.8` in the newest plans (2026-11-30, `edits/expand-mind/m*/plan.py`). The 2026-11-23 rule only says "long enough to read" (`library/lessons/qa-shorts-question-opener-and-story-graphics.md:17`).
8. **Dividers and captions in Shorts.** "Dividers keep captions" (`shorts-captions-centered-synced.md:12`) vs long-form "hidden while a … divider … is on screen" (`.claude/skills/dan-book-doc/references/spec.md:43`).
9. **Vlog graphics engine.** The house-style rule says build from the book-doc kit, but the 360 vlogs (Krabi, 2026-12-01) still use `mg2_build.py`, its own CSS copy of the same classes, as alpha overlays in the side thirds. The look matches; the code is a fork. `edits/book-doc-ep2/gfx/kit.py` is also an older copy without portrait mode.
10. **Stale skill text.** `dan-cinematic-edit/SKILL.md:44-46` still lists Bodoni Moda giants and "tilted sticker chips"; `style-system.md:70` still lists the sci-fi scan box and marker sweep (both superseded, §15). `library/lessons/` lags memory: the ep 2 review (2026-12-02) and the V3 round (2026-12-01) are only in `library/lessons/faceless-doc-broll-rules.md:35-41` and `library/lessons/interview-shorts-v2-rules.md:29-33`.
11. **Not in the code**: no explicit easing or duration spec exists for the "3D" look beyond the helpers above; no written per-format max graphics count for book-doc Shorts; `library/graphics/index.json` (1,438 measured graphics from Dan's catalogue) is data, not a rule, and was not used for numbers here.
