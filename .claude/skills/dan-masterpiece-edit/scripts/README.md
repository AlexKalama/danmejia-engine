# Masterpiece pipeline scripts

The approved Shanghai "Everything Has a Checkout Date" pipeline, packaged so it can be reused. The pipeline takes a folder of Insta360 `.insv` clips plus one FlowState-stitched 2:1 equirect export of all of them, and turns them into a 4K long-form vlog.

```
scripts/
  new_project.sh <name> <raw_insv_dir> <flowstate_export_mp4> [--root DIR] [--force]
  doctor.py [project.json | work_folder]
  template/            copied into edits/<name>/work/ by new_project.sh
    proj.py            path config (reads project.json; defaults = the Shanghai paths)
    lib/               matte_tools.py, mg_build.py, sfx_tame.py, sfx_paths.json (copied from tools/cinematic, paths made relative)
    assets/            mesh_bg.png, card_mask.png (foreshadow card; new_project puts them in full/mg2/)
    *.py, *.sh         the pipeline (table below)
```

## Rules

- Every script runs with the **work folder as its current directory**. The `.sh` scripts `cd` there themselves. For the Python scripts, run `cd edits/<name>/work && $P script.py`.
- Paths come from `proj.py`, which reads `project.json` from the work folder. Shell scripts load it with `eval "$(python3 proj.py --sh)"` and get `PJ_FFMPEG`, `PJ_PYTHON`, `PJ_RAW_DIR`, and so on. Run `python3 proj.py` to list every path and whether it exists. Relative paths in `project.json` are relative to the work folder.
- Python: `P=~/.ai-video-editor/venv/bin/python` (`proj.python`). `ffmpeg` and `ffprobe` live in `~/.local/bin`, and `npx` must be on `PATH` too.
- Every block of content that is specific to Shanghai is marked `# PROJECT:` with what a new video must replace (run `grep -n "# PROJECT" *.py *.sh`). Shanghai's own content stays in place as the worked example.
- Clip ids are the first two characters of each `.insv` name (`01_...insv`). Clips must be numbered in shooting order, which is the same order as in the FlowState export.
- Disk: the Shanghai work folder ended at **38 GB** (full/ 36 GB, hook2/ 1.4 GB). `doctor.py` asks for at least 40 GB free.

## Stage order

### First build (`finish_full.sh`, which combines the Shanghai v2e run with the `finish.sh` delivery)
Intake, done once by hand before the first build:
`ex48.sh` → `prep_audio.sh` → `align_export.py` → `tx2.py NN..` → `clean.py NN..` → `dereverb_clips.py NN..` → `track_all.py` → `tx_local.py clip:a:b..` (busy scenes only).
Next, write the content: `full_edl.py`, `full_plan.py`, `full_hook.py`, the `mg2_build.py` beats, `full_audio.py` BED and hook song, the `full_caps.py` fixes and the `full_assemble.py` title.
`finish_full.sh` then runs:
1. `full_edl.py` → `full_shots.py` → `shop_track.py` (only when a shot carries `trk`)
2. delete `full/shots/*.part*`, then `render_full.py 0 2` and `render_full.py 1 2` in parallel
3. shot check: every `full/shots/*.mp4` must report `30/1` with exactly `n` frames (asserts). `qa_sheet.py` runs in the background.
4. `mg2_build.py --render` (all graphic beats)
5. `full_hook.py`, then `rm -rf hook2/matte_cache hook2/mg/*.mov`, then `hook4.py all` (shots, matte, mg, comp → `full/asm/hook.mp4`)
6. `full_voice.py` → `splice_check.py` → `full_tx.py` (also writes `full/edl_tx.json`) → `full_caps.py`
7. `full_audio.py` (also writes `full/timeline.json`, which the assembler needs)
8. `full_assemble.py welcome`, `title`, `end`
9. `rm full/asm/body_*.mp4` → `full_assemble.py chunk999` (writes `chunks.json` only) → even chunks and odd chunks in parallel
10. `full_assemble.py join` (asserts the frame total) → 1080p preview (level 4.2, 14M cap) → `blackdetect`/`freezedetect` scan into `full/qa/scan.txt` → EBU R128 into `full/qa/loud.txt`
11. save `full/asm/chunks.json` to `full/bak_first/`, then copy the 4K and the preview to `deliver_dir` (pending, never posted)

### Review round (`finish_v2j.sh`, exactly as the last Shanghai round ran)
1. `find full/shots -name "*.part*" -delete`
2. `render_full.py 0 1 > full/render_f.log` (renders only shots whose content hash is new)
3. shot check (`30/1`, `n` frames, asserts)
4. `mg2_build.py --only cta --render` (only the beats that changed)
5. `full_voice.py` → `full_audio.py`
6. `full_assemble.py chunk999` (new `chunks.json`), compared with `full/bak_v2j/chunks.json`. Chunks that changed, plus those after body second 737.37, plus chunk 2, are deleted and rebuilt with `full_assemble.py chunk<list>`.
7. `full_assemble.py join` → 1080p preview (preset medium) → black/freeze scan → loudness
   (no delivery copy: `finish.sh` or the last lines of `finish_full.sh` handle that)

### `finish.sh` (the original v1 tail)
`full_assemble.py join` → 1080p preview (preset slow) → black/freeze scan → loudness → copy to `deliver_dir` as `<deliver_title> (4K).mp4` and `(1080p preview).mp4`.

## Script table

Runtimes come from the Shanghai logs and file times on an Apple Silicon Mac. That run had 13 clips, a 23-minute export, a 16.5-minute body and a 16.8-minute total. They are rough figures.

| Stage | Script | Reads | Writes | Command | Typical runtime |
|---|---|---|---|---|---|
| intake | `ex48.sh` | `raw_dir/NN_*.insv` | `audio48/NN.wav` (48 kHz 24-bit stereo, both mics) | `./ex48.sh` | ~1-2 min |
| intake | `prep_audio.sh` (new: Shanghai did this by hand) | `raw_dir`, `export_360` | `audio/NN.wav` (16 kHz mono), `ref8k/rNN.wav`, `export_8k.wav` (8 kHz mono) | `./prep_audio.sh` | ~2-3 min |
| intake | `align_export.py` | `export_8k.wav`, `ref8k/rNN.wav` | `export_offsets.json` (clip start/duration in the export, head/tail corr) | `$P align_export.py` | < 1 min |
| words | `tx2.py` | `audio/NN.wav` | `tx2/NN.json` (+ `.txt`), large-v3 word times | `$P tx2.py 01 02 ...` | ~12 min for 23 min of audio |
| voice | `clean.py` | `audio48/NN.wav`, `models_dir/rnnoise-bd.rnnn` | `clean/NN.wav` (48 kHz mono, analysis copy) | `$P clean.py 01 02 ...` | seconds per clip |
| voice | `dereverb_clips.py` | `clean/NN.wav` | `clean2/NN.wav` (the voice the edit uses) | `$P dereverb_clips.py 01 02 ...` | ~1 min per clip |
| diag | `chsnr.py` | `<dir>/NN.wav`, `tx2/NN.json` | stdout: speech SNR per channel | `$P chsnr.py audio48/ 01 02` | seconds |
| face | `track.py` | `export_360`, `face_py_dir/face.py` (YuNet) | `track_<tag>.json` (4 fps yaw/pitch/face width) | `$P track.py <t0> <t1> <tag>` | ~5 min per 280 s window |
| face | `track_all.py` (new: Shanghai merged the windows by hand) | `export_360` | `track_0..N.json`, `track_all.json` | `$P track_all.py 5` | ~6 min (5 windows in parallel) |
| words | `tx_local.py` | `clean/NN.wav` | `tx_local/NN.json` (tight word times in busy scenes) | `$P tx_local.py 08:0:140 09:0:40` | ~1-3 min per window set |
| helper | `vad.py` | `clean/`, `clean2/` | (module: `load`, `load2`, `silences`) | `$P vad.py 07 120 130` | seconds |
| helper | `edges.py` | `clean/` via vad | (module: waveform-true word onset/offset) | imported | - |
| helper | `probe.py` | `clean/NN.wav` | stdout: local word times and real gaps | `$P probe.py 07:120:128` | ~20 s per window |
| edit | `full_edl.py` | `tx2/`, `tx_local/`, `clean/`, `sample/edl.json` (optional) | `full/edl.json`, `full/edl_audit.txt` | `$P full_edl.py` | seconds |
| edit | `full_plan.py` | `full/edl.json`, `tx2/`, `broll_dir` | (module: `cutaways()`, `beats()`, `at()`, `tl()`) | imported | - |
| picture | `full_shots.py` | `full/edl.json`, `full_plan`, `broll_manifest`, `track_all.json`, `export_offsets.json`, `full/qa/clip12_tunnel_yaw.json` (Shanghai only, optional) | `full/shots.json` (content-hashed `file_out`) | `$P full_shots.py` | seconds |
| picture | `reframe.py` | `export_360`, `export_offsets.json`, `track_all.json`, `full/mg2/mesh_bg.png`, `card_mask.png` | (module: virtual camera, `render_shot` / `render_broll` / `render_card`) | `$P reframe.py shots.json [i ..]` | - |
| picture | `shop_track.py` | `full/shots.json`, `export_360` | `full/qa/shop_track.json` | `$P shop_track.py` | ~1 min |
| picture | `render_full.py` | `full/shots.json` | `full/shots/<hash>.mp4` (3840x2160 30p, atomic) | `$P render_full.py <w> <W>` | ~6 fps per worker; 20 changed shots ≈ 7 min; a full body ≈ 45-90 min with 2 workers |
| picture | `render_some.py` | `full/shots.json` | the shots overlapping the given body windows | `$P render_some.py 0 1 120 135` | as above |
| QA | `qa_sheet.py` | `full/shots.json`, `export_360` | `full/qa/sheet_NN.jpg` (first/mid/last frame of each 360 shot) | `$P qa_sheet.py` | ~5 min |
| graphics | `mg2_build.py` | `full_plan` (word times), `fonts_dir`, `mg2_tex_dir` | `full/mg2/<beat>/index.html`, `full/mg2/<beat>.mov` (4K ProRes 4444 alpha), `full/mg2/manifest.json` | `$P mg2_build.py [--only a,b] [--render]` | build: seconds; ~1-2 min per beat to render (HyperFrames via `npx`) |
| graphics (v1, legacy) | `full_gfx.py` | `full_plan`, `fonts_dir` | `full/gfx/*.png`, `full/gfx.json` (not read by the current assembler) | `$P full_gfx.py` | seconds |
| hook | `full_hook.py` | (its PIECES/WORDS) | `full/hook.json`, `full/hook_words.json` | `$P full_hook.py` | seconds |
| hook | `hook4.py` | `full/hook*.json`, `broll_manifest`, `full_assemble.py` (GRADE/FILM/ENC text), `matte_models_dir`, `fonts_dir`, `tex_dir`, `lib/` | `hook2/` (shots, base, alphas, mg), `full/asm/hook.mp4` | `$P hook4.py shots / matte / mg / comp / all` | ~10-15 min (`all`, BiRefNet keys ~30 s each) |
| sound | `full_voice.py` | `full/edl.json`, `clean2/` | `full/voice_cut.wav`, `full/voice_lev.wav`, `full/voice_final.wav` | `$P full_voice.py` | ~1 min |
| QA | `splice_check.py` | `full/edl.json`, `full/voice_cut.wav`, `tx2/` | stdout: WANT/HEARD around every splice | `$P splice_check.py > full/splice_check.txt` | ~5-10 min |
| words | `full_tx.py` | `full/voice_final.wav`, `full/edl.json` | `full/voice16.wav`, `full/words_cut.json`, `full/edl_tx.json` | `$P full_tx.py` | ~8-10 min |
| words | `txcut.py` | any wav | word json | `$P txcut.py in.wav out.json` | - |
| captions | `full_caps.py` | `full/edl.json`, `full/edl_tx.json`, `full/words_cut.json`, `tx2/`, `tx_local/` | `full/words_body.json`, `full/subs_body.json` | `$P full_caps.py` | seconds |
| sound | `full_audio.py` | `full/hook.json`, `full/hook_words.json`, `clean2/`, `full/voice_final.wav`, `music_dir`, `sfx_root` + `lib/sfx_paths.json`, `full/mg2/manifest.json` | `full/hook_voice*.wav`, `full/mix_pre.wav`, `full/mix.wav` (48 kHz 24-bit), `full/timeline.json` | `$P full_audio.py` | ~1-2 min |
| assembly | `full_assemble.py` | `full/timeline.json`, `full/shots.json`, `full/subs_body.json`, `full/mg2/manifest.json`, `full/edl.json`, `full/hook*.json`, `essentials_dir`, `tex_dir`, `fonts_dir`, `broll_manifest`, `full/mix.wav` | `full/asm/{hook,welcome,title,end}.mp4`, `body_NN.mp4`, `chunks.json`, `video.mp4`, `FINAL_4K.mp4` | `$P full_assemble.py hook / welcome / title / body / chunk<i,j> / chunk999 / range:<t0>:<t1> / end / join / all` | ~10 fps; full body ≈ 60 min with 2 parallel workers; one 97 s chunk ≈ 5 min; join + mux ≈ 2 min |
| finish | `finish_full.sh` (new) | everything above | `FINAL_4K.mp4`, `PREVIEW_1080p.mp4`, `full/qa/scan.txt`, `full/qa/loud.txt`, copies in `deliver_dir` | `./finish_full.sh > full/finish_full.log 2>&1` | ~2-3 h from an empty `full/shots/` |
| finish | `finish_v2j.sh` | as above + `full/bak_v2j/chunks.json` | as above, minus delivery | `./finish_v2j.sh > full/finish_v2j.log 2>&1` | 30-45 min for a round (v2h 30 min, v2i 43 min); a round that rebuilds every chunk ≈ 1.5 h (v2e) |
| finish | `finish.sh` | `full/asm/*`, `full/mix.wav` | preview, QA, copies in `deliver_dir` | `./finish.sh` | ~15 min |
| config | `proj.py` | `project.json` | - | `python3 proj.py [--sh / --json]` | - |
| check | `../doctor.py` | `project.json` | OK/WARN/FIX lines | `python3 doctor.py <work or project.json>` | ~10 s |
| setup | `../new_project.sh` | template | `edits/<name>/work/` tree, `project.json`, `edits/<name>/broll/manifest.json` | `new_project.sh bali-temples "/path/RAW 360 insv" "/path/BALI 360.mp4"` | seconds |

## Folders the pipeline expects (new_project.sh creates them)
`audio/ audio48/ ref8k/ clean/ clean2/ tx2/ tx_local/ sample/ full/ full/qa/ full/shots/ full/asm/ full/gfx/ full/mg2/ full/mg2/qa/ hook2/ hook2/shots/ hook2/mg/` plus `../broll/manifest.json` (stock B-roll: `[{key, file, fps, usable_window_s}]`).

## Known fragile spots
- `full_tx.py` must run right after `full_voice.py` on the same `full/edl.json`, because `full_caps.py` maps the words through `full/edl_tx.json`. If you change the EDL without transcribing again, the captions drift.
- `full_audio.py` hard-codes the welcome, title and end frame counts (`NW, NT, NE = 134, 108, 384`). These must match the clips that `full_assemble.py` uses. If they don't, `join` fails its frame assert.
- `reframe.py` assumes a 5760x2880 export at 30 fps (`EW, EH`). `doctor.py` checks this.
- `hook4.py` and `full_assemble.py` read `GRADE`, `FILM` and `ENC` by regex from the text of `full_assemble.py`. Keep those lines on one line each.
- `mg2_build.py` loads GSAP from jsdelivr and renders with `npx --yes hyperframes`, so it needs the network the first time and `npx` on `PATH`. `lib/mg_build.py` (the hook words) takes a global lock in `/tmp/hf_render.lock`. If a crashed run leaves it behind, delete it.
- In `finish_v2j.sh`, `set -e` without `pipefail` hides a failing Python step that is piped into `tail`. `finish_full.sh` sets `pipefail`.
- `align_export.py` needs the head and tail correlation near 1.0 for every clip. A clip that is missing from the export, or exported out of order, breaks every later stage silently.
