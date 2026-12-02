# Assets the pipeline uses

Paths are the defaults on Dan's Mac. On another machine, set them in each project's `project.json` and check them with `scripts/doctor.py`. Large files (fonts, music, video, models) stay where they are; the skill only references them.

## Dan's folders: `~/Documents/DAN FREE MIND HUB/`

| Folder | What | Used for |
|---|---|---|
| `CLAUDE EDIT RAW FILES/<Trip>/RAW 360 insv/` | the raw `.insv` clips, renamed `NN_D1_<time>_<orig>` | intake, 48 kHz audio |
| `CLAUDE EDIT RAW FILES/<Trip>/FLOWSTATE 360 MP4/` | Dan's single 2:1 FlowState export | every picture |
| `DAN ESSENTIALS/` | welcome clips and end screens | structure |
| `DAN SOUNDTRAX/` | 31 tracks, Dan's own music | hook song and body beds |
| `DAN SFX/1000+UR.FASTEDITOR SFX/` | SFX packs (HUD, glitch, risers, whooshes) | dark SFX, ranked by spectral centroid in `sfx_paths.json` |
| `VIRAL SFX PACK/` | more SFX | |
| `DAN BROLL (Drive)/` | his own B-roll (meditating, temples) | personal moments, covering dark footage. Use sparingly, take the steadiest window, keep him centred |
| `ALL BROLLS/` | collected B-roll | concept cutaways |
| `MOTION GRAPHICS REFERENCES/` | ref1-6, his six reference reels | graphics vocabulary |

The files inside `DAN ESSENTIALS/`:

- **Welcome clips** (play muted; music only):
  - `DAN FREE MIND OUTSIDE WALK INTRO.mp4` (used in Shanghai)
  - `INTRO DAN MEDITATE.mp4`
  - `DAN FREE MIND INTRO MEDITATION TABLE.mp4`
  - `DAN FREE MIND MEDITATION ROUND TABLE.mp4`
  - `INTRO MONK COOL WALK OUT.mp4`
- **End screens:**
  - `THANKS FOR WATCHING 2.mp4` closes long-form.
  - Shorts close on `edits/book-doc/gfx/out/v_outro_a.mp4` (4.0 s, silent, plus its three soft SFX hits: whoosh 4 Low +0.05 s, HUD Screen - 01 +1.75 s, Flare two +2.55 s). `SHORTS OUTRO FOOTAGE.mov` is retired: never use it.
  - `DAN FREE MIND BLK END SUBSCRIBE.mp4`

The songs in `DAN SOUNDTRAX/` that Shanghai used:

- **Hook:** MOONLIGHT.
- **Body beds:**
  - CHERUBIM (Bund, and the honest take)
  - Organlight Silence (bridge)
  - SKY DADDY (paying)
  - Organlight Silences (tunnel)
  - Warm Sunday (Pudong)

Scan any new track for drums in 10 s windows before using it as a bed.

## Engine library: `danmejia-engine/library/`

- **`fonts/`:**
  - `YUHelveticaBold.ttf`: montage lines, white.
  - `BodoniHBoldItalic.ttf`: montage emphasis, yellow.
  - `PublicSansItalic.otf`: captions everywhere.
  - `Archivo.ttf`: the giant word, variable wght 900 / wdth 125.
  - `Metropolis-*`: key text.
  - `dan-exact/`: original copies.
- **`models/`:**
  - `rnnoise-bd.rnnn`: voice clean.
  - BiRefNet portrait ONNX (`birefnet-portrait.onnx`, 927 MB, from the danielgatis/rembg releases): cut-outs for the giant word behind Dan. It takes exactly 1024x1024 input.
- **`STYLE_BIBLE.md`, `WORKFLOW_360_VLOG.md`, `TEXT_BLUEPRINT.md`:** the written style.
- **`reference_shorts/`:** Dan's finished Shorts, kept for reference.

## Print textures: `edits/lumpi-river/mg/tex/`

`paper_k/w/y.jpg`, `ink.png`, `filmedge.png`, `sunset.png` (the montage flash), and the halftone stills `t0-t3.jpg`.

## Tools

- **Python:** `~/.ai-video-editor/venv/bin/python`. Needs numpy, opencv, faster-whisper (large-v3, CPU int8), Pillow and onnxruntime.
- **ffmpeg / ffprobe:** `~/.local/bin/`. Needs videotoolbox decode, libx264 and ProRes.
- **HyperFrames (npx)** renders the motion-graphics compositions (GSAP) to 4K ProRes 4444 with alpha.
- **YuNet face detector:** from the vendored ai-editor (`vendor/ai-video-editor/plugins/ai-editor/skills/style-edit/scripts/face.py`).
- **Storyblocks MCP:** concept B-roll. The plan covers video, not music. Delegate searches to a helper agent because the results are large.
- **ElevenLabs Music v2.5 through Higgsfield:** a 10-minute drum-free bed costs about 87 credits, and only if Dan asks.
