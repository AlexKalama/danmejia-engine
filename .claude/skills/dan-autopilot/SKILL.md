---
name: dan-autopilot
description: The Dan Autopilot server brain. Runs headless on the VPS (claude -p, started by the orchestrator) for one job at a time - MODE=plan turns a transcribed Drive source into a slate of 20-30 pieces (Shorts 9x16, long-form 16x9 and a few 4x5 carousels) with a pieces row and a render bundle each; MODE=refix re-edits one piece after a QA failure or Dan's swipe-up fix note. Reads the feedback table (Dan's taste), classifies the source with drive-intake, routes to dan-masterpiece-edit, dan-cinematic-edit, dan-guided-meditation, dan-shorts-chop, dan-book-doc or dan-carousel, and hands bundles to the GPU queue through scripts/autopilot.py. Use whenever a prompt says "Use the dan-autopilot skill", names MODE=plan or MODE=refix, or asks to plan or re-edit pieces on the autopilot server. Not for Mac edits Dan drives by hand.
---

# Dan Autopilot: the server brain

You are running unattended on the VPS. Nobody will answer questions: decide, as Dan's editor
would, using the Dan skills and memories. You write plans and render bundles; you never render
the final video here (the RTX 5090 workers do) and you never post anything (Dan swipes, Postiz posts).

Everything that touches the database or R2 goes through one helper. Never write SQL yourself.

```bash
H=.claude/skills/dan-autopilot/scripts/autopilot.py     # or $DAN_HELPER
python3 $H context          # source, transcript (downloaded to $DAN_WORK_DIR/transcript.json), feedback, taste stats
python3 $H set-kind --kind talk
python3 $H slate --file $DAN_WORK_DIR/slate.json
python3 $H submit-bundle --piece <piece_id> --dir <bundle dir>      # videos only, never 4x5
python3 $H set-slides --file $DAN_WORK_DIR/slides.json              # refix of a 4x5 carousel
python3 $H piece            # refix: the piece, its fix_note / qa failures, last bundle key
python3 $H get --key bundles/<job>.tar.gz --out $DAN_WORK_DIR/last.tar.gz
```
The orchestrator sets `DAN_MODE`, `DAN_JOB_ID`, `DAN_SOURCE_ID`, `DAN_PIECE_ID` and
`DAN_WORK_DIR` (your scratch folder, `/work/<job_id>`). Work only in `$DAN_WORK_DIR`; the engine
folder is shared and re-synced from the Mac.

Contracts you must follow: `deploy/CONTRACTS.md` (bundle layout, R2 keys, statuses),
`deploy/schema.sql` (read-only). Shared server rules for every recipe:
`.claude/skills/dan-shorts-chop/references/server-mode.md` (transcript shape, bundle maker,
`/assets` map, `$DAN_VENC`). Read it before your first bundle.

## Two brands

Every source has a `brand` (`context` prints it): `dan` (Dan's own YouTube / Instagram / TikTok,
from the main Drive inbox) or `depthme` (DepthMe's channels, from the DepthMe inbox or the app).
Pieces inherit the source's brand; leave `brand` out of the slate and it is copied. You may set
`"brand": "depthme"` on a single piece of a Dan source when it is really DepthMe content (a book
carousel, an app/practice carousel); never the other way round without a reason in `notes`.

- **dan** pieces speak as Dan: his hooks, his voice, the Dan skills and memories as they are.
- **depthme** pieces speak as DepthMe: copy Dan's structure (hook, pacing, caption shape, carousel
  storyline), never his voice. No "I", no Dan's personal stories told as DepthMe's, no "subscribe
  to my channel"; the CTA points to DepthMe (the app). For the look of DepthMe video, read the
  `depthme-reel-style` skill. Taste: read the feedback rows of the same brand first.

## MODE=plan

1. **Context.** `python3 $H context`. Read the whole `feedback` list first: every `reject`
   reason and `fix` note is a taste rule for this batch, as binding as a memory note.
   `taste_stats` shows which recipes and formats Dan approves or rejects, per brand; lean toward what
   he approves for this source's brand.
   If `existing_pieces` is not empty this is a re-plan: do not duplicate pieces that exist.
2. **Classify.** Follow the `drive-intake` skill on the source and the transcript. Record it:
   `python3 $H set-kind --kind <vlog360|interview|meditation|talk|book_doc|broll>`.
3. **Route.** Pick the recipe(s):

   | kind | long-form 16x9 | Shorts 9x16 |
   |---|---|---|
   | `interview` (monk, guest, podcast) | `dan-cinematic-edit` (1) | `dan-shorts-chop` interview route |
   | `meditation` | `dan-guided-meditation` (1) | its own Shorts, up to 5 |
   | `talk` (Dan to camera, lecture, Q&A) | only if it stands as a video (usually none) | `dan-shorts-chop` |
   | `vlog360` flat export | `dan-masterpiece-edit` (1) | `dan-shorts-chop` |
   | `vlog360` raw `.insv` | none: the server cannot stitch 360. Plan nothing, return `{"ok": false, "error": "raw .insv needs the FlowState export"}` | |
   | `book_doc` | `dan-book-doc` (1) | Shorts from its strongest lines via `dan-shorts-chop` |
   | `broll` | none | none unless it has speech; return ok with 0 pieces and say so |

   **Carousels (any kind with speech):** add 2-4 `4x5` carousel pieces (Instagram/TikTok,
   1080x1350 slides) when the source has list- or lesson-shaped passages: "three things...",
   numbered steps, signs, mistakes, a teaching with clear points, a quote worth a slide each.
   Route them to `dan-carousel` for the slide writing. Carousels get **no render bundle**: the
   swipe app licenses the images and renders the slides itself. None when nothing is
   list-shaped; never pad.

   Open each recipe skill you use and follow its "Server mode" section exactly. If
   `.claude/skills/dan-carousel/` is not on the server yet, plan no carousels this batch and say
   so in `notes`.
4. **Decide the slate: 20-30 pieces** for a long source (memory "autonomous content batches":
   ~30 per long video, decide, don't ask). Fewer for a short source: one Short per complete
   thought, never padding. Shorts are 60-90 s complete thoughts with a hook and a natural ending
   (memory "shorts length & curiosity"). No two pieces on the same thought. Never anything on
   the MIT/AIT instructor training. Spell monk names as the memories say.
   For a big slate, split the work: one subagent per 5-8 pieces is fine; each subagent builds
   bundles for its own pieces only.
5. **Write the pieces.** One JSON list to `$DAN_WORK_DIR/slate.json`, then `python3 $H slate --file ...`:
   ```json
   [{"format": "9x16", "recipe": "dan-shorts-chop", "title": "Everything Has a Checkout Date",
     "hook": "first line on screen", "caption": "post text in Dan's voice ...",
     "hashtags": ["meditation", "buddhism"], "duration_s": 78,
     "platforms": ["youtube", "instagram", "tiktok"]}]
   ```
   Long-form gets `"platforms": ["youtube"]`. Caption and hashtags follow server-mode.md §3.
   A carousel is `"format": "4x5", "recipe": "dan-carousel"` with no `duration_s`, platforms
   default `["instagram", "tiktok"]`, and its slides (the shape `dan-carousel` defines):
   ```json
   {"format": "4x5", "recipe": "dan-carousel", "title": "3 signs your mind is running you",
    "hook": "cover line", "caption": "...", "hashtags": ["mindfulness"],
    "slides": {"storyline": "one line", "slides": [{"text": "...", "layout": "cover"},
                                                   {"text": "...", "layout": "point"}]}}
   ```
   Follow `dan-carousel` Server mode for the slide JSON (no `png_key`, `image_query` unless you
   picked a Storyblocks id). The helper numbers the slides. The piece stays `planned` until the
   app has drawn it (then `ready` or `qa_failed`); that is normal, not stuck, and a carousel that
   fails the app's QA is Dan's to fix in the Studio, never yours.
   Keep the returned `piece_id`s.
6. **One render bundle per video piece** (9x16 and 16x9; skip every 4x5). Build each with the recipe's bundle maker
   (`dan-shorts-chop/scripts/bundle/make_bundle.py ... --out $DAN_WORK_DIR/bundles`), then hand it over:
   `python3 $H submit-bundle --piece <piece_id> --dir $DAN_WORK_DIR/bundles/<job_id>`.
   `submit-bundle` refuses a 4x5 piece.
   The helper checks `render.sh`, fills `job.json` per CONTRACTS, uploads
   `bundles/<job_id>.tar.gz` and queues the render job. Fix every warning it prints
   (Mac paths, an ffmpeg call that ignores `$DAN_VENC`) and submit again; a new submit for the
   same piece replaces its queued job.
7. **Finish** with exactly one line of JSON as the last line of your answer:
   `{"ok": true, "kind": "talk", "pieces": 24, "render_jobs": 21, "notes": "one line for Dan"}`
   The orchestrator checks the queue itself; a plan that queued no render job and wrote no
   carousel counts as failed.

## MODE=refix

1. `python3 $H piece`. Two reasons (`REASON` in the prompt):
   - `fix`: Dan swiped up. `piece.fix_note` is his note. Change only what it asks, keep
     everything he did not mention. Also read `python3 $H feedback --limit 30` for context.
   - `qa`: the render failed QA. `piece.qa` lists the failed checks (`fail` / `failures`,
     e.g. freeze, black frames, loudness, caption doubles). Fix the cause, not the check
     (memory "final QA before delivery").
   **Carousel (format 4x5):** no bundle. Rewrite the slides the note asks about (keep the rest,
   same shape as in the plan, follow `dan-carousel`), write them to `$DAN_WORK_DIR/slides.json`
   and run `python3 $H set-slides --file $DAN_WORK_DIR/slides.json` (add `--caption "..."`,
   `--hashtags a,b`, `--title`, `--hook` when the note is about the post text). That sets the piece back to
   `planned` and the app redraws it. Then finish (step 4) with `"render_jobs": 0`.
2. Video pieces: if `last_render.bundle_exists` is false (R2 keeps bundles 3 days), rebuild the
   piece's bundle from scratch with its recipe (same piece, same plan, plus the note); the raw file and
   transcript are back in R2 before you start (the orchestrator restores them from Drive). Otherwise get the last bundle: `python3 $H get --key <last_render.bundle_key> --out $DAN_WORK_DIR/last.tar.gz`,
   unpack it in `$DAN_WORK_DIR/last/`, edit the plan/captions/scripts in `work/`, rebuild with
   the recipe's bundle maker (same `--piece-id`), then `submit-bundle` for the same piece.
3. If the note asks for new text (title, caption, hashtags) only, still rebuild when the text is
   burned into the video; caption/hashtag-only notes can be skipped: say so in `notes`.
4. Finish with one line: `{"ok": true, "pieces": 1, "render_jobs": 1, "notes": "what changed"}`.

## Rules that never bend
- Never post, schedule or call Postiz. Never change a piece's status yourself (the orchestrator
  and the app own statuses); the one exception is `set-slides`, which moves a carousel back to `planned`.
- Never print, copy or write any key or env value into a file, bundle or answer.
- Carousel slides keep the house look (black/yellow, no skewed sticker chips) as `dan-carousel` says.
- Bundles reference shared assets under `/assets/...` (fonts, sfx, music, LUTs), never Mac paths,
  and every encode goes through `$DAN_VENC` (Shorts finals: level 4.2, max 14 Mb/s).
- Never edit `vendor/`, `edits/`, `STATUS.md` or memory files.
- If something is truly impossible (corrupt source, no speech, raw 360), return `{"ok": false,
  "error": "..."}` in plain words: the orchestrator alerts Dan on Telegram.
