# Vertical (9:16) versions of the book-doc graphics, for Shorts

Folder: `/Users/aktorking/Downloads/danmejia-engine/edits/book-doc/gfx`. The landscape graphics `g_<key>.py` (and `g_divider.py` for `dv_*`)
are approved by the client. Make a portrait version of each assigned one as `v_<key>.py` that renders `out/v_<key>.mp4` (1080x1920, 30 fps).
The Shorts play these full-frame while the narrator speaks the same words at the same moments.

## Hard rules
- Copy the original's design exactly: same black paper background, #FFE300 yellow, white, YU-Helvetica / BodoniH / Archivo / Metropolis
  fonts, icons, glow, corner ticks, panels, rules, motion style, eases, and the SAME timing (every element lands on the same spoken word
  through `kit.Cue(<original key>)`, i.e. `Cue("hedonic")`, never re-timed by hand). Same text content, word for word.
- Re-LAYOUT for vertical: stack what was side by side, wrap long lines, make it BIG and readable on a phone.
- Everything important inside the safe box x 64-888, y 288-1150 (the right 192 px hold the like/comment buttons, the top 288 px the
  platform UI, the band y 1180-1500 is reserved for captions). The paper background, vignette and grain still cover the whole frame.
  Text centres on x 476 (use left:64px;width:824px;text-align:center instead of the kit's .cx, which spans the whole width).
  Minimum text size 34 px (labels), body text 44-60 px, titles 90-140 px. Nothing may be clipped at any frame.
- Duration = `Cue(key).dur` exactly (same as the original).

## How
1. Read `kit.py` (helpers: write, render, stills, Cue, ico, ico_in, panel, label, letters, draw, ...) and the original `g_<key>.py`.
2. Write `v_<key>.py`: import kit the same way, build with the same Cue calls, `write("v_<key>", body, js, dur)`, `render("v_<key>")`, `stills("v_<key>")`.
3. Run it with the portrait switch: `cd gfx && GFX_PORTRAIT=1 PATH=$HOME/.local/bin:$PATH python3 v_<key>.py`
   (the switch makes the kit canvas 1080x1920; never edit kit.py, and never run the landscape modules).
4. LOOK at `qa/v_<key>.jpg` with the Read tool (8 stills). Check: readable, nothing clipped, nothing right of x 888 or above y 288 or in
   y 1180-1500, same look as `qa/<key>.jpg` (the landscape stills). Fix and re-render until it is right.
5. Do not touch any other file. Disk is tight: don't keep test renders other than the final `out/v_<key>.mp4`.

Return: the keys done, one line each on how the layout changed, and anything you could not fit.
