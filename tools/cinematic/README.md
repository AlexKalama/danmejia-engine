# Cinematic toolkit (Dan's print style)
Copied from `edits/lumpi-river/` after the Luang Pi River video. Recipe and rules: `.claude/skills/dan-cinematic-edit/SKILL.md`.

Copy these into a new `edits/<name>/` folder and change only the inputs: raw path and time window (`proxy_chunks.py`, `hook3.py`), the word cut list (`cut2_plan.py`, `extra_cuts.json`), beats and B-roll slots (`plan2_shots.py`), caption fixes (`EDITS` in `captions2.py`), hook lines (`hook3.py`), music (`assemble2.py`). Exclusion zones in `matte_tools.py` (`KILL_WIDE`, `HEADS_WIDE`) are specific to one locked camera position: redraw them for each new room. `dyn_cta_print/` is the textured subscribe card.
