# 360 travel vlog workflow: a folder of .insv clips to the finished long-form

> Look and sound numbers for every stage (captions, graphics kit, text motion, textures, B-roll, framing, mix, encode, QA, banned list): `.claude/skills/dan-house-style/`.

This is the complete process behind **"Everything Has a Checkout Date" (Shanghai, 2026-11-15 to 11-17)**. Dan approved it after six rounds of notes. Every rule here comes from one of those notes. The worked example is `edits/shanghai-wisdom/work/`, the reusable skill is `.claude/skills/dan-masterpiece-edit/`, and the shared look is in `library/STYLE_BIBLE.md`.

The final film:
- 4K, 30 fps, about 16:45.
- Hook montage, then the welcome clip, title, body, and end screen.
- Loudness about -15.8 LUFS with peaks around -1.7 dBFS.
- No black or frozen frames.

Python runs as `~/.ai-video-editor/venv/bin/python`. ffmpeg and ffprobe are in `~/.local/bin/`. Long jobs run under `nohup caffeinate -i ... & disown`; without it, idle sleep froze 4K encodes.

---

## 0. The shape of the film

| Part | Length | What it is |
|---|---|---|
| Hook montage | ~10 s | 3 short lines that are complete sentences, each word animated, giant yellow word behind Dan, sunset flash and click between lines, flare riser into the welcome clip |
| Welcome clip | 4.5 s | DAN ESSENTIALS intro clip, muted, music only, reads www.depthme.app |
| Title | 3.6 s | Title card; the body song starts on its first frame |
| Body | 15-16 min | Story in place order. Dan is centred, mostly full body. Real 360 turns to what he talks about, black and yellow explainers, captions on every word |
| End screen | 12.8 s | THANKS FOR WATCHING 2, appended as is; music fades out over the last 2 s |

The music never drops out:
- **Song 1** covers the montage and the welcome clip.
- **Song 2** covers the body. It is a drum-free bed per location, with 3 s crossfades.

## 1. Intake (once per trip)

1. **Collect and order** the .insv clips into `.../CLAUDE EDIT RAW FILES/<Trip>/RAW 360 insv/`, renamed `NN_D1_<local time>_<orig>`. Keep a `RENAME_LOG.txt`.
2. **Extract the audio** at 48 kHz 24-bit from stream `0:a:0` of each .insv (`ex48.sh`) into `audio48/NN.wav`. Dan is on the back lens (stream 1).
3. **Dan exports one 2:1 equirect MP4** of all clips from Insta360 Studio into `.../FLOWSTATE 360 MP4/`.
   - Settings: **FlowState on, Direction Lock off, Denoise off.**
   - The source rate is 30.000 fps, so the whole timeline renders at 30 fps. Converting to 29.97 dropped a frame every 33 s.
4. **Find each clip inside the export** by audio cross-correlation (`align_export.py`, writes `export_offsets.json`). `reframe.OFF[clip]["start"]` gives each clip's start.

## 2. Know the footage

1. **Transcripts.** Run large-v3 on every clip with a prompt of place and app names plus fillers (`tx2.py`, writes `tx2/NN.json`). For busy scenes, a local 25 s-window pass is much tighter (`tx_local.py`, `probe.py`).
2. **Voice clean per clip** (`clean.py`, writes `clean/NN.wav`):
   - stereo to mono
   - wind high-pass at 95 Hz (doubled on windy clips)
   - RNNoise at mix 0.92
   - afftdn
   - de-ess
   - close-mic EQ: +1.5 dB at 150 Hz, -2.5 dB at 360 Hz, +2.2 dB at 3.2 kHz, +1 dB at 10 kHz
3. **Dereverb by place** (`dereverb_clips.py`, writes `clean2/NN.wav`): Lebart late-reverb suppression with some dry signal blended back.
   - Echoey halls get a longer RT60.
   - Vehicles and tunnels get **little or none**. Dan heard "the voice seems eaten up". The tunnel ride ended up as raw voice with high-pass and afftdn only.
4. **Face track** (`track.py`): YuNet on wrap-padded equirect frames at 4 fps, writing `track_*.json` and `track_all.json`. Make it robust to strangers' faces and vehicles, which once spun the camera.
5. **Contact sheets** of every clip, so you know what the 360 sphere holds in every direction (the entrance sign, the other side, the view ahead).

## 3. Plan before cutting (Dan asks for this every time)

Write `STORY.md` (the paper edit) and `PLAN.md`:
- **Story order:** follow the places as they happen, not the clip order.
- **Hook candidates:** short, complete, intriguing sentences that relate to the message without giving away the payoff.
- **Picture plan:** where to turn the 360 camera, which concept B-roll, and where the graphic beats go.
- **Music per location.**
- **Shorts candidates.**
- **Questions for Dan.**

Then build a **60-90 s sample** (Checkpoint A) and get his yes before the full render.

## 4. Word-level edit: `full_edl.py`, writes `full/edl.json` and `full/edl_audit.txt`

- **Pieces are chosen by phrase**, never by timestamp:
  - `P(clip, "first words", "last words", hint)` picks a span by its words.
  - `R(clip, a, b, pause)` takes raw times when a piece needs exact control.
  - `M(src, dur)` adds a mute picture beat.
  - Options on a piece: `sec=` (the music section), `tag=` (an anchor for beats), `pic=` (a framing hint), `split=`.
- **Every boundary moves into a real silence on the waveform** (`edges.py`): energy below the floor + 7 dB for at least 80 ms.
  - Whisper's word ends are often 0.3-0.8 s early, so never cut on them.
  - When a boundary has no clean silence, merge the two pieces. The audit says so.
- **Pauses:** about 0.3 s at sentence ends, 0.16 s at commas, nothing over about 0.75 s.
  - When Dan is busy (paying, turning around with the stick), cut the dead air but keep the scene.
- **Keep information.** Cut only fillers, true repeats, false starts and stutters ("the... the subway").
  - Dan notices when a line, a reaction or a CTA disappears. "So crazy, bro." was cut at 12:37 and he asked about it.
- **Audits:**
  - `full_tx.py` re-transcribes the finished voice.
  - `splice_check.py` prints every splice with the words heard next to the words intended.
  - Check that no source time is played twice.
  - Check that no half-word or breath of a removed word bleeds in.

## 5. Voice: `full_voice.py`, writes `full/voice_cut.wav` and `full/voice_final.wav`

1. Cut frame-exact from `clean2/`. Add 30 ms equal-power crossfades **only at real splices**; continuous source joins get no fade.
2. Level phrase by phrase to -22 dB (±6 dB).
3. Optional `RIDES` per clip, used gently. A +12 dB ride once over-pushed the voice into the compressor ("trashy").
4. Final chain: soft downward gate, then compressor 2.2:1, then loudnorm to -19 LUFS, true peak -3 dB.

## 6. Picture plan: `full_plan.py` (cutaways and beats, anchored on words)

`at(clip, phrase, hint)` and `tl(clip, raw_t)` map raw word times onto the body timeline, so a re-cut never breaks the plan.

**Cutaways** replace frames of the Dan shots; the audio is untouched. Each is a tuple of start, length, source, and a force flag.

| Source | What it shows | When to use it |
|---|---|---|
| `("turn", yaw, pitch, fov[, yaw_end, fov_end])` | A hard cut to the real view inside the 360 sphere, held with a slight drift or a designed slow push | The default for "look at this" moments. Dan: "rather a hard cut than long pans" |
| `("look", ...)` / `("pov", clip, pitch, fov)` | What Dan is looking at | |
| `("tunnel", raw_a)` | The view straight down the tunnel axis, measured with optical flow | Light-show rides |
| `("card", clip, raw_a, yaw, pitch)` | A **foreshadow card**: a rounded card with a soft shadow on a white mesh, so it reads as a flash-forward | Teasing a later moment |
| `("broll", key, ss)` | Concept B-roll that cannot be mistaken for his location (planes, archive, Miami) | **Never stock of a place he is in.** Turn the 360 instead |

- **Held looks away from Dan** (the Alipay payment, v2j) are ONE continuous shot with no cuts, even across audio splices, because the picture reads the raw continuously.
  - Point it at a composition: subject centre-left, the graphic's third left open.
  - Lock it on the subject with `shop_track.py`: a phase-correlation drift track, smoothed with sigma 0.8 s.
- **Beats** (`beats()`) are graphic windows `(t0, t1, offset)`. Cutaways never land in a beat unless forced.

## 7. Shots: `full_shots.py` + `reframe.py`, writes `full/shots.json`

**Framing**, measured on Dan's own footage. The camera is an arm's length away on a stick.

- **FULL** is the default, about 70-80 % of Dan's screen time.
  - It is a level stereographic projection: head to legs, the horizon flat, verticals upright. The hand and grip showing at the bottom is accepted.
  - The frame slides down like a tilt-shift lens; `hu` is about 2.5-2.7 units.
  - The top sits 13° above the cap. Use more headroom when he leans in.
  - Alternate two scales so FULL-to-FULL jump cuts still read as a cut.
  - Long takes push in slowly.
- **WIDE** (112°) is for variety. **MEDIUM** (98°) is rare. **CLOSE** is never used: close crops of the 5.7K sphere look blurry.
- **Dan is always centred**, never skewed or distorted ("my hands don't look big or my head").
  - The glide path lags at most 28° (FULL) or 14° (rect).
  - Where the smoothed path falls far behind him, follow tighter (lag 12 / 8).
  - The opener after the welcome clip is centred from frame one (`tight`), with no reveal pan.
- **Cuts:**
  - Every editorial splice changes size.
  - Long takes get picture cuts in word gaps every 5-8 s.
  - Shots under 12 frames merge into a neighbour, so there are no flash slivers.
- **Turns:** smooth and fast, with a directional pan blur of half the frame-to-frame travel. Never stacked ghost copies; Dan saw those as choppy and hazy.
- **Seam bug:** compute longitude as `atan2(x, z_pitched) + yaw`, and wrap only after upsampling. Otherwise horizontal lines move.
- **Dark footage** (inside a vehicle): cover it with the lit view ahead or his own meditation B-roll (`DAN BROLL (Drive)`). A gamma lift doesn't rescue black.
- **Caching:** shot files are content-hashed (`full/shots/<md5>.mp4`), so a fix only re-renders what changed.
- **Angle variety (2026-11-20):** the `dan-360-angles` skill (`.claude/skills/dan-360-angles/`) plans angles per beat from the
  transcript cues and the sphere's points of interest: FULL/FULL2, WIDE, MEDIUM, PUSH, PULL, HERO, REVERSE, LOOK, SWING, WHIP,
  PLANET, THIRDS, AHEAD. It renders every variant as a preview, opens a live board (pick, play, switch the playing beat with 1-5,
  cut, stitch draft/HQ) and exports `shots_chosen.json` in this section's shot format. Rules: every splice changes size, never two
  views without Dan in a row, PLANET at most once per 2 min. Calm by default (one motivated move per ~20 s, 4-9 changes per minute) because the engine adds captions, graphics and B-roll on top; lively (10-16 per minute) only for hooks and fast Shorts.

**Render:** `render_full.py <w> <W>` (parallel workers; atomic `.partN` writes). Then **assert that every shot is 30/1 with its planned frame count.** Shanghai v2's first build froze for up to 68 s on stale 29.97 fps B-roll.

## 8. Intro montage: `full_hook.py` + `hook4.py shots|matte|mg|comp|all`

- **Three lines, ~10 s.** Each is a **complete sentence** that sounds like an intro. None starts mid-thought or with "because". Open with the most intriguing line and don't give away the payoff.
  - Shanghai: "These people, they're living in the future." / "You don't have to do things. You get to do things." / "One of the things I realized through traveling is that everything has a checkout date."
  - Each line is cut in measured silences. Word times come from local large-v3 checked against the waveform.
- **Picture:** Dan WIDE on the glide path with a slow push and a size change on every cut.
  - A short real insert is allowed on a line, for example a walking traveller on "through traveling".
- **Every spoken word animated:**
  - YU-Helvetica white lines, Bodoni-H yellow emphasis.
  - Placed **centred lower-middle**, never at the top.
  - An emphasised word goes on its own yellow line, so mid-phrase emphasis needs a `/` phrase split.
- **Giant word BEHIND Dan** on the punch word:
  - Font: **Archivo Expanded Black** (wght 900, wdth 125), yellow #FFE300, ink texture, white-to-yellow wipe, glow.
  - Two-word phrases are stacked.
  - Dan is cut out with BiRefNet (key frames + optical flow).
  - Shanghai's giant words: FUTURE / GET TO / CHECKOUT DATE.
- **Between lines:** a very short sunset flash plus one camera click and nothing else.
  - End on a **flare riser peaking exactly on the cut** into the welcome clip.
  - **No SFX over the welcome clip.**
- **Sound:** every hook line is normalised on its own to -19 LUFS before a shared compressor and loudnorm. The three lines sit within about 1.5 dB of each other ("high quality, professional, consistent sound").

## 9. Motion graphics: `mg2_build.py` (+ `full_gfx.py` layers)

- **Style:** black and yellow animated explainers.
  - Yellow #FFE300, white, near-black, print textures, thin yellow rules.
  - Kinetic text with sci-fi in and out.
  - **Premium animated line icons that move**: Apple-feel, never cartoony.
  - Each graphic explains the idea at a glance. Phone mock-ups play the steps: QR scan line, then ¥5 amount, PAY press, security dots, PAID check.
- **Not this:** frosted glass cards or one template everywhere ("the video looks very plain"), and no Bodoni giant-word posters in vlogs.
- **Build:** one HyperFrames/GSAP composition per beat under `full/mg2/<name>/`, rendered 4K ProRes 4444 with alpha. Times come from `at()`/`tl()`, so a re-cut is a rebuild plus a re-render.
- **Layout contract (1080 space):**
  - Dan is a centred full-body figure at x ≈ 650-1270.
  - Captions sit at y 850-1005.
  - Graphics go in the left third (x 40-625), the right third (x 1295-1880) or the top band.
- **Timing:** finish the spoken word and the idea before a graphic or picture beat starts. Elements arrive one by one on the spoken words. About one beat every 40-60 s, only on the information that matters (apps, prices, steps, tips, places, the thesis).
- **Location stamps** (BUND SIGHTSEEING TUNNEL, PUDONG, LAST NIGHT) are big caps with a small sub-line and an icon, used as chapter markers.
- **CTA / subscribe:** the whole stack sits above Dan's head, on the same textures, timed to the spoken line.

## 10. Captions: `full_caps.py`

- Every spoken word, as phrases.
- Style: **Public Sans Italic 47 px (1080 space), pure white #FFFFFF, yellow #FFE300 occasionally on important words, soft black outline / very soft shadow** (Dan 2026-12-02; cream is retired), no box, soft entrance, bottom centre.
- Words are the large-v3 list of each raw clip, keeping exactly the words whose middle lies inside a kept segment.
- A spelling map fixes names and apps (Alipay, Amap, DiDi, Pudong, Bund, QR, ...).
- Lint for doubled words. The long Whisper pass invents them, so confirm each with a local large-v3 probe before cutting audio.

## 11. Mix: `full_audio.py`, writes `full/mix.wav`

- **Hook song** (from DAN SOUNDTRAX) at about -25.5 LUFS. It lifts +3 dB through the welcome clip and ends exactly on the cut into the title.
- **Body beds** are drum-free and change with the location (`BED` map, keyed by EDL `sec=`).
  - Each bed starts 1.5 s early, with 3 s crossfades, and is never silent.
  - The bed sits about 13 LU under the voice, and lifts on wordless beats (+9 dB through the tunnel light show).
- **SFX:** dark and low only: glitch, HUD, flare and dark risers, low whooshes, sub drops.
  - Every effect goes through `sfx_tame` (-5 dB, capped at -16 dBFS peak and -25 dBFS RMS).
  - Align each effect's loudest moment to its visual hit.
  - No bells, sparkles or pops. No SFX over the welcome clip. Never the same effect back to back.
- **Final:** about -15.8 LUFS integrated, true peak ≤ -1.5 dBFS.

## 12. Assemble: `full_assemble.py hook|welcome|title|body|chunkN,M|join|all`

- **Body:**
  - Grade: `eq=contrast=1.05:saturation=1.08:gamma=0.985` + a slight warm colorbalance + light unsharp.
  - Film: `vignette=angle=0.32,noise=alls=4:allf=t`.
  - Graphics are loaded with `movie=` in the filter graph. Captions are ASS.
  - At most 2 encoders at 4K at once.
- **Chunks:** the body renders in chunks cut where nothing is on screen (`chunk999` only computes `chunks.json`).
  - A fix rebuilds only the chunks it touches.
  - A change in body length shifts every later chunk.
  - The hook and montage are separate pieces, so a hook change only changes PRE and the audio.
- **Join:** frame-count asserts at every stage, x264 CRF 16 high@5.1 for the 4K master.
- **Preview:** `scale=1920:1080, crf 19, high@4.2, -maxrate 14M -bufsize 28M`, +faststart. Uncapped bitrates stall phone players.

## 13. QA before anything is sent (all of it, every time)

1. **Shot assert:** every shot file is 30/1 with its planned frame count.
2. **Black and freeze scan** of the preview: `blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2`. Expect 0 and 0.
3. **Loudness:** `ebur128=peak=true` on the master.
4. **Contact sheet** of every shot (first, middle and last frame; `qa_sheet.py`). Check:
   - Dan is centred.
   - No head is cut.
   - No dark shots.
   - No seam.
   - No slivers.
   - **No face half out at the frame edge** (Temple r6). Run the YuNet scan on 5 stills per shot (`edits/temple-of-truth/work/qa/r6/edgecheck.py`), then look at each flag: carvings and passers-by are fine. If Dan or his guest walks into a held frame from the edge, split that piece into two held framings at different sizes.
   - Nothing close on a face. A zoom is the two-shot a little tighter (stereo hu 2.2).
   - Dark interiors are readable.
4b. **Caption read-through (Temple r6):** read every caption line. Re-listen to each odd one with large-v3, once without a prompt and once with a domain prompt (`qa/r6/vt.py`). Dan's accent turns "breath" into "bread" and "breathing" into "breeding", and names get misheard. Fix them in `full_caps.py` PH.
5. **Words:**
   - Re-transcribe the finished film around every change.
   - Check doubled words and clipped endings (energy at each edge).
   - Check that no line Dan needs was dropped.
6. **Captions in sync** after any re-cut: check the line at the change and the last line against the voice.
7. **Montage:** speech level of each line, giant word legible and **behind** his head, every word captioned.
8. Look at the actual frames of every fix before reporting it.
9. **Honest report:** say what was measured and what was sampled. Dan judges the sound and feel.

## 14. Delivery and versions

- The 4K master and the 1080p preview go to `out/<date>/pending/<NAME>/`, overwriting the previous draft when Dan asks to delete old drafts.
- Send the preview (SendUserFile). Nothing is posted automatically.
- After delivery, delete the work copies of the final and preview. Keep the body chunks and current shots so a fix rebuilds in about 25-40 minutes.
- Back up every script before a round (`bak_<round>_*.py`) and snapshot `full/edl.json`, `shots.json` and `chunks.json` into `full/bak_<round>/`.
- **Partial-rebuild pattern** (`finish_v2j.sh`):
  1. Edit, then rebuild `full_edl` → `full_shots`.
  2. Render the missing shots and assert them.
  3. Rebuild the CTA if the tail moved.
  4. Rebuild the voice and mix.
  5. **Whenever the EDL changed, re-run `full_caps.py`.** Any restored audio has no words in the old transcript, so inject them as (clip, raw s, raw e, word) and drop stray words that landed in that stretch.
   - In v2j this was skipped: every caption after 12:37 showed 2 s early, and the restored line had no caption.
   - Diff `subs_body.json` against the backup. It must be identical before the change.
6. Run `chunk999` and rebuild only the changed chunks.
  7. Join, then the preview, then QA.

## 15. Note → where to fix it

| Dan says | Fix in |
|---|---|
| "words cut off", "it jumps", "you cut X" | `full_edl.py` (restore the phrase, move the boundary into silence), check with `splice_check.py` |
| "intro line not engaging" | `full_hook.py` PIECES/WORDS + `hook4.py` GIANT, then `full_audio.py` |
| "not centred", "pans away", "head cut" | `full_shots.py` sizes, lag or `tight`, `reframe.py` headroom (`hroom`, `hu`) |
| "camera should look at X" | a `turn` cutaway in `full_plan.py` (held, composed, locked if needed) |
| "graphic plain / wrong" | `mg2_build.py` beat, then `--render name` |
| "voice trashy / eaten / echo" | `dereverb_clips.py` per clip, `full_voice.py` RIDES |
| "music drops / too loud" | `full_audio.py` BED map and levels |
| "glitch / freeze" | the QA scan, shot asserts, merges under 12 frames |

## 16. Dan's review history on this format (why each rule exists)

1. **Sample:**
   - Pull out more (WIDE 112 / MEDIUM 98 / CLOSE 86).
   - Show the whole body sometimes.
   - Flat horizon.
   - Fix the moving seam lines.
2. **v1:**
   - Full body is the default.
   - No stock of places he is in; turn the 360 instead.
   - Plain glass cards rejected; black and yellow explainers with moving icons instead.
   - The montage must look like his references.
   - Restore cut information.
   - Dereverb the voice.
   - Render at 30 fps.
   - No ghost blur.
3. **v2:**
   - Freezes (stale 29.97 fps B-roll).
   - Black tunnel shots.
   - Shot slivers.
   - Caption doubles.
   - Giant word hidden by his head.
4. **v2 round 3:**
   - "future" was clipped.
   - A 1:10 glitch.
   - "superstitious" was cut short.
   - Escalator view.
   - Tunnel voice "eaten".
   - Light show centred down the tunnel.
5. **Round 4:**
   - The intro opens on a complete line (no "because", no empty frame).
   - Traveller insert.
   - Breath kept.
   - "China" rings out before the flash into the morning.
   - Tunnel voice: raw + denoise; the +12 dB ride was "trashy".
6. **Round 5:**
   - The witchcraft line was replaced by short complete sentences.
   - The body opener is centred from frame one.
7. **Round 6:**
   - The payment looks away from Dan after all, as one held, composed, stall-locked shot with no cuts or glitches.
   - "So crazy, bro." restored at 12:37.

### Round 3 on The Temple of Truth (2026-11-25)
Dan's notes on the round-2 film, and where each fix lives:

- **Follow-pans** at 9:33 and 11:40 → `full_shots.py`, held-framing block ("lock" = fixed yaw plus fixed top per piece, split into clean cuts when drift is over 40°; `reframe.params` honours `sh["lock"]`).
- **Ash at the edge / Dan's head cut** at 15:48 and 20:48 → `full_shots.py`:
  - pair_ok to 100°;
  - S_FULL singles become the two-shot centred on the Dan/Ash identity midpoint, ignored when more than 82° apart (statue or stranger);
  - hu capped at 2.62, since wider bends into a bowl;
  - `OVR` holds hand-measured centres.
- **Ping-pong truths** and an insert cut into Ash's sentence → `full_edl.py`: truths 2 + 3 grouped after the compassion talk; truth 4 moved into Ash's real pause.
- **Cut-off words** → `fa`/`fb` on the envelope (`envmap.py` prints the 10 ms speech map).
- **Branded transition** → `make_flare.py` writes `full/fx/flare_lr|rl.mov`:
  - `full_assemble.py` overlays it on every conversation↔solo switch (`full/transitions.json`);
  - `full_audio.py` puts a whoosh exactly on the cut.
- **Subtitles over graphics** → `full_assemble.py` `clear_parts`. The halo and shadow layer is removed.
- **Montage** → `hook4.py` `shot_specs` (FULL stereo pair, held, hroom 34), flares in comp. `full_hook.py` vend on every piece; `full_audio.py` hook SFX simplified.

### Temple round 4 (Dan, 2026-11-25)
- Solo selfie pieces: Dan centred the whole time with a smooth follow (stereo FULL hu 2.3-2.5), never a held lock or a 112° rect that stretches him.
- Stick whip in a conversation: cover the 1-2 s whip with a held real-place shot; hold the two-shot either side.
- Tighter two-shot = stereo hu ~2.1 (both fully in frame); rect two-shots clip the second person when they stand close.
- Never cut an insert into someone's flow; group solo inserts back to back at a scene change; keep one clean take of a restart loop so nobody is cut off mid-thought.
- Subtitles: thin dark outline (bord 1.6 @1080, ~80 % black), no blur shadow.
- Long-form CTA: black/yellow subscribe + like card in the top band, cursor clicks on "like" and "subscribe".
- Intro-montage cut-out cache keyed by the footage's pixels, never by line number.

### Krabi Temple build notes (2026-12-02, pipeline traps)
- A wordless `look`/`M()` beat must stay inside its clip's raw duration (`export_offsets.json` dur). Past the end, `render_shot` reads past the clip and the frame count still asserts, but `qa_sheet.py` crashes and the tail would freeze. Check `a + dur <= clip dur`.
- A "look away" near the end of a selfie clip often catches the stick whipping (his face enters the frame). For the closing shot, prefer a clean real-place view (here, the drive out past the stupa from the car-roof clip).
- After changing `full_hook.py` phrases, delete `hook2/mg/*.mov` before `hook4.py mg comp`: the word layers are cached and the old layout comes back otherwise.
- Hook line levels: the per-piece `loudnorm` can't reach its target on a ~2.5 s piece. Measure each line on `full/hook_voice_f.wav` and lift a quiet line with plain gain (`HLIFT` in `full_audio.py`).
- Long-pass Whisper "stutters" are usually inventions: in Krabi, 5 of 7 flagged doubles were single words in the local large-v3 probe. Cut only what the energy map shows as separate bursts.
