---
name: dan-brand-callouts
description: Subtle, premium brand callouts for Dan Mejia's videos plus the social safe-zone rules every graphic follows. Whenever Dan names an app or company (Uber, DiDi, Grab, Alipay, WeChat, Amap, Google Maps, Meituan, Airbnb, KFC, Instagram, YouTube...), a small chip lands on the word - the brand's real logo as an app-icon tile (never drawn or AI-generated) plus the name in YU-Helvetica on a black pill with a yellow hairline - springs in with life (rise, de-blur, tile spring, letter cascade, underline, sheen, gentle breathing) and leaves with the sentence. Every text and graphic stays out of the top 288 px and the right 192 px of a 9:16 frame (TikTok / Reels / Shorts UI) and is centred on the safe column. Use it whenever a Short or long-form mentions a brand, the user asks for logos, "show the Uber logo", "brand icons", "app icons when I mention apps", "keep text out of the TikTok buttons", "safe zone", "graphics hidden by the UI", "centre the text", or reviews graphics that look like AI slop, even if they don't name the skill. The full graphics recipes live in dan-shorts-chop, dan-masterpiece-edit and dan-cinematic-edit; this skill adds the chips and the safe box to all of them.
---

# Dan brand callouts and safe zones

**House style:** every look and sound number (captions, text animation, giant word, graphics kit, cards, textures, B-roll, framing, music/SFX levels, encode, QA, banned list) lives in the `dan-house-style` skill (`.claude/skills/dan-house-style/`). Read its SKILL.md before designing anything, and the matching `references/` file before building it. Where this skill and it disagree, the newer dated rule wins.

Asked for on 2026-11-20: when Dan mentions a brand, show its logo, subtle, with proper effects and life, text inside the frame, the top and right of the frame left empty for the TikTok / Instagram UI, all text centred, and nothing that looks like AI slop. The design and the slop checklist: `references/design.md`. The researched safe zones with sources: `references/safe-zones.md`.

Python: `P=~/.ai-video-editor/venv/bin/python`. Scripts: `B=.claude/skills/dan-brand-callouts/scripts`.

## 1. The safe box (every graphic, every caption, every chip)
- **9:16:** nothing above y 288, nothing right of x 888. Graphics and chips inside x 64-888, y 288-1248; captions in the same column (760 px wide, centred at x 476) down to ~y 1500. Text centres on x **476**, the safe column's centre, not on the frame. Dan's own framing stays centred on the picture.
- **16:9 long-form:** title-safe (10 % inset).
- dan-shorts-chop's `sb.py` applies this (`SAFE_*`, `CX`): graphics are scaled into the box, captions centre on x 476, the giant word stays below y 288 and inside the column.

## 2. Callouts in a dan-shorts-chop build (automatic)
`sb.py`'s `brands` stage runs after `caps` and `giant`:
```bash
$P shorts/sb.py N brands      # then mix,asm (the chips are overlaid before the captions; one quiet HUD select each)
```
It finds the mentions in `shorts/sN/units.json`, skips moments a graphic / the giant word / a B-roll card already carries, fetches missing logos, renders `shorts/sN/brands/c<k>.mov` + `manifest.json` + `stills.jpg`. Turn it off for one Short with `brands=False` in its `sdefs.py` entry.

## 3. Callouts anywhere else (long-form, interview, carousel, by hand)
```bash
$P $B/find_mentions.py <words.json> cues.json [--max 4] [--busy busy.json] [--dur <s>]     # when Dan says a brand
$P $B/brand_logo.py get "Uber" "Alipay"                                                     # real logos into library/brands/
$P $B/callout.py build cues.json <outdir> [--format 16x9] [--faces faces.json] --render --stills
```
Overlay each `c<k>.mov` at its `t` (ffmpeg `setpts=PTS-STARTPTS+t/TB`, `overlay=0:0:eof_action=pass`), above the picture and graphics, under the captions. Edit `cues.json` by hand when needed (drop a chip, change the hold); it is plain JSON.

## 4. Logos
`brand_logo.py` caches real marks in `library/brands/` (`index.json` says where each came from): Dan's own file → Simple Icons glyph on the brand colour (one consistent app-icon look) → the official mark via media-use (theSVG, preferred for brands whose glyph is a tiny wordmark, `prefer: mark`, e.g. Uber) → no mark = a name-only chip. **Never** draw, generate or recolour a logo. New brand: add it to `scripts/brands.json` with its spoken aliases (and Whisper's mishearings, e.g. "a-maps" → Amap). Ambiguous words need context aliases ("grab app", not "grab"; "visa card", not "visa").

## 5. QA (before delivery)
- Look at `brands/stills.jpg`, then at every chip on the real picture with the boxes drawn (red = must stay empty):
```bash
ffmpeg -v error -ss <t+1.1> -i "<final>.mp4" -frames:v 1 -vf "drawbox=x=64:y=288:w=824:h=960:color=yellow@0.6:t=3,drawbox=x=888:y=0:w=192:h=1920:color=red@0.25:t=fill,drawbox=x=0:y=0:w=1080:h=288:color=red@0.25:t=fill,scale=-2:800" chip<k>.png
```
  Inside the box, straight, small, on the word, not over his face or a caption, the right logo.
- Chips per Short ≤ 4, total SFX still 8-10 (Dan 2026-12-02).
- Captions and graphics: nothing above y 288 or right of x 888 on any frame (check the contact sheet with the boxes drawn).

## 6. Rules and why
- **Real logos only, small, editorial:** a fake or oversized logo reads as AI slop and as an implied sponsorship. Keep logos off thumbnails.
- **Straight at rest, one look for all brands:** Dan rejected skewed stickers and inconsistent graphics.
- **No chip on top of a graphic that already shows the brand:** two layers saying "Amap" is clutter.
- **Safe box:** the TikTok / Reels / Shorts UI covers the top and the right-hand buttons; anything there is hidden on the phone.
- These are the user's 2026-11-20 instructions; Dan's later notes on them go into this skill and `library/STYLE_BIBLE.md` the same day.
