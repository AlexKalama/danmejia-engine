# Portrait (9:16) ports of the Temple of Truth explainers, for the Temple Shorts

Goal: for each assigned graphic `<name>`, write `gfx/g_<name>_p.py` that builds a NEW HyperFrames composition `<name>_p`
(1080x1920 portrait) telling the same story as `gfx/g_<name>.py` (the approved 16:9 long-form version), and render it to
`gfx/out/<name>_p.mp4` (opaque) or `.mov` (alpha, only if the original is alpha). Never modify the original `g_<name>.py`,
`kit.py`, `gx8.py`, `ovl_dm.py`, `cues.json` or anything in `gfx/out/` other than your own `<name>_p.*` files.

## Why
Dan Mejia's Shorts (1080x1920) reuse the long-form explainers full-screen, opaque, while captions are hidden. Dan judges
graphics hard: premium, black/yellow print style, moving icons and diagrams that tell the story, never cartoonish, never
text-only filler, never skewed, never cluttered. Read `gfx/qa/<name>.jpg` (contact sheet of the 16:9 version) first.

## Mechanics (all in `edits/temple-of-truth/gfx/`)
- Same kit, portrait mode: run with `GFX_PORTRAIT=1 GFX_SAFE_CENTER=1`. In portrait the kit canvas is 1080x1920
  (`kit.CW_, kit.CH_`), and the CSS swaps 1920/1080 (check the `.fs` / `.bg` sizes after the swap: they become 1080x1920).
- `GFX_SAFE_CENTER=1` scales your whole layer by 0.8447 about (888, 288). So **lay out all content inside x 64-888 and
  y 288-1600**: after the scale it lands in x 192-888 (truly centred on x 540, clear of the right-hand social buttons) and
  y 288-1396. Nothing above y 288 (platform top UI). Keep the visual centre of mass around y 750-950 of your layout.
- Timing: use the SAME cue name as the original (`Cue("<name>")`), so every beat lands on exactly the same spoken word and
  the total `dur` is identical. In `cues.json` the times are seconds from the graphic's start. Your composition name is
  `<name>_p` but the cue lookup stays `Cue("<name>")`. Duration of the render must equal the original's `dur`.
- Any SVG/canvas drawn at 1920x1080 must be re-laid out for the tall frame (e.g. stack left/right compare panels vertically,
  put a headline above a diagram, enlarge icons). Text must stay readable on a phone: body words >= 44 px, headline words
  70-130 px in layout space, labels >= 26 px. Use the original's fonts/classes (YU caps, BH yellow accent words, Archivo `ar`
  for big words, Metropolis `me` for digits, `mm` for tracked labels).
- On-screen words must be exactly what the speaker says (they already are in the originals: keep their words).
- Render: `write("<name>_p", body, js, dur)` then `render("<name>_p")` then `stills("<name>_p")` -> `gfx/qa/<name>_p.jpg`.
  Run the script as `cd gfx && GFX_PORTRAIT=1 GFX_SAFE_CENTER=1 /Users/aktorking/.ai-video-editor/venv/bin/python g_<name>_p.py`
  (or python3 if the venv lacks something). Renders take a few minutes; run them in the foreground.
- Reference for good portrait layouts in this same style: `edits/book-doc/gfx/v_*.py` (portrait book-doc explainers Dan approved),
  and their kit usage.

## Check before you finish
1. Look at `gfx/qa/<name>_p.jpg` (8 frames): nothing cut off, nothing outside x 192-888 / below y 288 after the scale, nothing
   overlapping, text readable at phone size, the story reads at a glance, motion on the same words.
2. `ffprobe` the output: 1080x1920, 30 fps, duration = original dur (±1 frame).
3. Fix and re-render until it is clean. Then reply with: output path, duration, one line on the layout, anything you could not do.
