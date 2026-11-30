---
name: depthme-daily-10
description: DepthMe's daily slate of 10 organic pieces (reels, Shorts and carousels for DepthMe's own TikTok, Instagram and YouTube) - the fixed 10 slots with their format (9x16 or 4x5), device template, hook pattern, psychological trigger, the guide or feature each piece sells (Morning Intentions, Shadow Work, Vision Quest, Night Reflections, the Journal, own-voice playback, streaks), platforms and posting time; a 7-day topic rotation; the pieces rows in deploy/CONTRACTS.md terms (brand depthme); and the five HyperFrames templates (dm-hook-captions, dm-affirmation-claim, dm-signs-list, dm-journal-prompt, dm-carousel-mood) that render them. Built from the 20 Nov 2026 niche study (research/depthme/2026-11-20/REPORT.md). Use it whenever someone asks for "today's DepthMe content", "the 10 a day", "DepthMe slate", "plan DepthMe posts", "DepthMe reels / carousels / Shorts for this week", a DepthMe content calendar, a new DepthMe piece from one of these templates, or when the autopilot plans a depthme day, even if the skill is not named. The look and script rules live in the depthme-reel-style skill; read both.
---

# DepthMe daily 10

DepthMe posts 10 pieces a day: 7 videos (9x16) and 3 carousels (4x5). Every piece is a `pieces` row with `brand = 'depthme'`, waits for a swipe-approve in the app, and is posted by Postiz into its slot. Nothing posts without the approve.

Read before planning:
- `research/depthme/2026-11-20/REPORT.md`: why each slot exists (numbers, n, winners vs control).
- `~/.claude/skills/depthme-reel-style/SKILL.md` and its references: `hook-bank.md` (openers by pattern), `psychology-playbook.md` (the trigger each slot pulls), `carousel-playbook.md`, `research-2026-11.md`, `product-facts.md` (what DepthMe may claim), `script-playbook.md` (the bridge to the product).
- The `feedback` rows of brand depthme (content-db skill): what was rejected and why beats this file.

## The rules that come from the data

1. **Hook on screen at frame 0, voice from 0.0 s.** 70% of studied winners show text in the first frame (64% of the rest) and every one starts talking at 0.0 s: it is the entry ticket, not the edge. No logo, no greeting, no build-up.
2. **Short sentences, one idea, 15-60 s.** The clearest craft signal in the study: winners use shorter sentences than their own creator's average posts at 10 of 14 creators (longer at 1); pooled, 8 vs 9.8 words. Winning videos ran a median 52 s vs 60 s; faceless winners 5-45 s. Long only when a voice carries it.
3. **Every piece asks for one specific reply**: a claim ("Comment 'I claim it'"), a score ("how many did you get?"), an answer to a prompt, or a name ("send this to the friend who..."). Comments in the winners are people doing exactly that, by the thousands.
4. **Spread the 10 across platforms; never 10 on one account.** Posting volume and views are unrelated (ρ = −0.03 over 168 TikTok accounts); the accounts with a 50K+ median post a median 0.6 a day; Innertune posts 1.9 a day on TikTok for a 2.7K median. So each slot below names 1-2 platforms: TikTok gets 4 a day, Instagram 5, YouTube Shorts takes the cross-posts.
5. **Native beats designed.** Carousels that look native to the feed (mood image, one plain sentence) reach 1.8M median; designed infographic templates and collages sit at the bottom. Video graphics stay quiet: one word lights, one ring ripples.
6. **The product comes last and is specific.** Name the guide or feature that does what the piece just taught; never "download" (the app is web-only for now: depthme.app, "Train your mind").
7. **Never copy** their words, hooks verbatim, images, audio or faces. Patterns only.

## The 10 slots (times are US Eastern; Postiz schedules them)

| # | Time ET | Format | Template | Device | Trigger | Sells | Platforms |
|---|---|---|---|---|---|---|---|
| 1 | 07:00 | 9x16, 25-35 s | dm-affirmation-claim | Say-it-with-me morning affirmations, "your turn" beats, "Comment 'I claim it'" | identity + participation | Morning Intentions | tiktok, youtube |
| 2 | 08:30 | 4x5, 6-8 slides | dm-carousel-mood | Journal / shadow-work prompts on mood art (save magnet) | self-insight + save | Journal, Shadow Work | instagram |
| 3 | 11:00 | 9x16, 18-25 s | dm-signs-list | "N signs your inner voice..." with self-score | relatability + self-diagnosis | Shadow Work | tiktok, youtube |
| 4 | 12:30 | 9x16, 40-60 s | dm-hook-captions | Voice lesson: a reframe of the inner voice, then the bridge to own-voice | curiosity gap + transformation | Core loop (your day, your voice) | instagram, youtube |
| 5 | 14:00 | 4x5, 5-7 slides | dm-carousel-mood | Psychology of the inner voice, one idea per slide (share magnet) | curiosity + validation | Personalised affirmations | tiktok |
| 6 | 16:00 | 9x16, 12-16 s | dm-journal-prompt | "Day N / 30" series prompt, answer in the comments | series habit + open question | Vision Quest or Shadow Work (alternate) | tiktok, youtube |
| 7 | 18:00 | 9x16, 30-45 s | dm-hook-captions | Product moment: hear a line in your own voice (real app screen, real voice sample) | parasocial voice + curiosity | Own-voice playback (Premium) | instagram |
| 8 | 19:30 | 4x5, 5-8 slides | dm-carousel-mood | Signs you're healing / habits that changed my evenings | validation + identity | Streaks, 7-Day Ritual Challenge | instagram |
| 9 | 21:00 | 9x16, 25-40 s | dm-affirmation-claim | Night affirmations over the orb on water (calm, slow) | relief + belonging | Night Reflections | instagram, youtube |
| 10 | 22:30 | 9x16, 12-16 s | dm-journal-prompt | "Night N / 30" reflection question | open loop to tomorrow | Night Reflections | youtube |

Per account per day this gives **TikTok 4** (slots 1, 3, 5, 6), **Instagram 5** (2, 4, 7, 8, 9; two are carousels) and **YouTube Shorts 6** (cross-posts of 1, 3, 4, 6, 9 plus slot 10). Big personal accounts sustain 3-5 a day (Jay Shetty, Mel Robbins), faceless winners 0.4-1; a new account starts in between and earns more slots with its numbers. YouTube carries the extra volume as a test, since no studied account showed what Shorts volume does. Start there; let `post_metrics` move it (a platform whose per-post median falls two weeks running loses a slot).

Why these times: winners in the studied accounts were posted 16:00-24:00 UTC (64% of 184 winners vs 59% of 403 others), 11:00-19:00 ET; the hour barely separates winners from the rest, so the slate follows DepthMe's own day instead (morning ritual early, night ritual late) and keeps the reach pieces (3, 4, 5, 7) inside 11:00-19:00 ET.

## The 7-day rotation (topic of slots 3, 4, 5, 8)

| Day | Theme | Slot 3 signs | Slot 4 lesson | Slot 5 carousel | Slot 8 carousel |
|---|---|---|---|---|---|
| Mon | The inner critic | signs your inner voice is a critic | the meanest voice is yours | why the brain repeats the worst sentence | signs you're becoming kinder to yourself |
| Tue | Overthinking at night | signs you replay conversations | the 2am rerun | what rumination is doing for you | evening habits that quiet the replay |
| Wed | Inner child | signs you learned to earn rest | the sentence you heard at eight | what your inner child still believes | small proofs you're re-parenting yourself |
| Thu | Self-talk and identity | signs you talk to yourself like a manager | words become beliefs | the label you never chose | signs your self-talk is changing |
| Fri | Shadow work | signs you're projecting | the trait that annoys you | what jealousy is pointing at | prompts to meet your shadow |
| Sat | Future self (Vision Quest) | signs you're outgrowing an old life | acting as if, honestly | letters to your future self | habits of people who keep promises to themselves |
| Sun | Rest and reset | signs you're exhausted, not lazy | rest is not a reward | the Sunday dread, explained | a gentle reset for the week |

Slots 1, 6, 9, 10 keep their guide every day; their lines change daily. The series counters in 6 and 10 run 1-30, then a new 30 starts with a new name. Never post two pieces on the same thought on the same day.

## Writing each piece

- **Hook:** pick a pattern from `hook-bank.md`, write it fresh in DepthMe's words, ≤ 12 words, visible at frame 0.
- **Trigger:** say which one the piece pulls (`psychology-playbook.md`) and make the ask match it (claim, score, answer, send).
- **Script (slots 4, 7):** `script-playbook.md` arc, 110-150 words for 45-60 s, voice from frame 0, bridge to the guide in the last 15%.
- **Affirmations (1, 9):** 5-7 lines, each ≤ 10 words, first person, present tense, no promises about money, health or outcomes; 2.2 s of silence after each line for "your turn".
- **Signs (3):** 3-5 signs, each a concrete behaviour (never a diagnosis), ≤ 9 words.
- **Prompts (6, 10, carousels 2):** open questions that can't be answered yes/no; one per slide or video.
- **Caption:** one line with the search word + 3-5 hashtags (carousels: a few words only). Never explain the piece in the caption.
- **Claims:** only what `product-facts.md` allows. No health claims (Meta personal-attributes rule), no invented reviews or numbers.

## In the contract (deploy/CONTRACTS.md)

Each slot is one `pieces` row: `brand: "depthme"`, `format` `9x16` or `4x5`, `recipe` = the template id for videos (`dm-hook-captions`, `dm-affirmation-claim`, `dm-signs-list`, `dm-journal-prompt`) or `dan-carousel` for carousels (the app's renderer; see "theme" below), `title`, `hook`, `caption`, `hashtags` (3-5), `duration_s` (videos), `platforms` (from the slot table), `scheduled_at` (the slot time). Slate JSON example (autopilot `slate --file`):

```json
[{"format": "9x16", "recipe": "dm-signs-list", "brand": "depthme", "title": "4 signs your inner voice is working against you",
  "hook": "4 signs your inner voice is working against you", "caption": "inner voice signs most people miss",
  "hashtags": ["shadowwork", "innervoice", "selftalk", "healing"], "duration_s": 20.2, "platforms": ["tiktok", "youtube"]},
 {"format": "4x5", "recipe": "dan-carousel", "brand": "depthme", "title": "Journal prompts for the nights your mind won't switch off",
  "hook": "Journal prompts for the nights your mind won't switch off", "caption": "journal prompts for overthinking",
  "hashtags": ["journalprompts", "journaling", "shadowwork"], "platforms": ["instagram", "tiktok"],
  "slides": {"storyline": "prompt list", "slides": [{"text": "Journal prompts for the nights your mind won't switch off", "layout": "cover", "image_query": "night lake stars"}]}}]
```

**Video bundles:** copy the template folder into the bundle, write `vars.json` (the template's variables) and set the root `data-duration`; `render.sh` runs `npx hyperframes render --variables-file vars.json --quality delivery --output out/video.mp4`, then the level 4.2 / 14 Mb/s encode from `tools/venc.py`, `out/thumb.jpg` from frame 0.5 s, `out/qa.json`. Voice lines come from the DepthMe voice (ElevenLabs, the voice the founder picked; never the user's cloned voice without consent); word timings from `templates/tools/words.py`. Music: licensed, drum-free, soft (never a trending song we don't license).

**Carousels** go through the app's renderer like Dan's, but need the DepthMe theme (see the report's "Contract changes needed"); until it exists, render the slides with `dm-carousel-mood` (`templates/tools/carousel_pngs.sh`) and attach them by hand.

## Templates (`templates/`)

| Template | Device | Variables you fill | Sample |
|---|---|---|---|
| `dm-hook-captions` | Frame-0 text hook that shrinks into the chapter tag, word-lit karaoke captions, gold key words, CTA pill + orb ripple | hook, hookKey, tag, art, voice, music, words (timings), keywords, hookOut, cta, ctaSub, ctaAt | `out/depthme/templates/dm-hook-captions.mp4` |
| `dm-affirmation-claim` | Hook alone for 2 s, then one affirmation per beat with a counter, "your turn" silence, ripple from the orb, "Comment 'I claim it'" | tag, hook, lines, lineStarts, voiceEnd, art, voice, music, claim, cta | `out/depthme/templates/dm-affirmation-claim.mp4` |
| `dm-signs-list` | Cover title, big outlined numbers, a box the viewer ticks, score dots, "How many did you get?" | tag, title, titleKey, signs, perSign, cover, ask, askSub, art, music | `out/depthme/templates/dm-signs-list.mp4` |
| `dm-journal-prompt` | "DAY 07/30", the question typing onto a midnight journal page with a pen-tip glow, a 4 s answer ring, "answer in the comments" | day, of, series, question, pauseLine, ask, cta, art, music | `out/depthme/templates/dm-journal-prompt.mp4` |
| `dm-carousel-mood` | 4x5 slides: DepthMe art + one plain centred sentence, counter and handle | slides, arts, handle | `out/depthme/templates/dm-carousel-mood/slide-*.png` |

Each template is a HyperFrames project (`npx hyperframes check`, `snapshot`, `render`); defaults hold a working sample. `templates/_assets/` keeps the shared fonts (Outfit, JetBrains Mono, a serif italic stand-in until Instrument Serif's file is added) and DepthMe's own guide art; `templates/tools/` has `words.py` (word timings), `lines_voice.py` and `bed.sh` (sample-only voice and pad), `set_default.py`, `carousel_pngs.sh`.

Text sits in the area TikTok, Reels and Shorts all leave clear (what `npx hyperframes check` tests): y 288-1248, x 120-888, narrowing to x 120-780 below y 840 where the action rail widens. The orb and ripples may sit lower; they are decoration.

## Learning loop

After 7 days, read `post_metrics` per slot (views, saves, shares, comments per view) against these targets from the study, and change the slate, not just the hooks:
- reels/Shorts: a breakout is ≥ 3x DepthMe's own 14-day median; studied niche breakout rates were 18-35%.
- carousels: saves/view ≥ 2.5% (prompts ≥ 8%), likes/view ≥ 9.8%.
- a slot below its account's median two weeks running gets a new device, not a new caption.
Record what changed in this file with the date and the numbers behind it.
