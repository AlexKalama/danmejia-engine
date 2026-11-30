# dan-book-doc scripts

Copied unchanged from `edits/book-doc/` (episode 1, last approved state 2026-11-20). Copy them into `edits/<ep>/` with the same layout (`vo/`, `gfx/`) and run from the episode folder (`references/ep1-walkthrough.md`). Episode 1's content stays in place as the example; rewrite the blocks the walkthrough marks **content**.

| Script | Reads | Writes |
|---|---|---|
| `script.md` | | Dan's ep 1 script (the plan and the VO edit match it word by word) |
| `vo/tx_small.py` | `vo/vo16.wav` | `vo/tx_small.json` (small.en word times, used by `edit.py`) |
| `vo/tx.py` | `vo/vo16.wav` | `vo/tx.json` (large-v3, for reading) |
| `vo/edit.py` | `vo/vo_raw.wav`, `vo/tx_small.json`, `script.md`, `beats.py` | `vo/voice_edit.wav`, `vo/words.json`, `vo/cuts.json` (pauses only) |
| `vo/tx_edit.py` | `vo/edit16.wav` | `vo/tx_edit.json` (check of the edited VO) |
| `beats.py` | | `B` beat sheet, `T` text moments (module) |
| `plan.py` | `script.md`, `vo/words.json`, `beats.py` | `timeline.json`, `gfx/cues.json` |
| `slots.py` | | `SLOTS`: keep / new + brief per B-roll slot (module) |
| `shots.py` | `timeline.json`, `broll4k/manifest_*.json`, Dan's B-roll | `shots.json` (asserts one clip per beat, no gaps) |
| `render.py segs` / `body` | `shots.json`, clips, `gfx/out/` | `seg/<id>.mp4` (4K graded), `body.mp4` |
| `normalize.py` | `seg/` | uniform tags in place, `body.mp4` |
| `caps.py` | `timeline.json` | `caps.ass` |
| `mix.py` | `vo/voice_edit.wav`, `timeline.json`, DAN SOUNDTRAX, SFX | `mix.wav`, `sfx_events.json` |
| `compose.py` | `body.mp4`, `caps.ass`, `gfx/out/*.mov`, `mix.wav` | `chunks4k/`, `out/<NAME> (4K).mp4`, `(1080p).mp4` |
| `intro.py video audio join` | `intro/clips/`, `gfx/out/montage.mov`, VO, essentials | `intro/intro.mp4`, `intro/intro.wav`, `out/<NAME> - V2 (4K).mp4` |
| `qa_sync.py <master> [offset frames]` | the master, `body.mp4`, `shots.json` | stdout: low-match points (drift) |
| `gfx/kit.py` | fonts, lumpi-river paper textures | HyperFrames project per graphic (`write`, `render`, `stills`, `Cue`) |
| `gfx/gx8.py` | | helpers for the later graphics |
| `gfx/g_<name>.py` | `gfx/cues.json` | `gfx/<name>/index.html` → `gfx/out/<name>.mp4|.mov`, `gfx/qa/<name>.jpg` |
| `gfx/dividers.py`, `gfx/g_divider.py` | `DV` spec | the section dividers |
| `gfx/g_text.py` | `timeline.json` texts | dynamic text overlays (alpha) |
| `gfx/g_montage.py` | `timeline.json` | the hook-montage text overlay (`gfx/out/montage.mov`) |
| `gfx/g_chapter.py`, `gfx/g_title.py` | | REJECTED by Dan (chapter cards, invented title); kept only so old plans still import |

The B-roll sourcing brief is `../references/broll-brief.md` (copy it to `broll4k/BRIEF.md`).
