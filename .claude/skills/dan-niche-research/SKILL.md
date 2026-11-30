---
name: dan-niche-research
description: The researcher for Dan Mejia's niche (Buddhist wisdom, monk life, meditation, mindfulness, spiritual travel, faceless Buddhist documentaries). Finds the top-performing creators by searching YouTube and scoring every channel's real view counts (typical views and breakout rate, Shorts and long-form separately), downloads their best videos plus a control group, and measures what works - the exact hooks and first 3 seconds, pace and cuts, every transition named (flash, sunset/light-leak flash, dip, RGB glitch, blur, zoom, whip, dissolve, wipe, jump, cover frame), sound effects, the soundtracks (song name from platform metadata or Shazam fingerprint, plus tempo and mood), captions and graphics - then compares winners against each creator's own average and against Dan's channel and writes a findings report with concrete changes to test. Built on NextWork's creator-teardown plugin. Use it whenever the user says "research the niche", "who is winning in our niche", "top creators", "what's working", "analyse competitors", "what music / soundtracks are they using", "what transitions do they use", "find better hooks", "study @handle", "monthly research", or asks how to make Dan's content perform better, even if they don't name the skill. To study one named creator only, the creator-teardown skill alone is enough; to edit, use the edit skills.
---

# Dan niche research

Goal: find what the best creators in Dan's niche do that works, measured, and turn it into changes Dan can test. Numbers come from code; Claude writes the reading of them. The method, every output and its limits: `references/method.md`. What "the niche" means (search queries, creators Dan already studies, Dan's baseline): `references/niche.md`.

Python: `P=~/.ai-video-editor/venv/bin/python`. Teardown scripts: `CT=vendor/ai-video-editor/plugins/creator-teardown/skills/creator-teardown/scripts` (never edit `vendor/`). Run from the engine root. A run is named by date: `RUN=2026-11-20`.

## 0. Before starting
- `python3 $CT/fetch.py doctor` must say `Ready.` (else the creator-teardown setup).
- **Disk:** check `df -h .`. Each Short is 20-60 MB at 1080p; videos are deleted after measuring (step 4), so keep ~2 GB free per creator in flight. Do not run while a render is short of space.
- Say the plan and the time first: ~1 min per creator to rank, ~3-5 min per creator for the full teardown of 8+2 videos.

## 1. Find the top creators
```bash
$P .claude/skills/dan-niche-research/scripts/discover.py search $RUN            # the queries in references/niche.md
$P .claude/skills/dan-niche-research/scripts/discover.py rank $RUN --top 30     # Shorts tab + long tab of every channel found
$P .claude/skills/dan-niche-research/scripts/discover.py add $RUN <handle> --platform tiktok   # TikTok / Instagram by hand
```
Read `research/$RUN/creators.md`. Pick 6-12 creators to tear down: the top by score, plus the creators Dan already studies (niche.md) and anyone the user named. Prefer a mix: Shorts winners for the Shorts, long-form winners for the book doc and meditations. A high score with 0 % breakouts = consistent; a high breakout share = a repeatable hook. Show the pick in one line and go on.

## 2. Tear down each picked creator (creator-teardown, quick mode plus)
```bash
python3 $CT/fetch.py list <handle> --platform youtube --limit 40       # tiktok / --urls picks.txt for Instagram
python3 $CT/run.py $CT/visual.py download <handle> --top 8 --control 2
python3 $CT/fetch.py transcribe <handle> --top 8 --control 2
python3 $CT/metrics.py <handle>
python3 $CT/run.py $CT/visual.py measure <handle>
python3 $CT/run.py $CT/look.py measure <handle>
python3 $CT/run.py $CT/graphics.py measure <handle>
python3 $CT/run.py $CT/sound.py measure <handle>
python3 $CT/run.py $CT/report.py build <handle>
```
Gemini passes (`gemini.py look`, `gemini.py kinds`) add named fonts and transitions when a key is saved; skip them when `gemini.py` exits 2. Never ask for a key in chat. Several creators can run at once (one Bash call each, or one subagent per creator for big runs; each agent runs only these commands and reports the summary lines).

## 3. Soundtracks and transitions (this skill's scripts, while the videos are still on disk)
```bash
$P .claude/skills/dan-niche-research/scripts/soundtrack.py measure <handle> [--shazam]
$P .claude/skills/dan-niche-research/scripts/transitions.py measure <handle>
```
- `soundtrack.py`: song from platform metadata; with `--shazam` (needs `shazamio` in the tool venv) a fingerprint of three 12 s music windows; tempo, beat strength and a mood tag (ambient / cinematic / lofi / beat / none) either way.
- `transitions.py`: names every cut (flash, flash-warm, dip, glitch, blur, zoom, cover-frame, whip, dissolve, mask, match, jump, hard) with the effect that rides on it.

## 4. Free the disk
`rm creator-teardowns/<slug>/video/*.mp4` once steps 2-3 are done for that creator (the JSONs, sheets, transcripts and audio stay). Never delete anything outside the run's creators.

## 5. Dan's baseline
Run steps 2-4 for `danfreemind` (his Shorts) in the same run with the same tools, so the comparison is fair (`--top 20 --control 5`, or the whole channel when it is small).

## 6. What works
```bash
$P .claude/skills/dan-niche-research/scripts/synthesize.py $RUN
```
It writes `research/$RUN/videos.csv`, `findings.json` and `FINDINGS.md` (winners vs the rest vs Dan for every measure, the transition mix, the hook bank, the soundtrack board). Then write `research/$RUN/REPORT.md` on top of it (template in `references/method.md` §6):
- **What winners do** that the rest don't, only where the n allows it (n < 5 a side = a lead, not a finding; say so).
- **Hooks:** the 10 best opening lines rewritten as patterns Dan can say ("Number + promise", "the question his viewer is asking"), never their words copied.
- **Soundtracks:** songs and moods winners use; for each, whether Dan may use it (licensed library: DAN SOUNDTRAX, Storyblocks plan has no music) or the nearest mood in DAN SOUNDTRAX.
- **Transitions and pace:** the mix winners use vs Dan's, in his own vocabulary (sunset flash, camera click, whip).
- **Dan's gaps:** 3-7 concrete tests, each with the number it should move and which skill it changes (dan-shorts-chop, dan-masterpiece-edit, dan-cinematic-edit, dan-guided-meditation, dan-book-doc).

Publish REPORT.md as a page (Artifact) for Dan and give the link. Findings are proposals: they change a skill, memory or `library/STYLE_BIBLE.md` only after Dan says yes, and where a finding contradicts one of Dan's own rules (memory), his rule wins and the report says so.

## Rules and why
- **Patterns, never copies.** Their footage, music, voice and words stay in `creator-teardowns/` for measurement; nothing of theirs goes into Dan's videos. Songs are named so Dan can license them or pick a similar licensed track.
- **Winners against the creator's own median**, not raw views: a big channel's average video is not a lesson. Always keep the control videos.
- **Measured beats named:** where the Gemini look and the code disagree, the code wins and the report says both.
- **Small n is a lead.** Two videos prove nothing; say the n next to every claim.
- **Never post, comment, follow or log in** anywhere. Public pages only; Instagram needs pasted reel links.
- **Monthly rhythm:** a new run per month (new folder), compared with the last run's `findings.json`.
