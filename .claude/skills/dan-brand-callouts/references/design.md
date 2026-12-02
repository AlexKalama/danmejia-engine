# Brand callout: the design, the motion, and what makes it slop

## Why a chip, and how small
When Dan names an app or a company ("order an Uber", "pay with Alipay"), the viewer should see which one at a glance, the way premium travel and tech creators do: a small, real logo that lands on the word and gets out of the way. It explains; it never decorates (Dan: graphics explain, they don't decorate). It is NOT a sponsorship card, a sticker, or a big poster.

## Anatomy (1080x1920; 16x9 is 0.9x)
| Part | Spec |
|---|---|
| Chip | pill, 100 px tall, radius 50, black #0B0B0B at 86 %, 1.5 px inner hairline in yellow #FFE300 at 55 %, shadow 0 10 34 px black 45 % |
| Logo tile | 72 px app-icon square, radius 18; glyph logos (Simple Icons) white at 56 % on the brand's own colour (dark glyph on light brand colours); full-colour square marks on a white tile; a white wordmark (Uber) on a dark tile up to 2.6x wide, and then no text label (the mark says the name) |
| Label | the brand name exactly as written by the brand (Booking.com, McDonald's, DiDi), YU-Helvetica 40 px white, tracking -0.02 em; two brands said together share one chip: "Uber · DiDi" |
| Underline | 3 px yellow rule under the label |
| Position | centred on the safe column (x 476); low = chip bottom at y 1150, just above the caption block; high = chip top at y 300, under the top UI band. The anchor that touches Dan's face in fewer frames wins |
| Size on screen | ~5 % of the frame height; never wider than ~520 px |

## Motion ("life", seek-safe GSAP)
| t (s) | What moves |
|---|---|
| 0.00-0.45 | chip rises 22 px, scales 0.90 → 1 with a soft overshoot (back.out 1.5), de-blurs 10 → 0 px |
| 0.06-0.56 | logo tile springs from 0 (back.out 2.2) and rotates -10° → 0°: it always settles perfectly straight |
| 0.12-0.6 | label letters cascade in (22 ms apart, 12 px rise, 4 px blur → 0) |
| 0.32-0.72 | yellow underline draws left to right (expo.out) |
| 0.42-0.97 | one light sheen crosses the tile |
| hold | the chip breathes: 4 px float, sine, never stops while it holds |
| last 0.28 | lifts 10 px, scales to 0.97, blurs 8 px and fades (power2.in) |
Sound: one quiet HUD "Select" (-7 dB, tamed), alternating 01/02/03, counted inside the Short's 8-10 SFX (Dan 2026-12-02). Never a whoosh, never a pop on every chip.

## Timing rules
- Lands on the brand's first spoken word (-0.08 s) and holds to the end of that sentence: min 1.8 s, max 3.2 s.
- First mention only; again only after 25 s; brand families (Google / Google Maps, Uber / Uber Eats) count once.
- Max 4 chips per Short. Never while a full graphic, the giant word or a B-roll card is on screen (they already carry the moment; a chip over a phone graphic showing the same app is clutter).
- Only brands Dan actually says. Never a brand from the picture or the B-roll.

## Not slop: the checklist (every chip, before delivery)
1. The logo is the brand's real mark: Simple Icons (CC0 copies of official glyphs), the official mark through media-use (theSVG), or Dan's own file. Never drawn, never AI-generated, never recoloured beyond white/dark on the brand's own colour. No mark found → a clean name-only chip.
2. Straight. Nothing tilted at rest (Dan rejected skewed stickers).
3. Small and inside the safe box; not in the top 288 px, not right of x 888, not on his face, not on a caption.
4. On the word, out with the sentence; it never sits there while he talks about something else.
5. One chip at a time; one look for every brand in the video (same size, same chip).
6. It moves (rise, spring, cascade, breath) but never bounces around while held.
7. It does not imply a sponsor: no "presented by", no CTA, no price, no claim. Logos in a mention are editorial (nominative) use; keep it to identifying the brand, and keep logos off thumbnails and channel art.

## Sources and notes
- Logo use: editorial / nominative use identifies the brand without implying endorsement; risk rises with oversized use, thumbnails, or implied approval ([Troutman, 2025](https://www.troutman.com/insights/fair-is-fair-navigating-product-integration-and-clearance-for-content-creators/), [ABA Business Law Today](https://www.americanbar.org/groups/business_law/resources/business-law-today/2016-february/online-use-of-third-party-trademarks/), [Brandfetch logo fair use](https://docs.brandfetch.com/guides/logo-fair-use)). Not legal advice.
- Pop-up logo practice: short, light, tone-matched, a light sound on the scale-up ([Filmora, minimal logo reveal](https://filmora.wondershare.com/basic-video-editing/minimal-logo-reveal.html), [Renderforest](https://www.renderforest.com/blog/how-to-make-logo-intro)).
- Logo sources: [Simple Icons](https://simpleicons.org) via jsDelivr, media-use `resolve --type logo` (theSVG → GitHub org avatar → favicon).
