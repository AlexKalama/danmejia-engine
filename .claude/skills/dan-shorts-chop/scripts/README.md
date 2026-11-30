# dan-shorts-chop scripts

```
scripts/
  shanghai/        the approved Shanghai Shorts builder, copied from edits/shanghai-wisdom/work/shorts/ (2026-11-19)
  bundle/          the Dan Autopilot render-bundle kit (shared by dan-guided-meditation and dan-book-doc)
```

## shanghai/ (copy into `edits/<name>/work/shorts/` of a masterpiece project)

Changes from the originals: the work folder comes from the file's location (or `DAN_WORK`) instead of the Shanghai path; `sb.py` falls back to a flat yaw when Shanghai's tunnel file `full/qa/clip12_tunnel_yaw.json` is missing; and (2026-11-20, user's request) `sb.py` keeps every caption, graphic and the giant word inside the social safe box (`SAFE_*`, `CX` = 476), frames Dan slightly lower under graphics (FULLG 0.54, BEAT 0.56), and has a `brands` stage (skill dan-brand-callouts) whose chips `asm` overlays and `mix` gives one quiet HUD select each. Everything else is the approved code.

| Script | What it does | Command (from `work/`) |
|---|---|---|
| `sdefs.py` | The slate: one dict per Short (`title`, `pieces`, `cuts`, `beats`, `giant`, `emph`, `music`, optional `squeeze`). Shanghai S1-S6 stay in place as the example. | edited, imported |
| `sb.py` | The builder. Stages: `edl` (segments from the long-form EDL, silences over 0.85 s squeezed) → `voice` (long-form chain, 30 ms crossfades) → `shots` (vertical virtual camera plan, content-hashed) → `render` (`base.mp4`, frame asserts) → `faces` (YuNet boxes every 5th frame) → `gfx` (long-form `mg2_build` beats re-timed, crop boxes) → `caps` (`caps.ass`, `units.json`, word times from the Short's own voice) → `giant` (Archivo word behind BiRefNet cut-out Dan → `giant.mp4`) → `brands` (real-logo chips when Dan names a brand → `brands/c<k>.mov`) → `mix` (voice + one track through the outro + 12-16 tamed SFX → `mix.wav`) → `asm` (base + giant + graphics + captions + film + outro + mix → `shorts/S<N> - <title>.mp4`, level 4.2 / 14M). | `$P shorts/sb.py N edl,voice` ... or `all` |
| `run_s.sh` | One Short with a log line `SHORT-N-DONE`. Default stages `shots,render,caps,giant,mix,asm`. | `zsh shorts/run_s.sh N [stages]` |
| `chain.sh` | Several Shorts one after another; failures are logged and the chain moves on; ends with `CHAIN-DONE`. | `zsh shorts/chain.sh shorts/chainA.log 1:all 2:caps,asm` |
| `qa.sh` | 12-frame contact sheet, black/freeze scan, loudness → `shorts/sN/qa.txt`, `sheet.jpg`. | `zsh shorts/qa.sh N` |
| `qa2.py` | Full QA → `shorts/sN/qa2.json` (black, flash frames, held runs, weak captions, LUFS, peak, clipping, voice gaps). | `$P shorts/qa2.py N` |
| `txcheck.py` | large-v3 transcript of any cut voice, one sentence per line (join audit). | `$P shorts/txcheck.py a16k.wav` |
| `stills.py` | First/middle frame of every shot → `shorts/sN/stills.jpg`. | `$P shorts/stills.py N` |

Outputs per Short live in `shorts/sN/` (`edl.json`, `voice.wav`, `shots.json`, `base.mp4`, `faces.json`, `mg/`, `units.json`, `caps.ass`, `tx_voice.json`, `giant.mp4`, `giant.json`, `mix.wav`, QA files); rendered shots in `shorts/shots/` (shared, content-hashed).

Toolkit used from the repo in place (not copied): `tools/cinematic/sfx_tame.py`, `sfx_paths.json`, `matte_tools.py`; `tools/quiet_snap.py`, `cut_energy_check.py`, `clean_cuts_check.py`, `jerk_scan.py`, `glitch_scan.py`, `remap_cut.py`, `sfx_plan.py`; `tools/recut_short.sh`, `finish_short.sh`, `build_slate.py`; `tools/cinematic/shorts_*.py` (interview route); `library/dan-text/` (monk overlay).

## bundle/ (server mode; renders nothing on the VPS)

| File | What it does |
|---|---|
| `make_bundle.py` | Writes `bundles/<job_id>/` (job.json, render.sh, lib/, work/) + `bundles/<job_id>.tar.gz` for one piece. Usage in its docstring and `references/server-mode.md`. |
| `relocate.py` | `tokens` (VPS): Mac paths → `/assets`, `/assets/hub`, `/assets/edits/<x>`, `@@WORK@@`, `@@ENGINE@@`, `@@BIN@@`, `@@HOME@@`. `resolve` (worker): tokens → real paths. `check`: lists Mac paths left. |
| `ffmpeg_shim.sh` | Installed as `ffmpeg` by render.sh: every libx264 encode follows `$DAN_VENC` (h264_nvenc mapping), Mac-only `-hwaccel videotoolbox` dropped off macOS. |
| `qa_generic.py` | The QA every bundle writes to `out/qa.json`: size, fps, codec, level ≤ 4.2 and 1-s bitrate peak ≤ 15 Mb/s (Shorts), duration window, black/freeze outside the outro, loudness and true peak, merged with the recipe's own QA JSON. |
