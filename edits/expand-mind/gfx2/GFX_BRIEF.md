# Explainer graphics for the "Expand Your Mind" monk Shorts (1080x1920, 30 fps)

The client is Dan Mejia, a Buddhist monk creator. Each graphic plays full-screen in a vertical Short while his teacher,
the monk Luang Pi Peem, or Dan speaks. The client is strict:
- black/yellow print style with moving premium icons and diagrams that tell the story;
- never cartoonish, never text-only filler, never skewed, never cluttered, never anything cut off;
- no glitch effects.

The first approved graphic of this set is `g_s1_karma.py` (contact sheet `qa/s1_karma.jpg`): a calm vertical fork from a
glowing "YOU" point to a radiant sun (positive) and a cold smoke void (negative). Match its quality and calm.

## Where and how
- Folder: `/Users/aktorking/Downloads/danmejia-engine/edits/expand-mind/gfx2/`. It holds `kit.py` and `gx8.py`; never edit those.
- For a graphic `<name>`, write `g_<name>.py` that builds a HyperFrames composition `<name>`, and render it to:
  - `out/<name>.mp4` (opaque, 1080x1920, 30 fps);
  - `qa/<name>.jpg` (the kit's `stills`).
- Study first: read the code and LOOK at the qa sheets with the Read tool.
  - `gfx2/g_s1_karma.py` + `gfx2/qa/s1_karma.jpg`
  - `/Users/aktorking/Downloads/danmejia-engine/edits/temple-of-truth/gfx/g_storm_p.py`, `g_heart_p.py`, `g_control_p.py`, `g_lion_p.py`, with their `qa/*_p.jpg`
  - `PORTRAIT_BRIEF.md` there: layout rules and how to run.
  - `/Users/aktorking/Downloads/danmejia-engine/edits/book-doc/gfx/v_*.py` and `qa/v_*.jpg`: the approved book-doc portrait explainers.
- Run: `cd /Users/aktorking/Downloads/danmejia-engine/edits/expand-mind/gfx2 && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 PATH=$HOME/.local/bin:$PATH /Users/aktorking/.ai-video-editor/venv/bin/python g_<name>.py`
- Layout (layout space, with GFX_SAFE_CENTER=1):
  - content inside x 64-888, y 288-1600, centred on x 476;
  - nothing above y 288;
  - visual centre of mass around y 700-950.
- Sizes (layout px):
  - headline words 70-130;
  - body 44 or more;
  - labels 26 or more.
- Fonts: kit classes YU caps (white), BH (yellow BodoniH italic accent words), Archivo `ar` for big words, Metropolis `me` for digits, `mm` for tracked labels.
- Timing: `c = Cue("<name>")` reads `gfx2/cues.json` (the spoken words, in seconds from the graphic's start; `c.dur` is the length).
  - Every beat lands on its spoken word via `c.at("phrase")`.
  - The render duration equals `c.dur` (±1 frame).
  - Keep gentle continuous motion so no frame is static; the last word must settle before the end.
- On-screen words must be EXACTLY his words. You may show a shorter phrase he said.
  - Fix obvious mis-transcriptions as noted in the task, e.g. Whisper writes "leave what you sow" for "reap what you sow": show REAP.

## Check before you finish
1. Read `qa/<name>.jpg` (8 stills). Check that:
   - text is readable and nothing is clipped;
   - everything sits inside the safe box (on screen x 192-888, y 288-1396 after the safe-centre scale);
   - nothing overlaps;
   - the story reads at a glance;
   - each beat lands on its word.
2. ffprobe: 1080x1920, 30 fps, duration = `c.dur` (±1 frame).
3. No frozen stretch, including the opening before the first spoken beat. Every ~1 s window needs visible calm motion (drawing strokes, rotating rings, a drifting glow, the slow push from frame 0). Check with
   `/Users/aktorking/.local/bin/ffmpeg -hide_banner -nostats -i out/<name>.mp4 -vf freezedetect=n=0.002:d=1.0 -f null - 2>&1 | grep freeze_start`, which must print nothing.
4. Fix and re-render until clean. Keep only the final render in `out/`.

Reply with: output path(s), duration(s), one line on each layout, anything you could not do.
