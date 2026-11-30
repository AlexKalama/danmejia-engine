# dan-guided-meditation scripts

Copied from `edits/awareness/` ("Come to Awareness", the last approved state, 2026-11-07/09). Copy the whole folder into `edits/<name>/` and run everything from there (`references/awareness-walkthrough.md`). Content that belongs to Awareness stays in place as the example; the walkthrough marks every block to rewrite.

Changes from the originals (only these):
- `montage_text.py`: the CSS used to be read from `../great-wall/make_dyn.py`, which no longer exists; it now falls back to the approved page shipped in `assets/dyn_montage/index.html` (or `DAN_MONTAGE_CSS_HTML`).
- `assemble.py`: the montage voice was read from `voice_v3.wav`, which only exists after a `trim_v4.py` round; it now falls back to `voice.wav` on a first build.

| Script | Reads | Writes |
|---|---|---|
| `proxy_chunks.py` | the 4K HLG raw (`R`), duration `D`, crop in `VF` | `pchunk/`, `proxy.mp4` (1920x1080, BT.709, 30 fps) |
| `run_proxy.sh` | the raw | `proxy.mp4` in one pass (v1; `build_cut.py` expects the chunked proxy) |
| `tr.py` | `audio16k.wav` | `transcript.json`, `transcript.txt` (medium, first read) |
| `retranscribe.py` | `voice_src16k.wav` | `blocks.json`, `words_v3.json`, `transcript_v3.txt` |
| `words_prepare.py` | `words_v3.json`, `voice_src16k.wav` | `words_final.json` (hallucinations dropped, corrections) |
| `build_cut.py` | `words_final.json`, `voice_src16k.wav`, `proxy.mp4`, `audio48.wav` | `cut.json`, `cut.fc`, `cut_body.mkv` |
| `make_voice.py` | `cut_body.mkv` | `voice_clean.wav`, `voice.wav` (word-gated) |
| `captions_build.py` | `cut.json` | `words_mask.ass`, `cards.ass`, `key_windows.json` |
| `clip_qa.py` | `broll/manifest.json` | `clip_qa.json` (shake, motion) |
| `plan_shots.py` | `cut.json`, `broll/manifest.json`, `broll_probe.json`, `key_windows.json` | `shots.json` |
| `montage_plan.py` | `cut.json` | `montage_plan.json`, `montage_units.json` |
| `montage_text.py` | `montage_units.json`, `dyn_montage/fonts/` | `dyn_montage/index.html` (render → `montage_text.mov`) |
| `render_body.py` | `shots.json`, `proxy.mp4`, B-roll | `pieces/`, `body_plain.mp4` |
| `assemble.py <out> --stage montage|body|final` | everything above, `cta_comment.mov`, `test/fd/` fonts, DAN ESSENTIALS, DAN SOUNDTRAX | `mix/`, the final 16:9 film |
| `run_v3.sh` | | the exact v3 chain (edit its `cd` and output name) |
| `icon_comment.py` | `assets3d/comment.png` | `icon_comment.mov` (older single-icon CTA; Dan called it weak) |
| `trim_v4.py`, `trim_video.py` | finished body, voice, `.ass` | frame/sample-exact removals in a review round (originals kept as `*_v3.*`) |
| `shorts_build.py s1 ...` | `words_v5.json`, `cut.json`, `shots.json`, `voice.wav`, the raw | `shorts/<key>_final.mp4` (re-encode at level 4.2 / 14M after) |
| `shorts_recap.py s1 ...` | finished Shorts | captions re-burned (one size, `BLUE` for grey shots) |
| `lf_blue_patch.sh` | the long-form | blue-remap caption splice, keyframe to keyframe (from `lf_blue/patch.sh`) |

`assets/dyn_montage/index.html`: the approved montage HyperFrames page (its `<style>` is the montage CSS). `assets/dyn_cta/`: the HyperFrames comment/subscribe CTA page and Dan's avatar.
