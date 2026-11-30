---
name: danmejia-factory
description: The DanMejia content engine. Learns Dan Mejia's full style from his whole catalogue (YouTube @danfreemind Shorts + long-form, Instagram @danmejia3d) - hooks, pacing, cuts, zooms, captions, graphics, sound design, VFX moves, thumbnails, what scaled and why - into a style library, a linked "mind" and a STYLE_BIBLE, then runs a daily factory of up to 30 pieces for him and for DepthMe.app (chops from long videos, edits of raw takes, DepthMe product pieces, B-roll pieces) through NextWork's ai-editor. Use for "run the engine", "continue", "learn his style", "analyze everything", "what scaled", "make today's content", "make 30 pieces", "chop this", "edit these in Dan's style", "make a DepthMe ad", "thumbnail for this", or any request in this folder about Dan's content. Not for editing the DepthMe app's code.
---

# DanMejia factory

Everything that measures or edits video is NextWork's ai-video-editor, vendored in `vendor/` and
loaded as the `ai-editor` and `creator-teardown` plugins by `.claude/settings.json`. Read their
SKILL.md before running their steps; never re-implement what they do. This skill runs them at
catalogue scale and adds the library, the mind, the bible and the daily batch.

`E` = `py engine.py` (from this folder). Every stage is resumable: re-running only does what is
missing. Long commands run in the background (Bash `run_in_background`); never sit polling.

Where are we? Read `STATUS.md` first (create it if missing) and update it after every phase:
what ran, counts, what failed, what is next. A new session continues from it.

## Phase 0 - Ready (once per PC)

1. `E doctor`. Fix every `FIX` line (run `setup.ps1` if the venv is missing). `optional` lines can wait.
2. Keys, offered once each, never typed in the chat - the user runs these in their own terminal:
   - Gemini (free, strongly recommended - it names fonts, graphics and motion so you never read
     frames): `py engine.py setkey gemini`
   - TypeSafe (Jev clip scoring, ~2 cents a long video): `py engine.py setkey typesafe`
   Always give the user FULL paths from where their terminal is (e.g. `py ads\danmejia-engine\engine.py
   setkey gemini` from the repo root) - a bare `py engine.py` fails from any other folder.
   - Storyblocks: four lines in `.env` (see `.env.example`).
3. Instagram: if `config.json instagram.login` is empty, ask in the question box for the username to
   sign in as. The FIRST `E instagram` must run in the user's own terminal (instaloader prompts for
   the password; never ask for it, never put it on a command line) - tell them the exact command and
   wait. After that the saved session lets `E all` run it unattended. A 429 means stop and retry in
   an hour; never loop on it.
4. Inputs the owner exports (each optional, each makes the analysis truer):
   `sources/instagram_reels.txt` (reel links), `data/instagram_export/` (Meta data export),
   `data/youtube_studio.csv`, `data/instagram_insights.csv`. `START_HERE.md` says how to get each.

## Phase 1 - Learn (the long run)

1. `E all` in the background. It runs: `catalogue` (creator-teardown over EVERY video of every
   source in `config.json`, in that skill's exact order) -> `stats` -> `thumbs` -> `library` ->
   `broll` -> `mind`. Expect hours on the first run (about a minute per video on a laptop CPU,
   much less with a GPU). Rate-limited or crashed? Run it again; finished videos are cached.
   `E catalogue --only danfreemind --limit 20` is a fast first proof before the full run.
2. When it finishes, read (only these; never the raw JSON, transcripts or frames):
   `data/report.md`, `library/styles/<source>/look.md` for each source,
   `library/sound/registry.json`, `library/vfx/catalog.json`, `library/thumbnails/summary.json`.
   You MAY open `library/thumbnails/<kind>_winners.jpg` and `_rest.jpg` - thumbnails are the one
   place pixels are the evidence.
3. Per source, write `creator-teardowns/<source>/teardown.md` with creator-teardown's Step 4
   (template in its references): launch one `video-analyst` agent per winner and per control video,
   all in one message, for the beat maps. Cap a wave at ~12 agents; run waves until done.
4. Write `library/STYLE_BIBLE.md` - the single document a human editor or an agent can make a Dan
   video from. Sections, each with numbers and the n/views behind them:
   **What scaled** (winners vs control per format, growth inflections by month) ·
   **Hooks** (the opening patterns, first-3-seconds word counts, verbatim winner examples) ·
   **Structure** (beat maps with second-marks per format) · **Voice** (sentence length, person,
   recurring phrases; what DepthMe content must NOT copy from his voice) · **Pacing** (cuts/10 s,
   shot lengths, pauses kept) · **Zoom & camera** (punch vs push, scale, eases, pans) ·
   **Captions** (place, size, words per line, case, colours, entrance) · **Graphics** (kinds,
   placement, entrance/exit eases) · **Sound design** (sfx kinds, on-cut share, music level under
   voice, intro beds; point to `library/sound/sfx/<kind>/` samples) · **VFX moves** (point to
   `library/vfx/<move>/`) · **Thumbnails** (face size, text, brightness, winners vs rest) ·
   **Reject list** (moves in the median videos only, and AI tells from the teardown report).
   Measured numbers win over model words; when they disagree, say both.
5. Semantic layer of the mind: one note per recurring hook in `mind/hooks/`, one per topic in
   `mind/topics/`, each linking `[[posts/<platform>_<id>]]` with views. Then tag the B-roll: read
   `library/broll/tag_sheets/sheet_*.jpg` (20 numbered keyframes each; the `.json` beside it maps
   number -> clip id) and write `library/broll/tags.json` as `{clip_id: [tags]}` - concrete nouns
   and moods ("lake", "phone", "sunrise", "calm"). Haiku agents can do sheets in parallel.
6. Build the graph: `/graphify mind` (the graphify skill). Afterwards name the communities
   deliberately - `graphify update` re-clusters and loses hand names.
7. Make Dan's style the editor's default: run creator-teardown Step 3c's blend -
   `py vendor\...\creator-teardown\scripts\editplan.py blend danmejia-mine --from danfreemind --take captions,pace,graphics,entrances,layout,sound`
   (ask which parts in the question box if the user has not said "all"), then
   `py vendor\...\ai-editor\lib\ai_editor\profile.py set` the profile's creators to `danmejia-mine`
   and platform to the target. Every later edit reads it.
8. Publish `data/report.md` + the bible as one private Artifact page and give the link.

## Phase 2 - The daily factory

1. `E day --n 30` writes `out/<date>/plan.md` (lanes from `config.json factory.mix`). Read it.
2. Run the lanes. Each piece is one ai-editor edit folder; the editor's two approvals stay, but
   batched: **wave 1** every cut page together (one approval), **wave 2** every stills sheet
   together (one approval), then render all at once.
   - **clips** (chops): the `ai-editor:clips` skill on each long source with the plan's count. It
     fans out one `clip-editor` agent per clip in one message. Pass `--style
     creator-teardowns/danmejia-mine/style.json`.
   - **edits**: the `ai-editor:start` skill per raw take in `inbox/` (cut -> style-edit). Several
     takes: run their cuts in parallel agents, then their style-edits in parallel agents.
   - **product**: the `ai-editor:product-video` skill on depthme.app with the plan's angle. Its
     brief answers come from the bible (audience, end action "download DepthMe").
   - **broll**: write the script in the bible's hook + structure (DepthMe's voice, not Dan's
     words), get the voice (the user records it, or text-to-speech in a voice the owner consented
     to), cut it with `ai-editor:cut`, and in style-edit's visuals step use
     `E broll-search "<line>"` for each line; `E storyblocks search` when the library has nothing.
     A shot nothing covers goes to `out/<date>/higgsfield_jobs.jsonl` (see `higgsfield/README.md`).
3. Thumbnails for every long-form piece: `E thumbnail <render.mp4> "<2-4 words>"` writes one in the
   bible's thumbnail spec. Check it against `library/thumbnails/long_winners.jpg`.
4. Collect: copy each finished `edits/<name>/render.mp4` with its thumbnail and a caption +
   hashtags (written to the bible's caption pattern) into `out/<date>/pending/<name>/`. Mark the
   piece `done` in `plan.json`. **Nothing is ever posted from here** - the user moves what they
   approve to `out/<date>/approved/` and posts it themselves.
5. Corrections ("captions too small", "less zoom") go to `ai-editor:taste`, so they apply to every
   later piece. Weekly: re-run `E catalogue` (new uploads only), `E stats`, `E mind` and refresh
   the bible's "what scaled".

## Rules

- **Real numbers or nothing.** Every claim about what works cites views and n. "Every winner"
  means no overlap in this sample, never proof.
- **Structure is copied, voice is not** for DepthMe pieces: DepthMe speaks as DepthMe.
- **Every word on screen was said** in that piece (the editor enforces this).
- **Keys never in the chat.** The user saves them in their own terminal.
- **Rights:** chops and edits only from footage the owner has the rights to (Dan's own channels,
  the user's own takes, licensed stock). Music refs in `library/sound/music_ref/` are references
  for the brief, not tracks to reuse - use licensed or the editor's synthesised music.
- **Disk:** check `E doctor`'s free-space line before a full catalogue run.
