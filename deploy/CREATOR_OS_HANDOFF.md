# Handoff to Creator OS (VPS + RunPod), from the Mac engine session

Source of truth: https://github.com/AlexKalama/danmejia-engine (public, branch `main`, commit `dd16658` or later).
Your repo: `imodoiepale/creator-os`, branch `feat/multi-brand-vps`. AlexKalama has no push access there, so
pull from danmejia-engine.

Ground rules: never print, log or commit a key. Keys are typed by the owner on the server. Nothing posts without
a swipe-approve. Dan (brand `dan`) and DepthMe (brand `depthme`) share one Postiz workspace; James (brand `james`)
gets his own. Each brand's data and channels stay separate.

## 1. Pull the latest engine work

Merge these paths from danmejia-engine `main` into creator-os (keep your own `brands.json` and James changes):

- `library/lessons/` (47 rules from Dan's corrections plus README with the lesson format and approval loop)
- `library/REFERENCES.md` (approved finals per format) and the `CLAUDE.md` line telling every edit to read both
- `deploy/runpod/handler.py`, `deploy/runpod/README.md`, `.claude/skills/runpod-render/` (the BiRefNet download)
- `deploy/runpod/upload_library.sh` (now uses the saved `runpod` AWS profile instead of asking every run)
- `.claude/skills/dan-seo/`, `.claude/skills/dan-thumbnails/`, `research/seo/CHATGPT_SEO_CHAT.md`

Run `deploy/vps/sync_engine.sh` afterwards so the server copy of skills and lessons matches.

## 2. RunPod volume (08x2ind38y, EUR-IS-1, `creator-os-assets`)

1,757 of 1,763 asset files are on the volume (verified file by file from the Mac). Still missing, all fine:

| File | What happens |
|---|---|
| `models/birefnet-portrait.onnx` (928 MB) | The worker downloads the official BiRefNet v1 release on first use, checks size + sha256, and saves it to the volume (atomic, lock-protected). No action needed. |
| 4 Storyblocks clips in `storyblocks/video/` and `hub/ALL BROLLS/b roll hike.MOV` | Not needed on the volume: a render bundle carries the clips it uses. |

Optional, only if you want them on the volume anyway: start the cheapest CPU pod in EUR-IS-1 with
`creator-os-assets` attached, copy the files into `/workspace/assets/...` with `runpodctl receive` (the Mac sends
them), check the counts, then **delete the pod**. RunPod rejects multipart S3 uploads for the current key
(SignatureDoesNotMatch) and large single PUTs time out (524), which is why they are not there yet.

## 3. RunPod endpoint

- Image: build `deploy/runpod/Dockerfile.volume` (it lives in creator-os, not in danmejia-engine) with the merged
  `handler.py`, and push it to your registry.
- Serverless endpoint in **EUR-IS-1** with network volume `creator-os-assets` attached.
- GPU priority: RTX 5090 first, then RTX PRO 6000, then H100/L40S if 5090s are unavailable in EUR-IS-1
  (check availability in that datacenter first).
- Active workers 0, max workers 10, idle timeout 5 s, FlashBoot on, execution timeout per job.
- Set `RUNPOD_ENDPOINT_ID` (and the owner sets `RUNPOD_API_KEY`) in the server `.env`, restart the orchestrator.
- Test: `python3 deploy/runpod/rp.py bench "<a real 4K Dan source, 60 s+>.mp4" --seconds 60`. The first job also
  downloads BiRefNet once. Report seconds per stage and cost per job.
- Cost guard stays on: `RUNPOD_DAILY_BUDGET_USD` (default 10) and the hard stop when the queue is empty.

## 4. Postiz: option B (separate workspaces)

- The owner creates two accounts at https://post.engine.depthme.app/auth with email + password (not Google):
  `hello@depthme.app` (company "Dan Mejia", for brands dan + depthme) and `ijepale@gmail.com` (company "James
  Epale", for brand james). Strong passwords, typed by the owner.
- Add per-brand Postiz keys: `POSTIZ_API_KEY` for dan + depthme, `POSTIZ_API_KEY_JAMES` for james. The app's
  publisher picks the key by brand. Add a test that a james piece can never use the dan key, and the reverse.
- Once both accounts exist, set `POSTIZ_DISABLE_REGISTRATION=true` and restart Postiz.
- The "Sign in with Google" button needs its own OAuth client. Leave it unconfigured.

## 5. Lessons loop (WhatsApp + app)

Build what `library/lessons/README.md` describes:

- `hermes lesson: <rule>` in the WhatsApp/Telegram group creates a numbered proposal (DB table `lesson_proposals`:
  id, brand, text, source, status, created_at, decided_by).
- `approve <n>` / `reject <n>` in the group, or the app's Rules tab, decides it.
- On approve, the orchestrator (Claude) writes `library/lessons/<name>.md` in the documented format, links it from
  the affected skill, then commits and pushes with the reason and date. A swipe-up fix note that repeats 3+ times
  is suggested as a proposal automatically.
- Brand-aware: dan/depthme lessons go to this engine; james lessons go to his repo.
- Every plan and refix reads `library/lessons/` + `library/REFERENCES.md` first (the planner's system prompt must
  name both).

## 6. Done = report back with

- The merged commit hash on creator-os.
- Endpoint id and region, GPU list, and the benchmark (seconds per stage, cost per job).
- Both Postiz accounts exist and registration is locked.
- One test lesson proposed on WhatsApp, approved, and visible as a commit.

## 7. House style for every edit (2026-12-02)

Pull these from danmejia-engine `main` as well:

- **New skill `.claude/skills/dan-house-style/`:** one measured, cited spec of everything an edit must look and sound like.
  - `references/text.md`: every caption system, text animation curves, the giant Archivo word, the question opener, hook text, CTA/outro text.
  - `references/graphics.md`: the black/yellow HyperFrames kit, icons, explainers, dividers, cards, overlays, textures, the animation vocabulary, transitions, CTA, Shorts outro, banned list.
  - `references/broll-framing-sound-qa.md`: B-roll, 360 and interview framing, cutting, voice/music/SFX levels, structure per format, encode, the QA gate, delivery naming.
  - Its SKILL.md lists the open decisions Dan still has to make.
- **Every format skill links to it:** `dan-masterpiece-edit`, `dan-shorts-chop`, `dan-cinematic-edit`, `dan-book-doc`, `dan-guided-meditation`, `dan-360-angles`, `dan-brand-callouts`, `dan-autopilot`. `CLAUDE.md` and `library/STYLE_BIBLE.md` point to it too.
  - The planner's system prompt should name it next to `library/lessons/` and `library/REFERENCES.md`.
- **Stale rules corrected** (newest dated rule wins):
  - Shorts outro is `v_outro_a.mp4`, 4.0 s.
  - Shorts encode is high@4.2 with maxrate 10M / bufsize 6M.
  - 9:16 text centres on x 540 with 192 px margins.
  - Interview Shorts show only the speaker, with reactions only in the square card.
  - Giant words are Archivo Expanded Black, never stretched Bodoni.
  - Sticker chips, scan boxes and marker sweeps are banned.
- **`dan-masterpiece-edit`:** merged with the copy that only lived on the Mac (Temple of Truth rounds 3-4, the face-at-edge scan, the hook cut-out cache keyed by pixels).
- **`library/lessons/`:** refreshed from the latest corrections.
- **RunPod volume:** `deploy/runpod/stage_assets.sh` now also stages the house-style graphics kit `edits/book-doc/gfx/` (compositions plus the rendered `v_outro_*` Shorts outros and CTAs). It goes up with `deploy/runpod/upload_library.sh` under `assets/edits/book-doc/gfx/`.
- **VPS:** run `deploy/vps/sync_engine.sh` after merging, so the server's skills, lessons and memory match.

## 8. Shorts outro switch (2026-12-02): action needed on the server
Dan still received Shorts with the old outro. Cause: the Shorts builders hardcoded `DAN ESSENTIALS/SHORTS OUTRO FOOTAGE.mov`. Fixed in this repo:
- `.claude/skills/dan-shorts-chop/scripts/shanghai/sb.py`, `tools/cinematic/shorts_render.py` + `shorts_sound.py`, `.claude/skills/dan-guided-meditation/scripts/shorts_build.py` now end on `edits/book-doc/gfx/out/v_outro_a.mp4` (4.0 s, silent) and mix its three soft hits (whoosh 4 Low +0.05 s, HUD Screen - 01 +1.75 s, Flare two +2.55 s).
- `tools/assemble_short.py` now refuses to run.

On Creator OS:
1. Pull/merge this repo, then re-run `VPS=root@<ip> deploy/vps/sync_engine.sh` (or your own sync) so the VPS has the new scripts.
2. `v_outro_a.mp4` is already on the RunPod volume at `/assets/edits/book-doc/gfx/out/v_outro_a.mp4`; bundles map `edits/book-doc/...` there.
3. Rebuild any worker image or bundle template that copied the old scripts.
4. Search your own creator-os code: `grep -rn "SHORTS OUTRO FOOTAGE" .` must return nothing outside test baselines. Replace any hit with the path above and the three hits.
5. QA: the last 120 frames of every Short must be `v_outro_a`.

## 9. How the VPS engine is updated (done 2026-12-02 for d1efd6e)
The VPS is `hermes` (`~/.ssh/config`). Creator OS mounts `/opt/creator-os/engine` (a git checkout of creator-os, branch main) at `/engine`, `/opt/creator-os/claude-memory` as Claude's memory, `/opt/creator-os/assets` at `/assets`. Do NOT run `sync_engine.sh` against it (it now refuses). Instead:
```
ssh hermes 'cd /opt/creator-os/engine && sudo -u ubuntu git fetch -q https://github.com/AlexKalama/danmejia-engine.git main && git diff <LAST> FETCH_HEAD > /tmp/eng.patch && git apply --check --exclude=deploy/CREATOR_OS_HANDOFF.md /tmp/eng.patch && sudo -u ubuntu git apply --exclude=deploy/CREATOR_OS_HANDOFF.md /tmp/eng.patch'
rsync -a --include='*.md' --exclude='*' ~/.claude/projects/-Users-aktorking-Downloads-danmejia-engine/memory/ hermes:/opt/creator-os/claude-memory/ && ssh hermes chown -R 1000:1000 /opt/creator-os/claude-memory
```
`<LAST>` = the last danmejia-engine commit applied (now **d1efd6e**). The 2026-12-02 update is applied to the working tree but NOT committed there: some `.git/objects` dirs are root-owned, so `git commit` as ubuntu fails; Creator OS should fix ownership (`chown -R ubuntu:ubuntu .git`) and commit it as "Merge danmejia-engine d1efd6e". `v_outro_a.mp4` was added at `/opt/creator-os/assets/edits/book-doc/gfx/out/`.
