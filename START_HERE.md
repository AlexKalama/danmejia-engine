# DanMejia engine - masterplan and runbook

Learn Dan Mejia's complete style from his whole catalogue, then make up to 30 pieces a day in it -
for his channels and for DepthMe.app.

- YouTube: [@danfreemind](https://www.youtube.com/@danfreemind) (Shorts + long-form)
- Instagram: [@danmejia3d](https://www.instagram.com/danmejia3d/)

## How it is built

```
            sources (config.json)             owner exports (optional, make it truer)
   YouTube Shorts · long-form · IG reel links   Studio CSV · IG Insights CSV · Meta data export
                    │                                        │
                    ▼                                        │
  1  CATALOGUE   NextWork creator-teardown on EVERY video ───┤  download, Whisper word-timed
                 transcripts, cuts/zooms/pans, OCR'd         │  captions, faces, graphics + eases,
                 sfx + music, hooks, winners vs control      │
                    ▼                                        ▼
  2  STATS       data/report.md "what scaled": winners per format, growth by month, weekday
  3  THUMBS      every YouTube thumbnail measured, winner vs rest montages
  4  LIBRARY     library/: styles per source · sfx kit by kind · music refs · vfx move examples
                 · graphics index
  5  BROLL       library/broll/: every non-talking shot + your own clips, tagged, searchable
                 (+ Storyblocks stock, + Higgsfield jobs later)
  6  MIND        mind/: linked vault (posts, formats, sound kinds, moves, pace, months)
                 → /graphify mind → queryable knowledge graph
  7  BIBLE       Claude writes library/STYLE_BIBLE.md + mind/hooks + mind/topics from the above
                    ▼
  8  FACTORY     daily plan of N pieces → NextWork ai-editor skills:
                 clips (chops from long videos) · start/cut/style-edit (your raw takes)
                 · product-video (depthme.app) · B-roll pieces · thumbnails
                 → out/<date>/pending/ → YOU approve and post. Nothing auto-posts.
```

Everything that measures or edits video is [NextWork's ai-video-editor](https://github.com/nextwork-projects/ai-video-editor)
(MIT), vendored unchanged in `vendor/` and auto-loaded as Claude Code plugins by `.claude/settings.json`.
This engine runs it over the whole catalogue and adds stats, the library, B-roll, the mind, the bible
and the daily batch. The brain that drives it all is `.claude/skills/danmejia-factory/SKILL.md`.

## On the new PC (plug and play)

1. **Unzip** this folder anywhere with plenty of space (full catalogue + library: plan 50-100 GB).
   A path without spaces is safest, e.g. `C:\danmejia-engine`.
2. **Setup** - in PowerShell. Every command below works from ANY folder, because each one names
   the engine folder. If you cloned the DepthMe repo, run them from the repo root exactly as written;
   if you unzipped somewhere else, replace `ads\danmejia-engine` with that folder (e.g. `C:\danmejia-engine`).
   ```
   powershell -ExecutionPolicy Bypass -File ads\danmejia-engine\setup.ps1
   ```
   It installs Python / ffmpeg / Node / Git if missing (then asks you to reopen the window and run it
   again), then NextWork's toolchain (~1.5 GB once), then runs the engine's selfcheck and doctor.
3. **Keys** (in your own terminal, never in a chat):
   - Gemini, free, strongly recommended (get it at https://aistudio.google.com/apikey, copy it, then):
     `py ads\danmejia-engine\engine.py setkey gemini`
   - TypeSafe for clip scoring (optional): `py ads\danmejia-engine\engine.py setkey typesafe`
   - Storyblocks (optional): fill `.env`.
4. **Start Claude Code in the engine folder** - `cd ads\danmejia-engine` then `claude` - trust the
   folder so the plugins load, and say:
   > continue the danmejia engine

   The skill reads `STATUS.md`, runs what is missing, and keeps `STATUS.md` current, so any session on
   any PC picks up where the last one stopped.

Prefer to drive it by hand? `py ads\danmejia-engine\engine.py all` runs the whole learning pipeline
(resumable); `py ads\danmejia-engine\engine.py --help` lists every command. `engine.py` works from
any folder.

## Instagram: the whole profile with instaloader

1. In `config.json`, set `"login"` under `instagram` to the Instagram username to sign in as
   (the account owner's, or one with access to the profile).
2. Once, in **your own** PowerShell (it asks for the password itself - never type it into a chat
   or a command line):
   ```
   py ads\danmejia-engine\engine.py instagram
   ```
   It downloads every post, reel, highlight and current story of @danmejia3d with likes,
   comments and views, saves the login session, and adds every reel link to
   `sources/instagram_reels.txt` so the catalogue tears them down like the Shorts.
3. After that, `engine.py all` (and Claude) reuse the saved session silently; re-runs fetch only
   new posts. Instagram rate-limits hard: if it says 429 / "please wait", wait an hour and re-run.
   Don't hammer it - that is how accounts get restricted.

No login set? The engine falls back to the Meta data export below.

## Owner exports - each one optional, each one makes "what scaled" truer

| what | where it goes | how to get it |
|---|---|---|
| Instagram reel links | `sources/instagram_reels.txt`, one per line | Filled automatically by instaloader; or by hand: Share > Copy link on each reel. |
| Meta data export | unzip into `data/instagram_export/` | Instagram > Settings > Accounts Center > Your information and permissions > Download your information > All time, JSON, high quality. Takes Meta hours to days - start it first. |
| YouTube Studio export | `data/youtube_studio.csv` | Studio > Analytics > Advanced mode > Content, all time, metrics incl. Impressions CTR and Average view duration > Export > CSV. |
| Instagram Insights | `data/instagram_insights.csv` | Meta Business Suite > Insights > Content > all posts > Export. |

Without them, rankings use public views/likes (Instagram links rank by likes, which yt-dlp can see).

## Making a long-form from raw footage

The whole raw-folder-to-finished-film process is written down in `library/WORKFLOW_360_VLOG.md`.
Shanghai is the worked example (Insta360 .insv: intake, transcripts, voice clean, word-level edit, 360 framing, intro montage, motion graphics, captions, mix, assembly, QA, review rounds).
In Claude Code, say "make a long-form from <folder>" and the `dan-masterpiece-edit` skill runs it.
Interviews and monk conversations follow `dan-cinematic-edit` (the Luang Pi River style).

## What lands where

| path | what |
|---|---|
| `creator-teardowns/<source>/` | the teardown per source: `teardown.html` (the page to look at), `look.md`, `style.json`, every video + transcript + measurement |
| `data/report.md`, `data/stats.csv` | what scaled |
| `library/STYLE_BIBLE.md` | the one doc to make a Dan video from (Claude writes it) |
| `library/styles/`, `sound/`, `vfx/`, `graphics/`, `thumbnails/`, `broll/` | the reusable kit |
| `mind/` | the linked vault; `mind/graphify-out/` after `/graphify mind` |
| `out/<date>/plan.md` | the day's factory plan; `pending/` finished pieces; `approved/` what you choose to post |
| `inbox/` | drop raw talking-head takes here · `inbox_long/` long videos to chop · `inbox_broll/` your own B-roll |

## Time and cost

- First full catalogue: roughly a minute per video on a laptop CPU (download + Whisper + OCR + measure),
  far less with an NVIDIA GPU. ~130 YouTube videos ≈ 2-3 h. Re-runs only do new uploads.
- Gemini look pass: free tier. TypeSafe: ~2 cents per long video. Whisper: free and local.
- Each finished piece: one cut + one styled Remotion render on this PC (minutes each), or GitHub
  Actions / Modal / Lambda via the editor's render options.

## Rules the engine keeps

Real numbers or nothing (every "this works" cites views and n) · structure copied, voice not, for
DepthMe pieces · every on-screen word was said in that piece · keys never in a chat · only footage you
have the rights to · nothing is ever posted automatically.
