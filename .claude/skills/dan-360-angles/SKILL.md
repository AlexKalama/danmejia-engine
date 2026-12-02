---
name: dan-360-angles
description: Multi-angle editing of Dan Mejia's Insta360 360 footage for retention - reads the context of each passage (word-timed transcript, cue words, Dan's tracked direction, what is around him in the sphere), suggests a calm, still angle plan by default (one motivated move per ~20 s, because the editing engine adds captions, graphics and B-roll on top; lively only for hooks and fast Shorts) with 3-5 camera angles per beat to choose from (full body, wide, medium, slow push, pull-out reveal, hero with sky, reverse "what he sees", look at the subject, swing to the subject and back, whip pan, tiny planet, rule of thirds, walking POV), edits the same passage up to 100 ways (recipes: pace x camera x cut, 16:9 or 9:16) as separate versions in the Angle Studio (a sidebar of projects and versions, fixed player with fullscreen, timeline, per-beat angle tiles, background render queue), renders every variation as a quick preview from one decode, lets you pick angles, play the stitched cut with sound, switch the angle of the playing beat live with keys 1-5, cut beats, and stitch a draft or an HQ render; the chosen shots export in reframe.py format for the masterpiece build. Use it whenever the user wants more angles, "different views", "make the 360 more dynamic / lively", "switch the angle", "show what he is looking at", "tiny planet", "whip pan", "choose the shots", "edit the 360 live", asks how the 360 camera framing works, or reviews a 360 vlog that feels static, even if they don't name the skill. The full long-form build stays in dan-masterpiece-edit; this skill decides and previews the angles.
---

# Dan 360 angles: context -> recipes -> Angle Studio -> stitch

**House style:** every look and sound number (captions, text animation, giant word, graphics kit, cards, textures, B-roll, framing, music/SFX levels, encode, QA, banned list) lives in the `dan-house-style` skill (`.claude/skills/dan-house-style/`). Read its SKILL.md before designing anything, and the matching `references/` file before building it. Where this skill and it disagree, the newer dated rule wins.

The 360 camera records everything around Dan; the edit decides where the virtual camera looks, how wide, and how
it moves. This skill makes those choices visible and swappable per beat, so retention comes from a planned rhythm
of angles instead of one stick-selfie view. It runs on the masterpiece pipeline's own camera (`reframe.py`:
face tracking, smoothing, level full-body projection, pan blur), so a picked angle renders identically in the final.

Run everything with the editor venv (`~/.ai-video-editor/venv/bin/python`) and ffmpeg on PATH.
- `scripts/angle_lab.py init`: project setup (beats, cues, sphere sheets -> context.json). Its other commands
  (suggest/previews/serve/stitch on one plan) are the older single-board mode.
- `scripts/studio.py`: **the Angle Studio** (versions, recipes, render queue, server) + `scripts/studio.html`.
- `scripts/recipes.py`: the 100 editing recipes. `scripts/angles.py`: the angle vocabulary (camera maths per angle).
Worked example: `out/angle-lab/shanghai-demo/` (Shanghai clips 02-03, 41 s, 6 preset versions).

## How the framing works (explain this when asked)

1. **Where Dan is:** YuNet finds his face on the 360 frames 4x a second (`track_all.json`); `reframe.camera_path`
   unwraps and smooths it (strangers' faces and stick swings filtered), so every angle knows Dan's yaw/pitch.
2. **What is around him:** `init` renders sphere sheets (the whole equirect frame with a yaw/pitch grid and Dan's
   direction in red). Claude looks at them and writes the points of interest (POIs) into `context.json`.
3. **What he says:** the word-timed transcript splits the passage into beats of 2.4-6 s at word gaps; each beat
   gets cues: `opener` (first beat of a scene), `look` ("look", "see", "wow", named things: lights, street, temple),
   `insight` (realize, perspective, why, always/never...).
4. **The camera:** each angle sets yaw (left/right), pitch (up/down), field of view (zoom) and projection:
   - level stereographic = FULL (head to legs, horizon flat, no stretched hands)
   - rectilinear 112 / 98 = WIDE / MEDIUM
   - stereographic straight down = tiny planet
   Zoom is the field of view: smaller = closer. MEDIUM 98 is the closest clean size of the 5.7K sphere;
   CLOSE is banned, it is blurry.

## Angle vocabulary (scripts/angles.py)

| angle | what the viewer sees | when |
|---|---|---|
| FULL / FULL2 | whole body + place, two scales so FULL-to-FULL cuts read | default, most screen time |
| WIDE 112 | waist up | variety, every splice changes size |
| MEDIUM 98 | closest clean size | a key line |
| PUSH | FULL tightening over the beat | insight, emotional line |
| PULL | MEDIUM opening to WIDE | scene openers, reveals |
| HERO | camera aims above him: sky, lights, rooftops | night skylines, temples, "wow" |
| REVERSE | his heading + 180: what he sees | "look at this" with no named POI |
| LOOK | hard cut to a POI, slow push | named thing in view (needs POI) |
| SWING | Dan -> POI -> Dan in one smooth shot | 4-7 s beats with a cue, keeps Dan on screen |
| WHIP | on Dan, then a fast blurred whip to the POI and hold | transitions, on an SFX hit |
| PLANET | tiny planet, slow spin | openers / scene changes, max 1 per 2 min |
| THIRDS | Dan on a third, place fills the rest | reveals only (breaks the centred rule, Dan decides) |
| AHEAD | direction of travel, no Dan | walking, rides |

## Style: calm by default (Dan, 2026-11-20)

The engine edits on top of the angles (captions on every word, graphics, giant words, B-roll, music and SFX), so
the camera must stay still and beautiful to watch, not busy. "Don't overdo it."
- **calm (default):** beats of 4-8 s; quiet holds alternate FULL / FULL2 (a WIDE now and then); at most one
  motivated move every ~20 s, and only PULL (scene opener), SWING / LOOK (a named thing he points at, with a POI)
  or a gentle PUSH (insight). Never two moves in a row. WHIP, PLANET, REVERSE, THIRDS and HERO are never suggested,
  only offered on the board for Dan to pick. Target 4-9 angle changes per minute, average hold 5-7 s,
  Dan full-body 65-80 %. Shanghai demo: 7 shots in 41 s, 8.7 changes/min, 79 % full body, two reveals.
- **lively (`--style lively`):** beats of 2.4-6 s and a move on every cue, 10-16 changes per minute. Only for hooks,
  intro montages and fast Shorts. The board's ⚡ Livelier button is the same idea, applied by hand.
- Moves are slow and smooth: PUSH tightens gently (hu 2.62 -> 2.25), PULL 100 -> 112, SWING takes 1 s each way and
  holds the subject in the middle, LOOK pushes 94 -> 88. No ghost-blur pans.

Always, in both styles: every splice changes size (the board counts same-size splices in red); never two views
without Dan in a row; Dan centred, horizon flat, no CLOSE; turn the 360 to show what he talks about before
reaching for stock B-roll; keep the camera still where the engine will place a full-screen graphic or giant word.

## Recipes: 100 ways to edit the same passage (scripts/recipes.py)

A recipe is `<pace>-<camera>-<cut>`; every one becomes a version with its own plan, picks and outputs.
- **pace** (beat length + move budget): still 6-10 s / 30 s, calm 4-8 s / 20 s (house default), steady 3.2-6.5 s / 12 s,
  lively 2.4-5 s / 6 s, hyper 1.6-3.5 s / any beat (never two moves in a row).
- **camera** (moves the suggester may use; every angle stays on the board): quiet (sizes only), reveal (PULL, PUSH),
  subject (SWING, PULL, LOOK, PUSH), dynamic (WHIP, SWING, PLANET, PULL, PUSH, LOOK, REVERSE, HERO).
- **cut** (the clipping criterion): full (story order), hook (the highest-scoring beat jumps to the front as a cold
  open), best60 / best30 (top beats in story order up to 60 / 30 s), places (only beats that show or name a place).
  Beat score = 3 (look + subject in view) + 2 insight + 1.5 opener + 1 look + speech energy (words/s).
- 5 x 4 x 5 = 100, each in 16:9 or 9:16 (9:16 versions end in `-v`). Plans are instant (100 in under a second);
  previews are content-hashed in `prev/`, so versions share every identical shot and only new shots render.
- Presets (the Studio's quick row): calm-reveal-full (house), still-quiet-full, calm-subject-full,
  steady-subject-hook, lively-dynamic-best30, calm-reveal-best60. On Shanghai: still-quiet 5 shots 0 moves;
  calm-reveal 7 shots 2 moves; lively-dynamic-best30 30 s 7 shots 4 moves; hyper-dynamic 14 shots 6 moves.

## Order of work

1. **Pick the passage(s)** from the project's EDL or the transcript (`<work>/tx2/<clip>.json`, raw clip seconds).
   Lab folder: `<work>/angles/` normally; `out/angle-lab/<name>/` when another session is rendering in `edits/`.
2. `angle_lab.py init --work <work> --lab <lab> --seg 02:5.3-31.7 --seg 03:0.4-15.3 [--aspect 9:16]`
3. **Context (do not skip):** Read every `lab/sphere/*.jpg`. Write `context.json` `story` (where he is, what happens,
   mood) and `pois`: `{name, clip, t0, t1, yaw, pitch}` from the grid (yaw left -180 .. right +180, pitch up +).
   POIs must be things he talks about or that make the place readable (the lit roof, the street ahead, a sign).
4. **Studio:** `studio.py serve --root out/angle-lab` (background), open `http://localhost:8360` in the browser pane.
   - **Sidebar:** every project under the root with its versions (recipe, length, shots, changes/min, moves, render
     bar, draft/HQ ticks). ＋ Generate versions: quick presets, or pick pace x camera x cut x format chips
     ("Select all 100"), then Generate. CLI: `studio.py make --lab <lab> --recipes calm-reveal-full,... | all [--aspect 9:16]`.
   - **Player** stays fixed on top (the page never scrolls): ▶/Space plays the version's cut with sound; ⏮ ⏭ / ←→
     move by beat; F = fullscreen (falls back to a full-window theater mode where the browser blocks fullscreen),
     with the live switcher strip; Esc leaves it. "follow playhead" keeps the inspector on the playing beat.
   - **Timeline:** one block per beat coloured by size (yellow full body, blue wide, purple medium, green view,
     pink planet), the playhead, a dot on picks still rendering; click a block to inspect / jump.
   - **Inspector:** the beat's words, cues, subject, ✂ cut/keep, and every angle as a tile (hover previews, click
     picks, double-click plays from there). Looking at a beat queues its options for rendering.
   - **Live editing:** while it plays, 1-6 switch the angle of the beat on screen and keep the time; a pick that is
     still rendering keeps the current picture and swaps in when ready. X cuts, R back to the recipe's suggestion,
     [ ] previous / next version, so recipes can be compared in seconds.
   - **Right panel:** recipe description, rhythm vs the pace's target (busy turns red), same-size splices, previews
     ready, outputs, keys, project story, the worker log. On narrow screens it is the ⓘ drawer and the sidebar ☰.
   - Opening a version queues its picks first (playback works within seconds), ◐ All options renders every
     alternative. One worker thread does all rendering and stitching, urgent jobs first.
5. Before showing Dan, look at the picks yourself (play the cut or grab frames): Dan in frame, the subject really in
   LOOK/WHIP/SWING frames, no seam lines, planet upright. `angle_lab.py sheet` still works for single-board labs.
6. **Stitch** a version: ⧉ Draft (picks + continuous audio, 30 ms crossfades at real splices, `versions/<vid>/cut_draft.mp4`)
   or ★ HQ (every pick re-rendered from the 5.7K sphere at 1080p, cached by hash in `hq/`, `cut_hq.mp4`). Both write
   `versions/<vid>/shots_chosen.json` (reframe shot dicts + beat ids) to merge into the masterpiece build's
   `full/shots.json`, where captions, music, SFX and graphics are added. Reordered cuts (hook, best-of) keep their order.

## Pitfalls

- Clip times: `tx2` and shot `a` are seconds inside the raw clip; the export time is `OFF[clip].start + a`.
- POIs drift when he walks: give each POI a `t0-t1` window per sheet, not one yaw for the whole clip.
- The suggester's cue words are English; for other languages add words to `LOOK_WORDS` / `INSIGHT_WORDS`.
- Previews are named by a hash of the shot, so editing `angles.py` makes new files automatically; old ones can be
  deleted from `prev/` (`hq/` the same). Regenerate a version (Generate again) after changing `context.json` pois.
- Every page and data response is `no-store`; only hashed media is cached. Restart `studio.py serve` after editing
  the Python; the HTML reloads with the page.
- The lab never writes in the work folder (no bytecode either); keep it that way while other sessions render there.
- Audio in the lab is the raw export track; the final film uses the cleaned voice from the masterpiece pipeline.
