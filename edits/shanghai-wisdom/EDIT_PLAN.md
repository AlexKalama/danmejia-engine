# Shanghai Wisdom long-form: production plan (for Dan's approval, 2026-11-15)

Goal: a 14-15 min YouTube video that is seamless from first frame to last.
- Dan always centred and natural-looking.
- Clean, high-quality voice.
- No visual or sound glitches.
- No sudden moves.

The story is in `STORY.md`. This file covers *how* every part gets made, and the checks before anything reaches Dan.

## 1. Source and sync (done)
- **FlowState export:** one 5760×2880 360 file, 200 Mbps, 30 fps. The horizon is level in every clip (checked on 39 sample frames).
- **Clip positions:** each of the 13 clips is located in the export by matching its sound to the original `.insv`. Start and end agree to the sample (correlation 0.96-0.999), so there is no drift. Stored in `work/export_offsets.json`.
- **Frame rate:** Studio wrote 30 fps from 29.97 by adding one repeated frame about every 33 s. Each shot is rendered back at 29.97, which removes those repeats. That way a duplicated frame can never read as a stutter.

## 2. Camera: virtual camera inside the 360

**Tracking.** Dan's head is found 4× per second through the whole export (YuNet face detector, wrap-around at the seam). It gives yaw, pitch and face size for every moment. Then:
- outlier picks are rejected (a stranger's face, a lost track);
- gaps are filled by interpolation;
- the path is smoothed with a critically-damped follow: dead zone ±2.5°, top speed about 25°/s, no overshoot. The camera glides after him and never snaps.

**Framing ladder.** Measured on Dan's own frames (`work/ftest/ladder.jpg`); rectilinear (flat) projection only.

| Size | Horizontal field of view | What you see | Use |
|---|---|---|---|
| WIDE | 104° | Waist up with the place around him (skyline, street, lanterns) | Openings of each location, walking, "look at this" |
| MEDIUM | 88° | Mid-chest up, background still readable | Most talking |
| CLOSE | 74° | Shoulders and head | Key wisdom lines and emotional beats |

**Why WIDE stops at the waist.** Dan holds the camera on a stick about an arm's length away. A full-body view needs about a 130° view pointed steeply down. That makes the hand and stick grip huge and stretches the edges; in the test frames, the 110° view already showed a giant hand. So WIDE stays at 104°, never more. That is the widest view where hands, head and edges stay natural.

**Centring.** Dan stays horizontally centred. Vertically, his face sits about 36-40 % from the top: room above the cap, never cut off.

**Movement**
- **Slow push-ins:** about one shot in four, WIDE→MEDIUM or MEDIUM→CLOSE over 6-10 s, with smooth ease-in and ease-out. Pull-outs are used when a new place is revealed.
- **Jump cuts:** every editorial splice inside one clip changes size by at least one step (e.g. MEDIUM → CLOSE). A cut never jumps in place, so the size change hides it, as in his reference edits.
- **Never:**
  - a size change and a pan on the same frame;
  - zooming during a fast walk;
  - moving faster than the tracking allows.

**Scenery cutaways from his own 360.** The front lens sees what he is looking at, so when he says "look at this skyline", "look at the moon" or "this is Yuyuan Garden", we cut to that view. These are his own B-roll, slow eased pans of 3-6 s.

**Quality**
- Lanczos resampling and a light sharpen. The tightest view is 74° (about 1180 source pixels across), so close-ups never go soft.
- **Delivery:** 4K (3840×2160) upload master. YouTube streams 4K uploads at a much higher bitrate, so even the 1080p playback looks cleaner.

**Grade.** One look across day and night:
- day: gentle contrast, highlights held in the sky;
- night: lights kept rich, blacks not crushed;
- light film grain and vignette over everything (house look).

## 3. Story editing (word level)
- **Paper edit:** `STORY.md`, ordered by section and clip.
- **Cut points sit in real silences on the waveform**, not on transcript times, using the approved Luang Pi River method (`cut2_plan.py`). If there is no clean silence, the cut moves to the nearest one, or the small filler stays. A clipped word is never allowed.
- **Pauses:**
  - about 0.3 s at sentence ends;
  - about 0.16 s at commas;
  - about 0.5 s when the scene or place changes;
  - nothing over 0.75 s, except deliberate breathing moments ("I can walk… I can breathe…") and the tunnel ride.
- **Removed:**
  - fillers (uh, um, you know, like, so-so-so);
  - restarts and true repeats;
  - dead time while paying and walking.
  - Nothing that carries information or his personality goes (the moon, "I don't know if you say it like this", "steak and pork").
- **Splice audit:** a table of every splice, with the words before and after and the sound level on each side. Any join that ends on a cut-off word is fixed before rendering.

## 4. Sound
**Voice cleaning, per clip** (measured voice-to-noise ratio, before → after, on the first test):

| Clip | Before | After |
|---|---|---|
| 05 Bund | 7 dB | 20 dB |
| 08 pay | 4 dB | 17 dB |
| 12 tunnel | 2 dB | 14 dB |
| 01 night | 14 dB | 22 dB |

Chain:
- both 360 mics blended (less noise);
- wind high-pass (100 Hz, steep);
- RNNoise voice denoiser;
- adaptive FFT denoise;
- de-ess;
- the approved close-mic EQ.

**Matching**
- Every phrase is levelled to the same loudness, so day and night, walking and standing all sound like one mic.
- Room tone at joins is cross-faded (25 ms), so the background never jumps.

**Music**
- One continuous drum-free bed from DAN SOUNDTRAX, scanned in 10-s windows so no drums come in mid-video.
- It starts after the welcome clip and sits about 13 LU under the voice.
- It lifts slightly in the breathing moments, the tunnel ride and the day-to-night time-lapse, and enters in pauses only.
- 2-s fade at the end.

**SFX:** dark, low and sparse (whoosh into a new place, soft riser into the night time-lapse, camera click and flash only in the hook). Everything goes through `sfx_tame`. Never on the welcome clip.

**Finish:** about -18 LUFS, true peak at or below -1 dBTP.

## 5. Captions
- **Style:** Public Sans Italic phrase captions on every spoken word, off-white with key words in yellow (long-form rule). In the hook: dynamic YU-Helvetica + Bodoni-H text, as in his long-form hook rules.
- **Accuracy:**
  - written from the large-v3 transcript;
  - re-checked against the final cut voice with a second model;
  - disputed words voted by 3 models (`capcheck` / `capvote`).
- **Spelling:** follows what he means (Shanghai, Yuyuan, DiDi, Meituan, Amap, yuan, "above 200", "these thoughts are not you"). Any disputed word comes back to Dan in a short table.

## 6. Graphics
About 12 beats, all on the house print textures, yellow / white / near-black:
1. Name tag "Dan Mejia · Shanghai, China".
2. Location stamps at each new place ("THE BUND · 10:44").
3. Route map: Bund → Sightseeing Tunnel → Pudong → Yuyuan.
4. CHECKOUT DATE (giant word).
5. WITCHCRAFT.
6. "you don't have to… / GET TO", the main beat.
7. 12-h flight path Shanghai → Dallas.
8. Alipay in 3 steps.
9. TIP OF THE DAY: "> ¥200 → split it".
10. "¥51 ≈ $7".
11. BEST FRIEND.
12. 24 HOURS IN SHANGHAI list.
13. Subscribe card.

**Timing:** each beat lands on the spoken word (dim, line and word together). The giant word is Archivo Expanded Black, per the readability rule.

## 7. B-roll
About 15-20 % of the runtime, chosen by what the whole passage means:
- Dan's own 360 scenery views;
- 36 licensed Storyblocks clips (`broll/manifest.json`), used only inside their checked clean windows;
- his own meditation footage, only on the tunnel meditation lines.

Rules:
- B-roll slots start and end in sentence pauses where possible.
- No cut lands mid-word on the picture side.
- The 60 fps stock is conformed.

## 8. Build order and checkpoints
1. Finish tracking, then **framing test**: 3 short shots (day, tunnel, night) at all three sizes, with one push-in.
2. Cut plan and splice audit, then the clean voice for the whole body.
3. **Checkpoint A, for Dan:** a 60-90 s fully finished sample (the Bund opening into the bridge): picture, sound, captions, one graphic beat. He approves the look and sound before the full render.
4. Full body render, in sections, each into a fresh folder, so nothing stale is reused.
5. Hook, welcome clip, title, body, end screen, assembled.
6. **QA:**
   - every frame scanned (black, flash, freeze, offline);
   - click and pop scan on the audio at every splice;
   - loudness and true peak;
   - Whisper re-check of captions;
   - contact sheet of every graphic beat.
7. **Delivery:** `out/<date>/pending/SHANGHAI-WISDOM/` with upload notes (title options, chapters, description, tags, thumbnail ideas). Nothing gets posted.

## Honest limits
- I measure sound and sample the picture but can't watch or listen like a viewer, so the final call on feel is Dan's. That's why Checkpoint A comes before the full render.
- A full-body shot isn't possible from a selfie stick without distortion (see §2). WIDE is waist-up.
