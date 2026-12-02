# Server mode (Dan Autopilot): pieces rows and render bundles

Shared by `dan-shorts-chop`, `dan-guided-meditation` and `dan-book-doc`; each skill's SKILL.md adds its own entry commands. Contracts: `deploy/CONTRACTS.md`, `deploy/schema.sql` (read-only). The VPS (Claude headless + these skills) does all the thinking and writes bundles; a RunPod worker only runs `render.sh`. Nothing is ever posted without a swipe-approve.

## 1. Inputs
- `sources` row: `id`, `title`, `kind` (`vlog360 | interview | meditation | talk | book_doc | broll`), `duration_s`, `r2_key`.
- R2 `sources/<source_id>/original.<ext>` and `sources/<source_id>/transcript.json` (faster-whisper large-v3, word-timed).
- Transcript shape these skills read (the masterpiece `tx2/NN.json` and book-doc `vo/tx.json` shape): a list of segments `{"s": start, "e": end, "t": text, "w": [[start, end, word, probability], ...]}`. If the transcribe job writes another shape, convert it once into `work/tx/source.json` in this shape before planning.
- The `feedback` table: read every `reject` reason and `fix` note before planning a new batch; they are Dan's taste, the same as memory notes on the Mac.

## 2. Route by `sources.kind`
| kind | skill / builder |
|---|---|
| `talk`, `vlog360` (flat), civilian | `dan-shorts-chop` (`routes.md` §4 adapter: edl → voice → base crop → `sb.py` caps, giant, mix, asm) |
| `interview` | `dan-shorts-chop` route §2 (`tools/cinematic/shorts_*.py`) after a `dan-cinematic-edit` long-form exists, else §4 |
| `meditation` | `dan-guided-meditation` (long-form 16x9 + its Shorts 9x16) |
| `book_doc` | `dan-book-doc` (16x9 long-form) |
| monk robe single camera | `dan-shorts-chop` route §3 |
A true 360 source needs its FlowState export and the masterpiece pipeline; the server can't stitch `.insv`. Flag such a source back to Dan instead of guessing.

## 3. One `pieces` row per planned piece
On the autopilot server the rows are written by the `dan-autopilot` helper: put the slate in `$DAN_WORK_DIR/slate.json` (one object per piece with the fields below) and run `python3 .claude/skills/dan-autopilot/scripts/autopilot.py slate --file ...`; keep the returned `piece_id`s. The row it writes is:
```sql
INSERT INTO pieces (source_id, format, recipe, title, hook, caption, hashtags, duration_s, status, platforms)
VALUES ($1, '9x16', 'dan-shorts-chop', $2, $3, $4, $5::text[], $6, 'planned', '{youtube,instagram,tiktok}')
RETURNING id;
```
- `format`: `9x16` for Shorts, `16x9` for long-form (meditation, book doc). `recipe`: the skill name.
- `title`: the on-feed title ("Everything Has a Checkout Date"). `hook`: the first line on screen / spoken hook.
- `caption`: the post text in Dan's voice, as in the delivered caption files: title line, one or two plain sentences on what the viewer gets, a pointer to more ("Full conversation on YouTube: Dan Free Mind." / "More videos about meditation and the mind on @danfreemind"), then hashtags. `hashtags`: 4-6 lower-case tags without `#` in the array (`{meditation,buddhism,mindfulness,...}`).
- `duration_s`: the planned total (Shorts include the 4.0 s `v_outro_a` outro). `platforms`: long-form `'{youtube}'`.
- Status flow after this (other lanes move it): `planned → rendering → ready / qa_failed (retry max 2)`; `ready → approved → scheduled → posted`, `rejected`, `fix_requested → planned`. On `fix_requested` read `fix_note`, change only what it asks, write a new bundle for the same `piece_id`.

## 4. One render bundle per piece (`deploy/CONTRACTS.md` "Render bundle")
1. Prepare the piece's **lean work folder**: the skill's scripts (copied from `scripts/`), the piece's plan (`sdefs.py` entry / `timeline.json` / `shots.json`), `.ass` captions, HyperFrames projects, its own voice WAV and transcript, small manifests. Not the raw source (the worker downloads it from R2 into `in/`) and not other pieces' files. Reference the source as `@@BUNDLE@@/in/original.mp4`.
2. Write the bundle:
```bash
python3 .claude/skills/dan-shorts-chop/scripts/bundle/make_bundle.py \
  --work <lean work folder> --self <edit name> --recipe dan-shorts-chop --format 9x16 \
  --source-id <source uuid> --piece-id <piece uuid> \
  --input sources/<source_id>/original.mp4=in/original.mp4 \
  --entry 'python3 shorts/sb.py 1 caps,giant,mix,asm' --final 'shorts/S1 - <title>.mp4' \
  --thumb-at 1.5 --extra-qa shorts/s1/qa2.json --out bundles
```
   It writes `bundles/<job_id>/` and `bundles/<job_id>.tar.gz`:
```
job.json     kind render, inputs (r2_key → in/...), entry render.sh, outputs out/video.mp4 out/thumb.jpg out/qa.json → pieces/<piece_id>/..., env DAN_VENC=h264_nvenc, timeout_s
render.sh    installs lib/ffmpeg_shim.sh as ffmpeg (bundle bin/ and $HOME/.local/bin/), resolves path tokens, runs --entry in work/,
             copies the final to out/video.mp4, grabs out/thumb.jpg (1080x1920 or 1280x720), writes out/qa.json (lib/qa_generic.py + --extra-qa files)
lib/         relocate.py, ffmpeg_shim.sh, qa_generic.py
work/        the lean work folder, every Mac path relocated (below)
```
   `--entry` may be several shell lines (a `$'line1\nline2'` string). It runs with `work/` as the current folder; use `python3`, never the Mac venv path (relocate rewrites it anyway).
3. Hand it over with `python3 .claude/skills/dan-autopilot/scripts/autopilot.py submit-bundle --piece <piece_id> --dir bundles/<job_id>` (the `dan-autopilot` skill): it keeps make_bundle's `job_id`, re-checks for Mac paths and `$DAN_VENC`, re-tars the folder, uploads `bundles/<job_id>.tar.gz`, inserts the `jobs` row and queues the render. The `.tar.gz` make_bundle writes next to the folder is only for a manual test. When the worker returns, `out/qa.json` goes into `pieces.qa`; `"pass": false` → `qa_failed`.

## 5. Encoder: `$DAN_VENC`
Every encode in the copied scripts is `ffmpeg ... -c:v libx264 -crf N -preset P ...`. `render.sh` puts `lib/ffmpeg_shim.sh` first on PATH and at `$HOME/.local/bin/ffmpeg` (the path most scripts call); with `DAN_VENC=h264_nvenc` it maps libx264 to `h264_nvenc -preset p5 -tune hq -rc vbr -cq <crf+1> -b:v 0`, drops x264-only flags and keeps `-maxrate 14M -bufsize 28M -profile:v high -level:v 4.2 -g 60` (Shorts finals stay level 4.2, 14M cap). With `libx264` (Mac default) commands run unchanged. Lane B's `tools/venc.py` is the contract's encoder table; if it lands with different nvenc settings, copy them into the shim's mapping.

## 6. Asset map (`lib/relocate.py`)
| Mac path | In the bundle |
|---|---|
| `danmejia-engine/edits/<this edit>[/work]` | `@@WORK@@` → `<bundle>/work` |
| `danmejia-engine/library/...` | `/assets/...` (contract: /assets mirrors library/) |
| `danmejia-engine/edits/<other>/...` (lumpi-river textures `mg/tex`, `mg/chaos/tex`, BiRefNet `models/`, `sfx_paths.json`) | `/assets/edits/<other>/...` |
| `DAN FREE MIND HUB/...` (DAN SOUNDTRAX, DAN ESSENTIALS, SFX packs, DAN BROLL, ALL BROLLS) | `/assets/hub/...` |
| `danmejia-engine/` (tools/, vendor/ code) | `@@ENGINE@@` → `$DAN_ENGINE` (default `/opt/dan-engine`) |
| `~/.ai-video-editor/venv/bin/python` | `python3` |
| `~/.npm/_npx/<hash>/.../hyperframes` | `hyperframes` |
| `/Users/aktorking/.local/bin/` | `@@BIN@@/` → the bundle's `bin/` (ffmpeg shim, ffprobe) |
| any other `/Users/aktorking/...` | `@@HOME@@/...` → the worker's `$HOME` |
`make_bundle.py` prints any Mac path left after relocation; fix it before uploading.

## 7. What the worker image / network volume must hold (for lane B)
- `/assets` = `library/` (fonts, sfx_dan catalog + picks, models incl. `rnnoise-bd.rnnn`, broll_dan), `/assets/hub` = the DAN FREE MIND HUB folders above, `/assets/edits/lumpi-river/{mg/tex,mg/chaos/tex,models,sfx_paths.json}`.
- `$DAN_ENGINE` = a checkout of this repo's `tools/` and `vendor/ai-video-editor/` with **their own Mac paths relocated** the same way (`python3 relocate.py tokens <checkout> --self none` then `resolve ... ENGINE=/opt/dan-engine BIN=/usr/local/bin HOME=/root`): `tools/cinematic/sfx_paths.json`, `library/sfx_dan/catalog.json` and `tools/sfx_plan.py` hold absolute HUB / engine paths.
- `$HOME/.ai-video-editor/models/yunet.onnx` (face detection), the faster-whisper `large-v3` model cache, BiRefNet ONNX.
- `python3` with numpy, opencv-python, Pillow, faster-whisper, onnxruntime(-gpu); `ffmpeg` with libass, zscale, rubberband not required; Node + `hyperframes` CLI + Chromium for HyperFrames graphics.
- `matte_tools.py` writes its matte cache into the folder it runs in (`/assets/edits/lumpi-river`): the volume must be writable there, or point the cache into `work/`.

## 8. Not pinned down yet (tell the coordinator)
- The exact `transcript.json` shape the transcribe job writes (this skill assumes the segment/word shape in §1).
- `/assets/hub` and `/assets/edits/...` are proposals beyond the contract's "/assets mirrors library/".
- `$DAN_ENGINE` location and who relocates the engine checkout in the image.
- Thumbnails are a frame grab; Dan's designed thumbnails are a separate step.
