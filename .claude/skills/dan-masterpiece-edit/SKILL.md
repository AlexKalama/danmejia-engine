---
name: dan-masterpiece-edit
description: The master recipe for turning a folder of raw videos into a finished Dan Mejia long-form "masterpiece": Insta360 .insv 360 travel vlogs end to end (intake, FlowState export alignment, transcripts, voice clean, word-level edit, 360 virtual camera framing, intro montage with dynamic text and giant word behind cut-out Dan, black and yellow motion graphics, captions on every word, music and dark SFX mix, 4K assembly, QA, delivery, review rounds), built and approved on Shanghai "Everything Has a Checkout Date". Use this whenever the user drops or names a folder of raw clips (.insv, .mp4, .mov), says "make a video / long-form / vlog from these", "edit this trip", "same as Shanghai", "our style", "make it a masterpiece", "continue the edit", asks for a fix round on a long-form ("change the intro line", "center me", "camera should face...", "words cut off at 12:39"), or wants to start a new project in this style anywhere, even if they don't name the skill. It routes interviews and monk conversations to dan-cinematic-edit and keeps guided meditations on their own recipe. Not for DepthMe product ads or non-Dan channels unless the user asks for this style.
---

# Dan masterpiece edit: raw folder to finished long-form

**House style:** every look and sound number (captions, text animation, giant word, graphics kit, cards, textures, B-roll, framing, music/SFX levels, encode, QA, banned list) lives in the `dan-house-style` skill (`.claude/skills/dan-house-style/`). Read its SKILL.md before designing anything, and the matching `references/` file before building it. Where this skill and it disagree, the newer dated rule wins.

Dan has approved this pipeline over six review rounds. Every rule below is something he noticed on screen, so treat each one as a quality gate, not a suggestion. When a rule has a "why", it is in `references/workflow-360.md` §16 or `references/style-system.md`.

What to read, and when:

| File | Read it when |
|---|---|
| `references/workflow-360.md` | **Before any stage.** The full runbook: every stage, the settings, QA, partial rebuilds, and where to fix each kind of note. (Same text as `library/WORKFLOW_360_VLOG.md` in the DanMejia engine.) |
| `references/style-system.md` | Before designing text, graphics, the montage, sound or framing. Dan's whole house style across formats, with numbers. |
| `references/assets.md` | When you need a font, song, SFX, welcome or end clip, B-roll or model, or when setting up on a new machine. |
| `scripts/README.md` | When running anything. The toolkit: one script per stage, with commands and outputs. |

## 1. Route first

Pick the recipe from the footage before anything else:

| Footage | Recipe |
|---|---|
| Insta360 `.insv`, 360 walking or travel vlog | **this skill**, end to end |
| A locked camera interview, podcast or monk conversation | `dan-cinematic-edit` (Luang Pi River print style). Borrow this skill's QA, review loop and delivery |
| A guided meditation | the memory recipe `guided-meditation-format`, with sound and caption checks from here |
| Shorts from a finished long-form | memory `shorts-length-and-curiosity`, `interview-shorts-recipe` / `great-wall-shorts-pipeline-v6` (60-90 s, no montage, Shorts outro) |
| Flat (non-360) vlog | this skill, but skip the 360 stages (§3 steps 3-4, reframe): crop or punch from the 4K frame with the same size ladder and centring rules |

## 2. Start a project

```bash
bash .claude/skills/dan-masterpiece-edit/scripts/new_project.sh <name> "<raw .insv folder>" "<FlowState export .mp4>"
```

```bash
~/.ai-video-editor/venv/bin/python .claude/skills/dan-masterpiece-edit/scripts/doctor.py edits/<name>/work/project.json
```

`new_project.sh` copies the toolkit template into `edits/<name>/work/` and writes `project.json` with every path.
- The template is the Shanghai project. The blocks marked `# PROJECT:` hold Shanghai's content: the paper edit, cutaways, beats, hook lines, music map and clip sets. Replace them for the new trip.
- If the FlowState export doesn't exist yet, ask Dan to export it, with **FlowState on, Direction Lock off, Denoise off**, one 2:1 project of all clips. Meanwhile, do audio, transcripts and the plan.
- Write a `STATUS.md` entry as soon as the project exists, and update it after every phase. A new session continues from it.

## 3. The phases (checkpoints in bold)

1. **Intake.** Order and rename the clips (`NN_D1_<time>`), extract 48 kHz 24-bit audio (`ex48.sh`), and align each clip inside the export by audio cross-correlation (`align_export.py`).
2. **Know the footage.**
   - large-v3 transcripts with a place-name prompt (`tx2.py`).
   - Voice clean (`clean.py`), then dereverb by place (`dereverb_clips.py`). Use it lightly or not at all in vehicles and tunnels.
   - Contact sheets of the sphere.
3. **Face track** (`track.py`, YuNet on wrap-padded equirect) → `track_all.json`.
4. **Plan, and show it to Dan before cutting.** He always asks for a tactical plan of story, editing and sound first.
   - `STORY.md` (paper edit in place order) and `PLAN.md`: hook lines, 360 turns, concept B-roll, graphic beats, music per location, Shorts list, open questions.
5. **Word-level edit** (`full_edl.py`): phrases picked by their words, every boundary in real silence, no information lost. Then the voice (`full_voice.py`).
6. **Picture** (`full_plan.py` → `full_shots.py` → `render_full.py`): Dan centred, FULL body by default, real 360 turns, held composed looks.
   - For angle variety (push, pull, hero, reverse, look, swing, whip, tiny planet), run `dan-360-angles` on the passages first: it previews every angle per beat on a live board, Dan picks, and `shots_chosen.json` merges into `full/shots.json`.
7. **Checkpoint A: a 60-90 s sample** with sound, graphics and captions, before the full render. Wait for Dan's yes.
8. **Intro montage** (`full_hook.py`, `hook4.py all`).
9. **Motion graphics** (`mg2_build.py --render all`), CTA, location stamps.
10. **Captions** (`full_caps.py`) and **mix** (`full_audio.py`).
11. **Assemble** (`full_assemble.py all`, chunks), then the 1080p preview.
12. **QA (every item in workflow §13)**, then deliver to `out/<date>/pending/<NAME>/`.
13. **Review rounds:** map each note to its script (workflow §15). Back up, rebuild only what changed (the `finish_v2j.sh` pattern), QA, redeliver.

Long jobs run in the background: `nohup caffeinate -i ./finish_x.sh > log 2>&1 & disown`, plus one background waiter that greps for the done line. Never sit polling.

## 4. Non-negotiables

These are the ones Dan has caught most often.

- **Sound before picture.**
  - Clean, close voice. Every cut sits in real silence.
  - No clipped word endings, no doubled words, no replayed audio, no leftover breath of a removed word.
  - Music never drops out, and dark SFX are kept tamed.
  - Hook lines sit within about 1.5 dB of each other.
- **Keep the information.** Cut only fillers, true repeats, stutters and false starts. Keep his reactions ("So crazy, bro."), CTAs and complete sentences.
  - Cut dead time when he is busy, but keep the scene.
- **Dan centred, natural proportions, flat horizon.**
  - Full body most of the time.
  - Every splice changes size.
  - No shot under 12 frames, no slow pans that lose him, no pan ghosting.
- **Show the real place** by turning the 360. No stock of a place he is in.
  - A moment that looks away from him (paying, a view) is **one held, composed shot with no cuts**, locked on its subject when the stick drifts. Compose it around any graphic that will sit on top.
- **Intro montage** is three short complete sentences that sound like an intro.
  - Every word is captioned.
  - The giant word sits **behind** his head.
  - A sunset flash and a click between lines, then a flare into the welcome clip, with no SFX over the welcome clip.
- **Graphics explain, they don't decorate.** Black and yellow, moving premium icons, in the side thirds or top band, never over Dan, and only after the spoken idea completes.
- **Captions on every word:** Public Sans Italic, pure white, yellow occasionally on important words, soft black outline / very soft shadow (Dan 2026-12-02). Lint doubles against a second transcript.
- **QA before sending, always:**
  - shot rate and frame asserts
  - black and freeze scan
  - loudness
  - contact sheets
  - re-transcribe around every change
  - look at the frames of every fix
- **Honest report:**
  - Say what you measured and what you sampled.
  - You can't hear the film, so Dan judges sound and feel.
  - If you noticed a risk (a graphic now covering something, a word still disputed), say so.

## 5. Operating rules

- Nothing is ever posted. Finals go to `out/<date>/pending/<NAME>/`: the 4K master and a 1080p preview (high@4.2, maxrate 14M).
- Delete old drafts only when Dan asks, and only the files you can name.
- Before every round:
  - back up the scripts (`bak_<round>_*.py`);
  - snapshot `full/edl.json`, `shots.json` and `chunks.json`;
  - write a candidate final, and replace the delivered file only after its frame count checks out.
- Never edit `vendor/`. Never ask for or paste API keys.
- Licensing new stock or music, or installing new tools, needs Dan's clear yes.
- Check free disk before a full render. 4K masters are about 7.5 GB, and each round needs about 20 GB free.
- Dan's corrections that apply to future videos go into memory and `library/STYLE_BIBLE.md` / `references/style-system.md` the same day. A rule that lives only in a script is lost on the next project.

## 6. When Dan gives notes

1. Restate each note as a concrete change and the script it lives in (workflow §15).
2. If a note is ambiguous between two readings that cost very different work, ask one short question. Otherwise act.
3. Fix, then test-render stills of the exact moment (`qa_sheet.py`, or a 6-8 frame strip) before the long rebuild.
   - For a framing change, check it against any graphic that overlays the shot.
4. Rebuild only what changed, run QA, redeliver, and append the round to `STATUS.md`. Then answer with:
   - what changed, at which timestamps;
   - the QA numbers;
   - anything you couldn't do and why.
