# Dan Mejia house style: B-roll, framing, cutting, sound, structure, encode, QA, delivery

Handoff spec for Creator OS, 2026-12-02. Every number below is copied from a file and cited as `path:line`.
Nothing here is invented. Where sources disagree, the newest rule wins and the older one is marked **superseded**.

**Citation keys**
- Repo paths are relative to the repo root (`danmejia-engine/`).
- `M/<file>` means `library/lessons/<file>`. These are Dan's dated corrections.
  - Line numbers were taken from Claude's memory copy of each rule; in `library/lessons/` they can be one lower.
- "V3" means the current approved build of the interview Shorts: `edits/expand-mind/`, 2026-12-01. Dan's review of V3 is still pending (`edits/expand-mind/HANDOFF.md:31`).


> **Decided by Dan on 2026-12-02 (overrides this file where they differ):** hook montage = soft sunset flash + quiet camera click; 8-10 well-timed, intentional, soft SFX per Short; Shorts question opener 2.8 s; every Public Sans caption = white, occasional yellow on important words, soft black outline / very soft shadow (book-doc included). See SKILL.md.

## Contents
1. [B-roll](#1-b-roll)
2. [Framing](#2-framing)
3. [Cutting](#3-cutting)
4. [Sound](#4-sound)
5. [Structure per format](#5-structure-per-format)
6. [Encode settings](#6-encode-settings)
7. [QA gate checklist](#7-qa-gate-checklist)
8. [Delivery and naming](#8-delivery-and-naming)
9. [Reproduce it: script map](#9-reproduce-it-script-map)
10. [Superseded rules and open contradictions](#10-superseded-rules-and-open-contradictions)

---

## 1. B-roll

### 1.1 How a clip is chosen
- **Choose by the meaning of the whole passage,** not by a keyword or the single moment (`M/broll-context-and-sound-design.md:8`).
- **It must illustrate what he says** (`M/broll-context-and-sound-design.md:9`):
  - talk about the mind gets cinematic mind footage (brain, neurons, thoughts);
  - meditation gets meditation footage, ideally his own;
  - never random filler. A generic monk walking over a line about judging yourself was rejected.
- **Use literal, positive images** (`M/broll-context-and-sound-design.md:10`):
  - "your body is healthy" gets a happy person jogging toward the camera, not a closed-eye face;
  - gratitude gets someone joyful with arms raised;
  - test: would a viewer with the sound off get the line from this picture?
  - prefer front-facing, smiling, active subjects.
- **Keep the subject centred,** never cropped out, whether the clip is full-screen, in a rounded card or in a long-form (`M/broll-context-and-sound-design.md:8`).
  - V3 finds the face centre automatically with YuNet on 6 frames and crops on it (`edits/expand-mind/build.py:120-146`).
  - The book doc clamps `subject_x` to 0.3-0.7 (`.claude/skills/dan-book-doc/references/spec.md:27`).
- **Book doc:** cinematography beats a literal match. For "rain", use the most cinematic rain shot that fits the thought (`M/faceless-doc-broll-rules.md:13`).
- **Reject these:**
  - near-still clips. Motion 0.13 read as a hung screen (`M/clean-cuts-no-repeats.md:13`).
  - shaky clips, with phase-correlation jitter > 0.5 (`M/guided-meditation-format.md:24`).
  - CGI on black, night or nebula clips (`M/guided-meditation-format.md:24`).
  - cheesy stock acting, visible brand badges, text or watermarks, near-black shots (`.claude/skills/dan-book-doc/references/broll-brief.md:11`, `M/faceless-doc-broll-rules.md:14`).
  - "Media Offline" frames baked into a stock clip. Keep them out with `usable_window_s` (`.claude/skills/dan-cinematic-edit/SKILL.md:88`).

### 1.2 Sources
| Source | Rule | Cite |
|---|---|---|
| Storyblocks (MCP) | Cinematic 4K, horizontal MP4 2160p. Licence only the chosen clip. Clip length ≥ `dur` + 2 s. | `.claude/skills/dan-book-doc/references/broll-brief.md:10-24`; `M/shorts-broll-covers.md:23` |
| Dan's own B-roll, `~/Documents/DAN FREE MIND HUB/DAN BROLL (Drive)/` | Use sparingly, only where he talks about himself or meditation, and prefer it over stock for those moments. Take the steadiest window and keep him centred. | `M/dan-own-broll-folder.md:28-32` |
| Known-good windows in his own B-roll | `E0010017` 9.3-13.8 s (frontal, eyes closed); `A0010046` steady from 4.9 s | `M/dan-own-broll-folder.md:16,21` |
| His own clips in Shorts | End the clip before any camera move or lift | `M/interview-shorts-v2-rules.md:22` |
| 360 vlogs | Turn the 360 camera to the real place. Never use stock of a place he is in. Concept stock only when it can't be mistaken for his location. | `M/360-vlog-framing.md:35`; `library/WORKFLOW_360_VLOG.md:105` |
| Book doc | Storyblocks 4K for the body. Dan's own B-roll only for his intro, the monastery line and the closing. | `.claude/skills/dan-book-doc/references/spec.md:25,28` |
| Movie and anime clips | Part of his style: short and sparing | `M/edit-polish-rules.md:45` |

- The task brief says "Drive videos only for docs". The source note is `M/faceless-doc-broll-rules.md:21`. That line is about **delivery**: long-forms go to `YOUTUBE LONG VIDEOS`, 4K only. It is not about B-roll sourcing. See §10.

### 1.3 Numbers per format
| Format | Count / share | Length | Lead-in | Move | Fades | Cite |
|---|---|---|---|---|---|---|
| Shorts (all) | 1-2 cinematic Storyblocks clips per Short | 3.5-5 s each | lands 0.25 s before its phrase | slow 2-7 % push-in | 0.2 s soft | `M/shorts-broll-covers.md:13,21`; `edits/temple-of-truth/work/shorts/tb.py:158` |
| Shorts, minimum | none under 2.5 s (75 frames, asserted) | first B-roll 5-6 s ("under ~3 s feels like a flash") | | | | `edits/expand-mind/build.py:51`; `M/shorts-playback-and-graphic-timing.md:15` |
| Shorts, full-frame (V3) | | | | 5 % cosine-eased push | | `edits/expand-mind/build.py:150` |
| Shorts, B-roll in rounded card (V3) | 1036x582 at (22, 620), radius 48, over its own blurred frame darkened -0.25 | | | 4 % push | | `edits/expand-mind/build.py:105-116` |
| Shorts V3, measured | 2 B-roll shots per Short, 2.7-5.8 s, 9-19 % of the body | | | | | `edits/expand-mind/m1..m6/plan.py` SHOTS (measured 2026-12-02) |
| Night interview Shorts | B-roll cards 5-30 % of screen time | | | | | `M/night-shorts-framing-measured.md:31` |
| Interview long-form | 14-24 % of runtime (measured); the skill says 15-20 % | | | slow moves | | `M/interview-framing-spec.md:17`; `.claude/skills/dan-cinematic-edit/SKILL.md:51` |
| Guided meditation | ~70 % B-roll | mean ~14 s, holds 7-26 s | hard cuts at phrase gaps | **no zooms on B-roll** | | `.claude/skills/dan-guided-meditation/references/spec.md:35` |
| Book doc | one unique clip per beat; a visual beat every 4-6 s | usable window ≥ dur + 1 s | ~1 s before its line (fast lists ~0.3 s); `lead = min(1.0, 0.22 × previous beat, …)` | 7-9 % in/out/left/right/up, cosine eased | | `.claude/skills/dan-book-doc/references/spec.md:16,26,27`; `.../broll-brief.md:26` |
| 360 long-form | concept B-roll only; cutaways under 0.8 s are dropped | | | | | `edits/shanghai-wisdom/work/full_shots.py:114` |

**Placement and look**
- **Full-screen 9:16 vs card.** Use full-screen when the subject fits a vertical crop. Otherwise use a huge rounded card on black: 96 % wide, top at ~21 %, 52-62 % tall, radius ~48 (`M/edit-polish-rules.md:22`).
  - The measured card is 1037 wide, radius 48; the Luang Pi card is 1037x998 at (21, 403) (`.claude/skills/dan-shorts-chop/references/spec.md:51`).
  - V3 uses 1036x998 at (22, 412) for the two-shot (`edits/expand-mind/build.py:86-98`).
- **Where covers sit in a Short** (`M/shorts-broll-covers.md:20`):
  - clear of explainer cards, truth overlays and the giant word;
  - never over a moment that should show the speaker;
  - **a Short never ends on B-roll.**
- **Entry sound:** a soft whoosh as a cover lands, 0.22 s before it, at -5 dB (`edits/temple-of-truth/work/shorts/tb.py:673-674`).
- **Subtitle legibility on bright clips:** optional soft darkening of the lower frame (`a["low"]`). No boxes (`edits/expand-mind/build.py:151-152`).
- **Never freeze at a clip's end.** If `ss + d > dur - 0.12`, move the start earlier (`edits/expand-mind/build.py:142-143`).
- **Frame rate:** convert 24/25 fps stock with the `framerate` blend, never `fps=30` (`M/guided-meditation-format.md:24`).
  - V3 rule: use `fps=30` only when the source is > 45 fps or ≈ 30 fps; otherwise `framerate=fps=30` (`edits/expand-mind/build.py:148`).
- **Grade:**
  - Shorts V3: `eq=contrast=1.04:saturation=1.06,unsharp=5:5:0.45:5:5:0` (`edits/expand-mind/build.py:25`).
  - Book doc: `eq=contrast=1.07:brightness=-0.012:saturation=0.9:gamma=0.98`, warm highs, S-curve, vignette, grain 3 (`.claude/skills/dan-book-doc/references/spec.md:27`).

### 1.4 Using B-roll to hide problems
Cover these with B-roll (`M/shorts-broll-covers.md:15-19`):
- a rough jump-cut run;
- a 360 frame that lost one person;
- a camera that didn't follow.

Release the B-roll once both people are back in frame and centred.

Dark footage:
- Cover dark, unreadable footage with the lit view ahead, real-place views or his own B-roll. A gamma lift does not rescue black (`library/WORKFLOW_360_VLOG.md:133`; `M/final-qa-before-delivery.md:15`).
- A 1-2 s selfie-stick whip mid-conversation gets a held real-place shot (iPhone) (`M/held-framing-clean-switches.md:27`).
- Guided meditation: cover the joins with B-roll (`.claude/skills/dan-guided-meditation/references/spec.md:16`).

### 1.5 Uniqueness
- **Book doc:** no clip is used twice anywhere, and the intro has its own clips. `shots.py` asserts this (`M/faceless-doc-broll-rules.md:12`; `.claude/skills/dan-book-doc/references/spec.md:23`).
- **Book doc sourcing:** never reuse an id listed in `broll4k/used_stock_ids.json` (`.claude/skills/dan-book-doc/references/broll-brief.md:14`).
- **Guided meditation:** B-roll is never repeated (`.claude/skills/dan-guided-meditation/references/spec.md:35`).

---

## 2. Framing

### 2.1 360 long-form vlog (Insta360, Shanghai recipe)
| Item | Value | Cite |
|---|---|---|
| Default size | FULL, level stereographic, head to feet, **70-80 % of his screen time** | `M/360-vlog-framing.md:33`; `library/WORKFLOW_360_VLOG.md:116` |
| FULL scale | `hu` alternates 2.66 / 2.48; push −0.12 on takes > 4 s, else −0.04 | `edits/shanghai-wisdom/work/full_shots.py:39` |
| FULL cap | `hu` ≤ 2.62 (wider bends into a bowl) | `library/WORKFLOW_360_VLOG.md:318` |
| Size rotation | FULL, FULL, WIDE, FULL, FULL, FULL, MEDIUM, FULL, FULL, WIDE (7:2:1) | `edits/shanghai-wisdom/work/full_shots.py:28` |
| Rect FOVs | WIDE 112°, MEDIUM 98°, **CLOSE never** (blurry); head at 0.36-0.39 | `edits/shanghai-wisdom/work/full_shots.py:9-11`; `M/360-vlog-framing.md:33` |
| Headroom | top 13° above the cap | `edits/shanghai-wisdom/work/reframe.py:126`; `M/360-vlog-framing.md:24` |
| Horizon | always flat. Never tilt a stereographic camera (it curves the horizon). | `M/360-vlog-framing.md:27,33` |
| Follow lag | glide ≤ 28° (FULL) / 14° (rect). Where he is > 22° / 14° off, follow tighter (lag 12 / 8). | `edits/shanghai-wisdom/work/reframe.py:56-57`; `full_shots.py:181-183` |
| Opener | centred from frame one (`tight` 0.35 s), no reveal pan | `full_shots.py:50`; `M/360-vlog-framing.md:58` |
| Picture cuts | in word gaps every ≥ 5 s (≥ 3 s left); every editorial splice changes size | `full_shots.py:87`; `library/WORKFLOW_360_VLOG.md:128-129` |
| Slivers | shots under 12 frames merge into a neighbour | `full_shots.py:173`; `library/WORKFLOW_360_VLOG.md:130` |
| Turns | smooth and fast. Directional blur of half the frame-to-frame travel (only when ≥ 4 px, max 120 px). **Never ghost copies.** | `edits/shanghai-wisdom/work/reframe.py:168-174`; `M/360-vlog-framing.md:34` |
| Frame rate | the source is 30.000 fps, so render at 30 (29.97 dropped a frame every 33 s) | `library/WORKFLOW_360_VLOG.md:35` |
| Looks away from him | ONE held shot, no cuts. Subject centre-left; locked with a drift track smoothed with σ 0.8 s. | `library/WORKFLOW_360_VLOG.md:107-109` |
| Seam | longitude = `atan2(x, z_pitched) + yaw`, wrap after upsampling | `library/WORKFLOW_360_VLOG.md:132` |
| Angle pace (dan-360-angles) | calm default: beats 4-8 s, one motivated move per ~20 s, 4-9 changes/min; lively 10-16/min only for hooks / fast Shorts. SWING 1 s each way, PUSH hu 2.62→2.25, PULL 100→112, LOOK 94→88. PLANET ≤ 1 per 2 min. | `.claude/skills/dan-360-angles/SKILL.md:54-66`; `library/WORKFLOW_360_VLOG.md:139` |

### 2.2 360 conversation (two people: Temple of Truth)
- **No follow-pans.** Hold each shot still on the middle of the subjects' travel. If they drift, make a clean cut to a new held framing at a different size (`M/held-framing-clean-switches.md:13`).
  - The lock splits into separate cuts when drift exceeds 40° (`library/WORKFLOW_360_VLOG.md:314`).
- **Two-shot:** centred on the midpoint of both people, stereo `hu` 2.25-2.6 (`M/held-framing-clean-switches.md:14,39`).
  - A zoom is the two-shot "a little" tighter, at **hu 2.2**.
  - **Never close singles; no face half out of frame** (Temple round 6, 2026-11-26).
  - **Superseded:** the round-4 "hu ~2.1" (`M/held-framing-clean-switches.md:28`).
- **Show the speaker,** not the listener pulling faces. A held single of the speaker is fine if it is not close, e.g. rect 98° (`M/held-framing-clean-switches.md:40`).
- **Dan's solo selfie pieces:** smooth centred follow, stereo FULL `hu` 2.3-2.5, lag ~5° (`M/held-framing-clean-switches.md:26,41`).
  - No synthetic blur (`nb`).
  - No 112° rect, which stretches him.
- **Switch between conversation and a solo insert** (`M/held-framing-clean-switches.md:15-16`; `edits/temple-of-truth/work/make_flare.py:2`):
  - branded yellow/white anamorphic flare, 18 frames, peaking on the cut (frame 9);
  - a whoosh peaking on the cut frame;
  - group the inserts back to back in a real pause, never inside someone's sentence.

### 2.3 Vertical Shorts from 360
| Item | Value | Cite |
|---|---|---|
| Full body | ~75 % of his on-camera time, `hu` 2.62 / 2.40 alternating | `M/360-vlog-framing.md:61-63`; `.claude/skills/dan-shorts-chop/references/spec.md:19` |
| Closer size | head-to-waist `hu` 1.92 (memory) / WAIST 2.05 (spec). Never two in a row, never over 8 s, only while the closer share is under 25 %. | `M/360-vlog-framing.md:63`; `spec.md:19` |
| Under a graphic / giant word | whole body, smaller: `hu` 3.1-3.4, face at 0.50 | `M/360-vlog-framing.md:65`; `spec.md:19` |
| Tracking | `tight` raw follow 0.35 s | `M/360-vlog-framing.md:67` |
| Pair crowds | if spread > 45°, fall back to the long-form lock, `hu` ≥ 2.9 | `edits/temple-of-truth/work/shorts/tb.py:249-252`; `M/vertical-360-pair-shorts.md:13` |
| Pair size range | `hu` clipped 2.45-3.4; pieces > 6 s split at word gaps ≥ 0.12 s so the size changes every 3-6 s | `tb.py:192-197,259` |
| Far apart (> ~50°) | `hufix` 3.3-3.4 at their midpoint | `M/vertical-360-pair-shorts.md:16` |
| Walking / turning | one continuous follow (`merge`), not quick re-framed cuts | `M/vertical-360-pair-shorts.md:26` |

### 2.4 Locked interview, long-form (Luang Pi River)
Measured on Dan's own edits (`M/interview-framing-spec.md:13-18`):
- Always a centred two-shot, window centre x 0.51-0.52. **Never punch in on a single speaker.**
- The crop is anchored to the bottom: centre y 0.53 at zoom 1.08, 0.60 at 1.25, 0.65 at 1.5.
- **Zoom ladder:** 1.05-1.08 / 1.12 / 1.23-1.27 / 1.32-1.38 / 1.41-1.50. Rare emphasis pushes reach 1.6-1.8.
- **Rhythm:** jump cuts between ladder levels every 4-14 s (mean ~8 s).
- **Slow moves:** a slow push of ~1-2 %/s over 5-16 s on ~1 shot in 10.
- **Proxy:** tone-mapped 2560x1440. Crops up to zoom 1.5 stay sharp (`.claude/skills/dan-cinematic-edit/SKILL.md:15`).

### 2.5 Interview / monk Shorts (current: V3, 2026-12-01)
- **One fixed scale per camera per Short.**
  - No zooms, no punch-ins, no zoom-cut-zoom (`M/night-shorts-framing-measured.md:24-25`; `M/interview-shorts-v2-rules.md:14`).
  - A slow push is allowed only on a single uncut B-roll clip.
- **Single-iPhone crop per speaker** (`edits/expand-mind/build.py:16-19`):
  - seated, whole speaker: 846x1504 from y 606, centred on the body, scaled to 1080x1920;
  - full height for openers: 1216x2160.
- **Show only the speaker** (2026-12-01, `M/interview-shorts-v2-rules.md:30`):
  - while Dan talks, only Dan; while the guest talks, only the guest;
  - a reaction is shown only in the rounded **square** two-shot card;
  - **supersedes** "the listener gets full-screen reactions" (`M/interview-shorts-recipe.md:11`, 2026-11-09).
- **Square two-shot card** (`M/interview-shorts-v2-rules.md:13`; `edits/expand-mind/build.py:86-101`):
  - 1036x998, radius 48, over the same frame blurred (boxblur 40) and darkened (−0.25, saturation 0.8);
  - held still;
  - crop centred between the speakers (`SQ_X0` 381; mirrored `1920−381−1122`).
- **Switch points** (`M/interview-shorts-v2-rules.md:31`; `edits/expand-mind/work/snap.py:1-11`):
  - every switch sits in a real pause (quietest frame within ±0.35 s) or exactly on a span join;
  - no card shorter than ~2 s.
- **Two-camera measured targets** (night Shorts, `M/night-shorts-framing-measured.md:21-31`):

| Camera | Face width | Centre x | Face centre y |
|---|---|---|---|
| Close | 0.38-0.41 | 0.50 | 0.36 |
| Wide | 0.22-0.26 | 0.50 | 0.45 |

  - Holds: median 3.5 s (quartiles 2-6 s).
  - 2.2-3.3 cuts per 10 s.
  - 4-12 angle switches per Short.
  - ~3 same-framing jump cuts per Short.
  - V3 plans measure a median hold of 3.9-5.5 s (`edits/expand-mind/m1..m6/plan.py`).
- **All formats:** subject 45-55 % across (`M/edit-polish-rules.md:19`). The face is never covered by text or graphics (`M/night-shorts-framing-measured.md:17`).

### 2.6 Brightening, grade, MIRROR
- **iPhone HLG raw:** tone-map to BT.709 with the `TONE` chain (`edits/expand-mind/build.py:20`):

  `zscale=t=linear:npl=600 … tonemap=mobius:param=0.3:desat=0 … hue=h=8:s=0.88,eq=gamma=0.98`

  Compare the result against QuickLook (`M/guided-meditation-format.md:24`).
- **Dark carved iPhone interiors:** `curves=0/0 0.12/0.24 0.35/0.55 0.7/0.85 1/1` plus saturation 1.2 (`M/held-framing-clean-switches.md:42`; `edits/temple-of-truth/work/full_shots.py:18`).
- **Dark 360 tunnel footage:** gamma lift 1.35 (`M/360-vlog-framing.md:30`; `edits/shanghai-wisdom/work/full_shots.py:166`).
- **360 long-form body grade:** `eq=contrast=1.05:saturation=1.08:gamma=0.985`, warm colorbalance, `unsharp=5:5:0.35` (`edits/shanghai-wisdom/work/full_assemble.py:14`).
- **Film texture:** `vignette=angle=0.32,noise=alls=4:allf=t` (`edits/shanghai-wisdom/work/full_assemble.py:15`).
- **MIRROR=1 (2026-12-01, "a totally new episode"):**
  - Footage only (camera, card, B-roll, cut-outs) is flipped and lifted.
  - Grade becomes `eq=contrast=1.04:saturation=1.06,eq=gamma=1.2:brightness=0.03:saturation=1.07,unsharp…` (`edits/expand-mind/build.py:26-30`).
  - The question opener uses LUT gamma 1/1.2 + 0.03 (`edits/expand-mind/qscene.py:39`).
  - Captions, giant words, graphics and the outro are never flipped (`edits/expand-mind/HANDOFF.md:36-38`).

---

## 3. Cutting

### 3.1 What may be cut
- **THE rule** (Dan, 2026-11-18): only two kinds of cut (`M/clean-cuts-no-repeats.md:27-30`):
  1. a real repeat, keeping the more natural copy;
  2. a long awkward silence, shortened, never to zero.

  No tightening and no dropped clauses. Rhetorical repeats he meant stay (`M/clean-cuts-no-repeats.md:36`).
- **Q&A Shorts also remove** every uh/um, stutter and false start, surgically (`M/qa-shorts-question-opener-and-story-graphics.md:15`).
  - Also cut a speaker's stalling before the answer and Dan's own repeated question (`M/interview-shorts-v2-rules.md:20`).
- **Spoken factual slip (2026-12-01):** fix it in the AUDIO by removing the passage, so only real words in their real order remain. **Never splice words into a new order** (`M/interview-shorts-v2-rules.md:32`; `edits/expand-mind/HANDOFF.md:50`).
  - **Superseded:** the on-screen "*hell" correction note (`M/interview-shorts-v2-rules.md:21`).
- **Long-form edits** cut fillers, true repeats, restarts and false starts. Keep every piece of information, reactions and CTAs (`library/WORKFLOW_360_VLOG.md:78-79`; `.claude/skills/dan-cinematic-edit/SKILL.md:56`).
  - Remove a question when the answer moved on.
  - Where there is no clean silence, keep the filler.
- **Endings:** every Short ends on a complete thought or takeaway (`M/shorts-length-and-curiosity.md:19-21`). A solo insert ends on its closing line (`M/clean-cuts-no-repeats.md:39`).
- **Guided meditation:** keep every pause (`.claude/skills/dan-guided-meditation/references/spec.md:15`).
  - Only fully silent stretches over 12 s are shortened, to 12 s + ¼ of the excess.

### 3.2 Pause lengths
| Format | Rule | Cite |
|---|---|---|
| Long-form (360, interview) | ~0.3 s at sentence ends, 0.16 s at commas, ~0.55 s at a speaker change, never over ~0.75 s | `library/WORKFLOW_360_VLOG.md:76`; `.claude/skills/dan-cinematic-edit/SKILL.md:60` |
| Shorts (civilian, sb.py) | quiet runs over 0.85 s (0.6 s for busy scenes) become ~0.35 s | `.claude/skills/dan-shorts-chop/references/spec.md:12`; `scripts/shanghai/sb.py:49` |
| Shorts (V3) | quiet runs over 0.55 s keep 0.26 s of tail after the word + 0.12 s before the next | `edits/expand-mind/work/cut.py:10,25-26` |
| Re-ordered join | keep a natural breath of ~0.45 s, covered by a flash or dissolve | `M/reorder-joins-clean-voice.md:15` |
| Book doc VO | "…" 1.0 s, "?" 0.9 s, "." 0.72 s, "," 0.45 s, section start 1.4 s | `.claude/skills/dan-book-doc/references/spec.md:19` |

### 3.3 Where the cut sits (frame snapping, energy)
- **Cut on the voice energy, never on Whisper times.**
  - Whisper word ends run 0.1-0.5 s off (`M/clean-cuts-no-repeats.md:13,18`), and 0.3-0.8 s early in the long-form (`library/WORKFLOW_360_VLOG.md:74`).
  - Use 5 ms / 2 ms frames, aiming below -60 dB.
- **360 long-form boundary rule:** energy below floor + 7 dB for at least 80 ms (`edits/shanghai-wisdom/work/edges.py:1-11`). No clean silence means merge the pieces.
- **Sibilant and "-ing" ends** (2026-12-01): set span edges from the 10 ms energy plus the high-frequency share, in true silence (`M/clean-cuts-no-repeats.md:43`). Whisper ends are 0.1-0.3 s early there.
- **Starts:** begin a passage before its first word's energy onset. "So" once sat 0.65 s before Whisper's time (`M/clean-cuts-no-repeats.md:23`).
- **Whole frames:** spans snapped to whole frames, `round(a*30)/30` (`.claude/skills/dan-shorts-chop/references/spec.md:14`; `edits/expand-mind/HANDOFF.md:63`).
- **No replays:** no source time is ever played twice (`M/clean-cuts-no-repeats.md:16`).
- **Join fades:**
  - V3: 20 ms sine fades in place, no overlap (`edits/expand-mind/mq.py:34-41`).
  - Long-form: 30 ms equal-power crossfades only at real splices (`edits/shanghai-wisdom/work/full_voice.py:8-25`).
- **Clean first sample:** the first audio sample of a Short must not land on a word tail. Start in silence with a 20 ms fade (`M/interview-shorts-v2-rules.md:16`; `edits/expand-mind/build.py:349`).

### 3.4 Join audit (every join, every Short)
1. **Energy at both edges** is in a dip (`M/clean-cuts-no-repeats.md:33`). The dip must be ≤ 30 % of the 85th-percentile speech level (`.claude/skills/dan-shorts-chop/references/qa.md:11`).
2. **Splice test** the candidate with the build's own voice and transcribe ~2 s each side (`M/clean-cuts-no-repeats.md:34`).
   - V3 tool: `work/judge.py` with ≥ 5 s of context and `NOP=1` (`edits/expand-mind/work/judge.py:1-2`; `M/whisper-stutter-prompt-false-doubles.md:7`).
3. **Read the join transcript against the source words** (`M/clean-cuts-no-repeats.md:35`).
   - V3 tool: `work/joins.py` lists the removed words and edge energy for every join (`edits/expand-mind/work/joins.py:1-3`).
4. After any cut, transcribe the cut voice and diff it against the source. Every missing non-repeat word goes back in (`M/clean-cuts-no-repeats.md:30`).
5. Re-transcribe the **final mix** around each join. A quiet "okay" only showed up there (`M/clean-cuts-no-repeats.md:43`).
6. Hand-set `fa`/`fb` edges get the same energy check as automatic ones (`M/clean-cuts-no-repeats.md:39`).

### 3.5 Whisper pitfalls
- **Stutter-prompted large-v3 invents doubles** ("I think I think"). Before cutting a flag (`M/whisper-stutter-prompt-false-doubles.md:7-9`):
  - verify it with no prompt;
  - check it in ≥ 5 s of context;
  - read the 10-20 ms energy.

  "Over-cutting is worse than leaving a tiny hesitation." In Krabi, 5 of 7 flagged doubles were inventions (`library/WORKFLOW_360_VLOG.md:342`).
- **Whisper drops** "you know", "yeah" and "like", and mishears names and accents ("breath"→"bread", "breathing"→"breeding") (`M/interview-longform-recipe.md:18`; `M/clean-cuts-no-repeats.md:41`).
- **Low-probability words are suspects:** "just run" at p 0.29 was really "just rot" (`M/clean-cuts-no-repeats.md:37`).
- **Refresh after a spans change:** run `voices.py` so `voice.npy` and `words_out.json` match. The build refuses stale files (`edits/expand-mind/build.py:221-224`; `M/whisper-stutter-prompt-false-doubles.md:10`).
- **Re-ordered or moved lines** must end on a finished thought. Rebuild the join phrases from the raw clean voice, level-matched to the neighbour (`M/reorder-joins-clean-voice.md:13-17`).

---

## 4. Sound

### 4.1 Voice chains
| Chain | Filters | Cite |
|---|---|---|
| Approved generic (`tools/clean_voice.sh`, "I love the quality of the vocals now") | `highpass=70, arnndn mix 0.9, afftdn nr 6 nf -45, deesser i 0.35, EQ 180 Hz −1.5 / 3.2 kHz +2, acompressor −21 dB 2.6:1 att 12 rel 140 makeup 3`, AAC 256k | `tools/clean_voice.sh:9`; `M/video-structure-intro-outro.md:12` |
| 360 per clip (`clean.py`) | mono; light / day / hard: HP 70 / 100×2 / 95×2, RNNoise 0.7 / 0.88 / 0.92, afftdn nr 5 / 9 / 12. EQ: de-ess 0.3, +1.5 @150, −2.5 @360, +2.2 @3.2k, +1 @10k. | `.claude/skills/dan-masterpiece-edit/scripts/template/clean.py:5-12` |
| Dereverb by place | Lebart with dry blended back. Little or none in vehicles ("eaten up"). | `library/WORKFLOW_360_VLOG.md:48-50` |
| 360 long-form levelling (`full_voice.py`) | phrase level to −22 dB (±6 dB, smoothed); downward gate; comp −24 dB 2.2:1; loudnorm I −19 TP −3 LRA 7 | `edits/shanghai-wisdom/work/full_voice.py:38-60` |
| Hook lines | each line −19 LUFS, then comp + loudnorm −19; lines within ~1.5 dB. Quiet ~2.5 s lines get plain gain (`HLIFT`). | `edits/shanghai-wisdom/work/full_audio.py:36-38`; `library/WORKFLOW_360_VLOG.md:162,341` |
| Interview long-form | comp −33 dB 1.9:1 + 14 dB + limiter 0.89, then loudnorm −15.5 TP −1.5 LRA 7 | `tools/cinematic/assemble2.py:61,69` |
| V3 lav clean (`voice_clean.py`) | guest turns +9.5 dB with ramps centred in the gaps; HP 70; RNNoise 0.65; afftdn nr 6 nf −48; de-ess 0.25; EQ +1.2 @150 / −2 @360 / +2 @3.2k / +0.8 @10k; comp −24 dB 2:1 | `edits/expand-mind/work/voice_clean.py:1-41` |
| V3 build (`mix`) | HP 70 + comp −20 dB 2:1 att 12 rel 180. `level_voice`: 50 ms RMS, ~0.45 s window, gain to the median, clamp −7…+9 dB, held through pauses, smoothed 0.25 s. 20 ms fade-in. | `edits/expand-mind/build.py:321-349` |
| Guided meditation | RNNoise 1.0 + afftdn nr 14 nf −50 + de-ess + EQ + comp. Word gate (+0.30 s before / +0.45 s after, 0.2 s ramps). Pull back 0.035 s for the chain delay. | `.claude/skills/dan-guided-meditation/references/spec.md:39` |

- **Evenness rule (2026-11-30):** ride the voice per line, because Dan heard lines fading near the end (`M/interview-shorts-v2-rules.md:18`).
- **Don't over-ride:** a +12 dB ride once over-pushed the voice into the compressor ("trashy") (`library/WORKFLOW_360_VLOG.md:90`).

### 4.2 Music
| Format | Rule | Cite |
|---|---|---|
| Source | Dan's `DAN SOUNDTRAX` (31 tracks), matched to the emotion of the talk | `M/edit-polish-rules.md:20,54` |
| Drum-free | body beds must be drum-free. Scan the whole track in 10 s windows (spectrogram, beat periodicity, HPSS). | `M/long-form-hook-and-sfx-rules.md:18`; `M/interview-longform-recipe.md:10`; `.claude/skills/dan-book-doc/references/spec.md:46` |
| Never absent | Shorts: one track from frame 0 through the outro. Long-form: song 1 = montage + welcome; song 2 from the first body frame to the end. | `M/video-structure-intro-outro.md:21` |
| Shorts level | music LUFS = voice LUFS − 7.5; 0.35 s fade-in; over the outro, eases (cos²) to 10 %, then the last 0.3 s fades to 0 | `edits/expand-mind/build.py:352-357` |
| 360 long-form | hook song −25.5 LUFS (0.5 s in, +3 dB through the welcome, 0.35 s out on the title cut). Beds −29.5 LUFS, start 1.5 s early, 3 s crossfades, loop crossfade 4 s. +4 dB on wordless beats, title and end screen (0.8 s ramps). 2 s fade over the end screen. | `edits/shanghai-wisdom/work/full_audio.py:44-81` |
| Interview long-form | hook MOONLIGHT −23 LUFS; body bed −28.5 LUFS against voice −15.5 (~13 LU under), 0.12 s in, 2.6 s out | `tools/cinematic/assemble2.py:79,84`; `.claude/skills/dan-cinematic-edit/SKILL.md:65` |
| Guided meditation | one track, looped on its steady middle with 2 s crossfades. **No ducking**, ~11 LU under the voice. Runs under the end screen and fades the last ~3 s. | `.claude/skills/dan-guided-meditation/references/spec.md:40` |
| Book doc | one bed per act at −27.5 to −30.5 LUFS, crossfaded in pauses, ducked under the voice, +2.5 dB swells at the turns | `.claude/skills/dan-book-doc/references/spec.md:46` |
| Re-ordered join | the bed enters in a pause with a ~0.4 s fade, never at full level on a first word | `M/reorder-joins-clean-voice.md:16` |

- V3 tracks: Organlight Silences, SOL CHILD, CELESTIAL BEINGS, MOONLIGHT, KISS OF HEALTH, Warm Circuit (`edits/expand-mind/m1..m6/plan.py:5`).

### 4.3 SFX
- **Tame every effect** with `tools/cinematic/sfx_tame.py:3-9`:
  - trim −5 dB;
  - then cap so the peak is ≤ −16 dBFS and the 30 ms RMS is ≤ −25 dBFS.
- **Palette: dark and low.** Glitch, HUD, flare and dark risers, low whooshes, sub drops, reverse sweeps (`M/long-form-hook-and-sfx-rules.md:10`).
  - No bright sounds: bells, sparkles, pops, button chirps.
  - 47 ranked files: `tools/cinematic/sfx_paths.json`.
- **Variety:** never the same sound twice in a row (`M/sfx-variety-no-spam.md:8`). V3 enforces it (`edits/expand-mind/build.py:377-378`).
  - In a montage, any one effect is used 2-3 times at most (`.claude/skills/dan-cinematic-edit/SKILL.md:67`).
- **Timing:** align each effect's loudest moment to its visual hit (`library/WORKFLOW_360_VLOG.md:197`).
- **Long-form intro sounds** (`M/long-form-hook-and-sfx-rules.md:9`; `edits/shanghai-wisdom/work/full_audio.py:95-103`):
  - between montage lines, a sunset flash + one camera click (shutter −2 dB);
  - a flare riser ("Flare two" + "Deep riser two" −3 dB) peaking exactly on the cut into the welcome clip;
  - **no SFX over the welcome clip.**
- **Conversation/solo switch:** a whoosh peaking on the cut frame (`M/held-framing-clean-switches.md:16`).
- **Count in Shorts (rule):** 12-16 per ~85 s Short (`M/sfx-variety-no-spam.md:8`).
  - Dan's references average ~4.2/min, mostly impacts under stressed words, and only 5 % on cuts (`M/sfx-variety-no-spam.md:11`).
  - No per-caption pops and no whoosh on every card.
  - Roles: `.claude/skills/dan-shorts-chop/references/spec.md:56`.
- **Q&A Shorts opening (2026-11-30):** ONE simple riser (`M/interview-shorts-v2-rules.md:17`; `edits/expand-mind/build.py:370-375`):
  - its peak lands on the key spoken moment (the giant word's main line, else the answer's first word);
  - every planned SFX before that moment + 0.6 s is dropped;
  - riser `swoosh-riser-reverb` at −9 dB, peak 1.86 s into the file.
- **V3 counts:** 8-10 planned SFX + 1 riser + 3 outro hits per Short (`edits/expand-mind/m1..m6/plan.py` SFX). See §10.
- **Outro hits** (outro "a", silent video, own hits): whoosh 4 Low @0.05 s −14, HUD Screen 01 @1.75 s −12, Flare two @2.55 s −16 (`edits/book-doc/gfx/v_outro.py:16`).
- **No glitch sounds on jump cuts in 360 Shorts** (2026-11-28). Use a quiet camera click at −13 dB instead (`edits/temple-of-truth/work/shorts/tb.py:668,686`).

### 4.4 Loudness, true peak, limiter
| Output | Integrated | True peak | Limiter | Cite |
|---|---|---|---|---|
| Shorts (V3) | −15 LUFS (2-pass loudnorm, LRA 9) | −1.5 dBTP | `alimiter limit=0.80 att 3 rel 60` | `edits/expand-mind/build.py:381-385` |
| Shorts (Temple / Shanghai) | −15 (±1 gate) | ≤ −1 dBTP gate | limit 0.84 | `tb.py:698`; `.claude/skills/dan-shorts-chop/references/qa.md:30` |
| 360 long-form | ~−15.8 LUFS | ≤ −1.5 dBFS (peaks ~−1.7) | limit 0.89 | `library/WORKFLOW_360_VLOG.md:8,199`; `full_audio.py:125` |
| Interview long-form | ~−18 LUFS | | final limit 0.79 after −1.5 dB | `.claude/skills/dan-cinematic-edit/SKILL.md:64`; `tools/cinematic/assemble2.py:165` |
| Guided meditation | ~−18 to −19 LUFS | | 0.89 | `.claude/skills/dan-guided-meditation/references/spec.md:40`; `edits/awareness/assemble.py:87` |
| Book doc | −16 LUFS (2-pass, LRA 11) | −1.5 dBTP | limit 0.84 (intro join `level=disabled`) | `.claude/skills/dan-book-doc/references/spec.md:48` |
| Re-ordered mixes | | ≤ −1 dBTP | gentle limiter | `M/reorder-joins-clean-voice.md:17` |

---

## 5. Structure per format

| Format | Order and durations | Cite |
|---|---|---|
| **360 long-form vlog** | 1. Hook montage ~10 s: 3 complete-sentence lines, giant word, sunset flash + click between lines, flare riser into the welcome. 2. Welcome clip 4.47 s (134 frames), muted, music only, reads depthme.app. 3. Title 3.6 s (108 frames); the body song starts on its first frame. 4. Body 15-16 min. 5. End screen THANKS FOR WATCHING 2, 12.8 s (384 frames), appended as is; music fades over the last 2 s. | `library/WORKFLOW_360_VLOG.md:17-27`; `edits/shanghai-wisdom/work/full_audio.py:11` |
| **Interview long-form** | 1. Hook ~12 s (3 snippets; people's close shots and two-shot, not stock). 2. Muted welcome clip reading **www.depthme.app** (OUTSIDE WALK / MEDITATION TABLE / ROUND TABLE; not MEDITATE or COOL WALK, which read .com). 3. Title card 3.6 s. 4. Body, opening with the speakers introduced and name tags. 5. THANKS FOR WATCHING 2. CTA card above the heads when "subscribe" is said. | `.claude/skills/dan-cinematic-edit/SKILL.md:28-30`; `tools/cinematic/assemble2.py:15`; `M/held-framing-clean-switches.md:31` |
| **Shorts (civilian / 360)** | Body + Shorts outro. **No montage, no welcome.** 60-90 s total including the outro (Instagram promotion limit); aim for ~62-85 s of content. Ends on a takeaway; curiosity toward @danfreemind. | `M/video-structure-intro-outro.md:19`; `M/shorts-length-and-curiosity.md:16,19-21` |
| **Shorts outro (current)** | Print-style black/yellow `edits/book-doc/gfx/out/v_outro_a.mp4`, 4.0 s, silent, with its own SFX hits. Same outro "a" across a set. **Supersedes** SHORTS OUTRO FOOTAGE.mov (3.733 s). | `M/vertical-360-pair-shorts.md:24`; `edits/expand-mind/build.py:12` (OF = 120 frames); `STATUS.md:493` |
| **Q&A / interview Shorts** | 1. Question opener `qscene` 2.8 s: Dan listening, world darkened, lowercase BodoniH kicker, yellow rule, giant Archivo question behind his crown. 2. **Straight cut** into the answer: no black first frame, no fade, no bloom. 3. Body (answer, strong line first). 4. Outro 4.0 s. V3 lengths: 77.4 / 70.0 / 60.2 / 77.7 / 68.9 / 75.8 s. | `edits/expand-mind/qscene.py:19,125-128`; `M/interview-shorts-v2-rules.md:16`; `edits/expand-mind/HANDOFF.md:29,61` |
| **Guided meditation** | 1. Montage 8-12 s (2-3 VO lines from later; 0.18 s white flash between lines). 2. Welcome MEDITATION TABLE with a 0.12 s white fade-in, muted. 3. Body (~70 % B-roll). 4. CTA timed to "comments"/"subscribe". 5. THANKS FOR WATCHING 2 with a 0.3 s white flash in. | `.claude/skills/dan-guided-meditation/references/spec.md:7-12` |
| **Book documentary** | 1. Hook 17 s: 3 VO lines × 2 fresh 4K shots, sunset flash + click, flare into the welcome. 2. Welcome MEDITATION TABLE 4.5 s, muted. 3. Body: cold open, turn, promise, "Hey, I'm Dan" over his own temple B-roll, then concept / example alternating (ep 1 body 14:52). Body fades in 0.6 s, out 1.6 s. **Ep 2: no montage** (`NOMONTAGE=1`, welcome only). | `.claude/skills/dan-book-doc/references/spec.md:5-16`; `.claude/skills/dan-book-doc/scripts/intro.py:12-18`; `.claude/skills/dan-book-doc/scripts/compose.py:30-31`; `M/faceless-doc-broll-rules.md:41` |

**Graphic and card timing that affects the structure**
- A full-screen card starts on the word it illustrates. Dan stays on camera until then (`M/shorts-playback-and-graphic-timing.md:11`).
- Graphics run ≥ 4 s in Shorts; V3 asserts 120 frames (`edits/expand-mind/build.py:52`).
- Book doc minimums: full-frame graphics 7 s, dividers 4 s (`.claude/skills/dan-book-doc/references/spec.md:35`).

---

## 6. Encode settings

| Output | Video | Audio | Cite |
|---|---|---|---|
| **Short final (current, V3)** | 1080x1920, 30 fps, libx264 `-preset slow -crf 18 -profile:v high -level:v 4.2 -maxrate 10M -bufsize 6M -g 60`, yuv420p, BT.709 tags (`-color_range tv -colorspace/primaries/trc bt709`), `+faststart`, frame count asserted | AAC 256k 48 kHz | `edits/expand-mind/build.py:15,410-414` |
| Short playback gate | measured 1-s peak ≤ 15 Mb/s (V3 measured ≤ 12.1). 14M/28M let B-roll seconds burst to 21 Mb/s. Level 6.2 stalled laptops. | | `M/shorts-playback-and-graphic-timing.md:10`; `edits/expand-mind/HANDOFF.md:30` |
| 360 long-form 4K master | libx264 `medium crf 16 high@5.1 -maxrate 60M -bufsize 120M -g 60 -bf 3 -refs 4`, 30 fps | | `edits/shanghai-wisdom/work/full_assemble.py:12-13` |
| 360 long-form 1080p preview | `scale=1920:1080, crf 19, high@4.2, -maxrate 14M -bufsize 28M`, `+faststart` | AAC 256k | `edits/shanghai-wisdom/work/finish_v2j.sh:32` |
| Book doc 4K | per-chunk `medium crf 18 high level 5.1`, 30 fps, 60 s keyframe-aligned chunks; concat `-c copy` | AAC 320k 48 kHz | `.claude/skills/dan-book-doc/scripts/compose.py:34,57-58` |
| Book doc 1080p review | `scale=1920:1080 crf 17` | copy | `.claude/skills/dan-book-doc/scripts/compose.py:59` |
| Interview long-form | intermediates `crf 16 veryfast`; final `crf 20 medium` | AAC 256k | `tools/cinematic/assemble2.py:13,167` |
| Intermediate pieces | Shorts camera crf 14, card / B-roll / gfx crf 15; 360 shots crf 12 | | `edits/expand-mind/build.py:81,97,157`; `edits/shanghai-wisdom/work/reframe.py:181` |

- On the autopilot server, every encode goes through `$DAN_VENC` (`.claude/skills/dan-shorts-chop/references/spec.md:60`).

---

## 7. QA gate checklist
Run all of it before anything leaves the machine. Report what was measured vs sampled; Dan judges sound and feel (`library/WORKFLOW_360_VLOG.md:237`; `edits/expand-mind/HANDOFF.md:93`).

**Build asserts**
- [ ] Every shot file is 30/1 fps with its planned frame count; `base.mp4` frames = plan; final frames = opener + body + outro (`edits/expand-mind/build.py:195,413-414`; `library/WORKFLOW_360_VLOG.md:141`).
- [ ] No shot under 12 frames; Shorts B-roll ≥ 2.5 s; graphics ≥ 4 s (`edits/expand-mind/build.py:49-52`).
- [ ] Captions and voice are not older than `spans.json` / `words_out.json` (`edits/expand-mind/build.py:221-224,395`).
- [ ] Length: Shorts 60-90 s including the outro (`M/shorts-length-and-curiosity.md:16`).

**Picture**
- [ ] Black and freeze scan: `blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2`; expect 0 and 0 (`library/WORKFLOW_360_VLOG.md:218`).
  - Dark black/yellow cards trip blackdetect, so check the flagged frames (`M/vertical-360-pair-shorts.md:23`).
- [ ] Contact sheet of every shot (first, middle, last), looked at (`library/WORKFLOW_360_VLOG.md:220-228`). Check:
  - subject centred;
  - no head cut;
  - no dark shot;
  - no seam;
  - no sliver;
  - nothing close on a face.
- [ ] Face-at-edge scan: YuNet on 5 stills per shot (`edits/temple-of-truth/work/qa/r6/edgecheck.py`).
- [ ] Every frame of the final scanned for baked-in bad frames (`tools/cinematic/frame_scan.py`).
- [ ] B-roll motion is not near zero; B-roll never runs past its clip end (`M/clean-cuts-no-repeats.md:21`; `M/qa-shorts-question-opener-and-story-graphics.md:28`).
- [ ] Shot vs speaker: no listener single over speech (`edits/expand-mind/work/spkaudit.py`; `!!` flags). The labels are noisy, so judge by meaning.
- [ ] Cut-out mattes aligned (Sobel shift 0) and no halo at the head (`M/interview-shorts-v2-rules.md:23`).
- [ ] Meditation only: diff the captioned body vs the plain body (160x90 mean abs diff > 25 = glitch) (`M/guided-meditation-format.md:28`).

**Words and joins**
- [ ] The three-check join audit on every join (§3.4): `work/joins.py`, `work/judge.py` (NOP=1), `work/en10.py`.
- [ ] Final transcript (`work/final_tx.py`): no doubled words, no fillers left, no dropped info.
  - Verify each flag without the prompt (`edits/monk-qa/work/noprompt.py`).
- [ ] Timing audit: voice sync to the opener length, caption onsets vs voice, uncovered speech, giant-word onsets (`edits/expand-mind/work/timing_audit.py:1-7`).
- [ ] Read every caption line. Re-check odd or low-probability words with large-v3, once without a prompt and once with a domain prompt (`library/WORKFLOW_360_VLOG.md:229`; `edits/temple-of-truth/work/qa/r6/vt.py`).

**Sound**
- [ ] Shorts −15 LUFS ±1, TP ≤ −1.5 (V3), no clipped samples (`edits/expand-mind/HANDOFF.md:30`; `.claude/skills/dan-shorts-chop/references/qa.md:30`).
- [ ] Loudness every 5 s is even, start to end (`edits/expand-mind/work/v2qa.sh:9`).
- [ ] Music audible frame 0 → end; per-second RMS never dips to silence (`.claude/skills/dan-shorts-chop/references/qa.md:30`; `M/guided-meditation-format.md:26`).
- [ ] SFX never the same twice in a row; nothing over the welcome clip.

**Playback**
- [ ] H.264 High, level ≤ 4.2, 1080x1920 30 fps, AAC 48 kHz; peak 1-s bitrate ≤ 15 Mb/s (`edits/expand-mind/work/v2qa.sh:7-8`).

**One-shot V3 runner:** `QA_DIR=… zsh work/v2qa.sh N` runs (`edits/expand-mind/work/v2qa.sh:1-14`):
- the timing audit;
- the joins check;
- profile/level;
- the peak 1-s bitrate;
- loudness every 5 s;
- a 16-frame `strip.jpg`;
- an opener `head.jpg`.

---

## 8. Delivery and naming
- **Never posted automatically.** Finals wait in `out/<date>/pending/` (`CLAUDE.md:14`).
- **Shorts local and Drive name:** `<n> <Title>.mp4`, a running number in delivery order (`M/drive-shorts-naming.md:11-17`):
  - no "S" prefix, no " - ";
  - upload onto Dan's existing names (`rclone lsl` first).
  - **Supersedes** `S<N> - <title>.mp4` (`.claude/skills/dan-shorts-chop/references/qa.md:36`).
  - Build output before renaming: `N<n> - <Title>.mp4` (`edits/expand-mind/build.py:391`).
- **Revisions:** each round goes in a new `<SET> V<n>` subfolder of the set's Drive folder, as `<n> <Title> V<n>.mp4` (`M/drive-revisions-v2-subfolder.md:7`; `edits/expand-mind/HANDOFF.md:52`).
  - Never overwrite earlier versions unless Dan says so.
  - Upload with `rclone mkdir` + `copyto`, then verify sizes with `lsl`.
  - Current example: `gdrive:DAN MEJIA/SHORT CONTENT/LUANG PI PEEM WISDOM SHORTS/LUANG PI PEEM WISDOM SHORTS V3/` (`edits/expand-mind/HANDOFF.md:28`).
- **Long-forms:** `DAN MEJIA/YOUTUBE LONG VIDEOS/<new folder>`, 4K only. SHORT CONTENT is for Shorts only (`M/faceless-doc-broll-rules.md:21`).
  - Book doc revision name pattern: `"... - V3 (4K).mp4"` (`M/faceless-doc-broll-rules.md:41`).
- **360 long-form:** the 4K master and the 1080p preview go to `out/<date>/pending/<NAME>/` (`library/WORKFLOW_360_VLOG.md:241`).
- **Standing permission:** Temple Shorts may be uploaded to `SHORT CONTENT/THE SANCTUARY OF TRUTH WITH ASH SHORTS` (`M/temple-shorts-drive-folder.md:11`).

---

## 9. Reproduce it: script map
| Job | Script |
|---|---|
| Interview / Q&A Short, end to end (V3) | `edits/expand-mind/build.py N pic caps mix asm`; opener `qscene.py N`; giant word `giant.py`; runner `zsh work/rebuild.sh N qscene pic giant caps mix asm` (`edits/expand-mind/HANDOFF.md:56-57`) |
| Re-cut a Short | edit `N/spans.json` (frame-snapped) → `work/remap.py N old_spans.json` → `work/voices.py N` → fix PHRASES → rebuild (`edits/expand-mind/HANDOFF.md:62-67`) |
| Pause / drop / stutter cuts | `edits/expand-mind/work/cut.py`, `work/autocut.py`, `work/edgeaudit.py` |
| Switch snapping, speaker audit | `work/snap.py`, `work/spkaudit.py`, `work/spkwords.py` |
| 360 long-form | `edits/shanghai-wisdom/work/`: `full_edl.py` → `full_voice.py` → `full_plan.py` → `full_shots.py` + `reframe.py` → `render_full.py w W` → `hook4.py` → `full_audio.py` → `full_assemble.py`; QA `qa_sheet.py`, `splice_check.py`, `full_tx.py` |
| 360 angles | `.claude/skills/dan-360-angles/` (Angle Studio) |
| Shorts from a 360 long-form | `.claude/skills/dan-shorts-chop/scripts/shanghai/sb.py`; two-person: `edits/temple-of-truth/work/shorts/tb.py` + `tdefs.py`, `yawtest.py`, `shotpeek.py` |
| Interview long-form | `tools/cinematic/` (`cut2_plan.py`, `voice2.py`, `plan2_shots.py`, `render2.py`, `hook3.py`, `assemble2.py`, `capcheck.py`, `capvote.py`, `frame_scan.py`) |
| Book doc | `.claude/skills/dan-book-doc/scripts/` (`plan.py`, `shots.py`, `render.py`, `mix.py`, `intro.py`, `compose.py`); sourcing brief `references/broll-brief.md` |
| Guided meditation | `edits/awareness/` (`assemble.py`, `shorts_build.py`, `shorts_recap.py`) |
| SFX | `tools/cinematic/sfx_tame.py`, `tools/cinematic/sfx_paths.json`, `tools/sfx_plan.py` (civilian planner) |
| Branded switch flare | `edits/temple-of-truth/work/make_flare.py` |

---

## 10. Superseded rules and open contradictions
**Superseded (newest wins)**
1. **Listener reactions full-screen** (2026-11-09) → **show only the speaker; reactions only in the square card** (2026-12-01).
   - Old: `M/interview-shorts-recipe.md:11`.
   - New: `M/interview-shorts-v2-rules.md:30`.
   - Still stale in `.claude/skills/dan-masterpiece-edit/references/style-system.md:54`, `.claude/skills/dan-shorts-chop/references/spec.md:21`, `references/routes.md:23` and `.claude/skills/dan-cinematic-edit/SKILL.md:79`.
2. **16:9 rounded two-shot card** → **1036x998 square** (`M/interview-shorts-v2-rules.md:13`).
3. **"Every voice splice is a camera/zoom change" in Shorts** → **same-framing jump cuts** (`M/clean-cuts-no-repeats.md:17`; `M/night-shorts-framing-measured.md:49`).
   - 360 long-form still changes size on every splice: format-specific.
4. **SHORTS OUTRO FOOTAGE.mov, 3.733 s** → **`v_outro_a.mp4`, 4.0 s** (2026-11-27).
   - Still used in `.claude/skills/dan-shorts-chop/scripts/shanghai/sb.py:16,668` and named in `.../references/spec.md:6`.
   - `edits/expand-mind/HANDOFF.md:13,61` says "3.73 s outro" while its own build uses 120 frames = 4.0 s.
5. **Encode `-maxrate 14M -bufsize 28M`** → **`10M / 6M`** (2026-11-30).
   - Old: `M/shorts-playback-and-graphic-timing.md:10`.
   - Still 14M in `.claude/skills/dan-shorts-chop/SKILL.md:69`, `references/spec.md:60`, `library/REFERENCES.md:9`, `tb.py:746`, `sb.py:755`, and in the `build.py:3` docstring.
6. **On-screen "*hell" correction note** → **fix the slip in the audio** (`M/interview-shorts-v2-rules.md:21` vs `:32`).
7. **Warm bloom from the question card into the answer** → **straight cut** (`edits/expand-mind/qscene.py:125`). The `qscene.py:10-11` docstring is stale.
8. **Two-shot zoom `hu` ~2.1** (round 4) → **`hu` 2.2** (round 6) (`M/held-framing-clean-switches.md:28` vs `:39`).
9. **Shorts SFX "glitch" in the palette** (`M/sfx-variety-no-spam.md:10`) → **no glitch sounds on jump cuts; quiet camera click instead** (2026-11-28).
   - This rule exists only as a code comment (`edits/temple-of-truth/work/shorts/tb.py:668`), not in memory.

**Open contradictions and gaps (not resolved by a dated rule)**
- **SFX count.** The rule is 12-16 per Short (`M/sfx-variety-no-spam.md:8`; `.claude/skills/dan-shorts-chop/references/qa.md:30`).
  - V3 plans have 8-10 + riser + 3 outro hits, with pre-key effects dropped.
  - "Don't overdo it" (2026-11-30) may imply fewer. Not reconciled.
- **Long-form bed level.** "~13 LU under the voice" (`style-system.md:138`; cinematic SKILL) vs Shanghai code: voice −19 / beds −29.5 = 10.5 LU (`full_voice.py:59`, `full_audio.py:67`).
  - Older note: ~−9.5 dB (`M/edit-polish-rules.md:47`).
- **"Rhythmic" tracks used as beds.** CHERUBIM, DARKEST HOUR and SKY DADDY are labelled rhythmic (`M/interview-longform-recipe.md:10`).
  - Yet Shanghai uses CHERUBIM and SKY DADDY (`full_audio.py:50`), and book doc ep 1 uses DARKEST HOUR and SKY DADDY (`dan-book-doc/references/spec.md:46`). They may be drum-free sections chosen by offset.
- **Stock frame-rate conversion.** The rule is `framerate` for 24/25 fps (V3 follows it).
  - Shanghai `reframe.render_broll` (`reframe.py:180`) and Temple covers (`tb.py:720`) use plain `fps=30`.
- **Head-to-waist size in 360 Shorts.** `hu` 1.92 (`M/360-vlog-framing.md:63`) vs WAIST 2.05 (`spec.md:19`).
- **Turn blur.** "No synthetic motion blur / no ghost-blur pans" (`M/360-vlog-framing.md:34`; `dan-360-angles/SKILL.md:66`) vs the directional half-travel blur kept on fast rect pans (`reframe.py:168-174`).
  - Follows on Dan solo get none (`M/held-framing-clean-switches.md:41`).
- **Shorts loudness.** −15 LUFS in code and QA vs "about −16" in `style-system.md:147` and the `tools/sfx_plan.py:4` docstring.
- **Card geometry.** 1037x998 at (21, 403) in the skills vs 1036x998 at (22, 412) in V3 `build.py`.
- **Missing tool.** `edits/meditation-v2/work/voicematch.py` (cited by `M/reorder-joins-clean-voice.md:14`) does not exist.
- **Missing numbers.**
  - No measured turn speed in °/s exists; only "smooth and fast", SWING 1 s each way, and the lag caps.
  - The task's "Drive videos only for docs" has no B-roll source rule behind it (see §1.2).
- **Stale docstring.** The `edits/expand-mind/build.py:4-5` docstring describes two cameras (CLV/ire); the code uses one locked iPhone (`build.py:16-19`).
