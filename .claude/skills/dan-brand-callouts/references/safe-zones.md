# Social safe zones (researched 2026-11-20)

No platform publishes one official organic spec, and third-party measurements disagree, so Dan's numbers take the most cautious figure from each side across TikTok, Instagram Reels and YouTube Shorts. They also satisfy Meta's ad guidance, so the same file works if a Short is boosted.

## What the sources say (1080x1920)
| Side | Range found | Notes |
|---|---|---|
| Top | 110-150 px (TikTok), ~250-297 px (Reels), 150-288 px (Shorts) | search bar, tabs, "Following / For You", camera icon |
| Bottom | 270-480 px (organic), up to 660-672 px (ads, Shorts title + channel + sound) | caption, handle, music ticker, Subscribe |
| Right | 120-192 px | like / comment / share / remix column; TikTok's ad template reserves 300 px below y 840 |
| Left | 40-65 px | mostly clear |
Meta's ad guidance: keep ~14 % top, ~35 % bottom and ~6 % each side free of text and key elements (≈ 269 / 672 / 65 px).

## Dan's boxes (1080x1920)
| Box | x | y | Used for |
|---|---|---|---|
| **Keep empty** | everything right of x 888, everything above y 288 | | no text, logo, graphic or face-critical content ever |
| Graphics + logo chips | 64-888 (centre **476**) | 288-1248 | explainers, brand chips, giant word, stacked titles |
| Captions | 64-888 (centre **476**, 760 px column 96-856) | down to ~1500 | Dan's measured caption block (white line top y 1215) sits in the organic-safe bottom band |
| Dan's face | centred on the frame (x 540) by the framing | | the picture is not shifted; only text and graphics move to the safe centre |
Text is centred on the safe column (x 476), not on the frame, so it never reaches the button column. Dan himself stays centred in the picture (his framing rules are unchanged).

## 16x9 long-form
Platform UI does not cover a landscape YouTube video; use the title-safe box (10 % inset: x 192-1728, y 108-972), as the HyperFrames studio safe margins do. Dan's long-form text rules (right third, captions at y 928) stay.

## Check before delivery
Overlay the boxes on a frame of every graphic and chip moment (see SKILL.md QA) and look at it. When an app updates its layout, re-measure from a real screenshot and update this file and `SAFE` in `scripts/callout.py` and `SAFE_*` in dan-shorts-chop `sb.py`.

## Sources
- [Safe zones for Instagram Reels, TikTok and YouTube Shorts (Vidova, 2026)](https://vidova.ai/blog/instagram-reels-tiktok-youtube-shorts-safe-zones)
- [TikTok, Instagram and Facebook Safe Zones (House of Marketers)](https://houseofmarketers.com/guide-to-safe-zones-tiktok-facebook-instagram-stories-reels/)
- [Social Media Safe Zones 2026 (Postplanify)](https://postplanify.com/blog/social-media-safe-zones-2026-complete-guide)
- [Instagram Reels Safe Zone (Kreatli)](https://kreatli.com/guides/instagram-reels-safe-zone)
- [Instagram Reels safe zone checker (revid.ai)](https://www.revid.ai/instagram-reels-safe-zone)
- [YouTube Shorts Safe Zone Checker (revid.ai)](https://www.revid.ai/youtube-shorts-safe-zone)
- [YouTube Shorts, Reels and TikTok Safe Zones (reap.video)](https://reap.video/blog/short-form-video-safe-zones)
- [YouTube Shorts size and safe zones (ClipSpeed)](https://www.clipspeed.ai/blog/youtube-shorts-size.html)
