# Mobile UI libraries and design rules behind the swipe app (2026-11-20)

GitHub API + npm registry, read 2026-11-20. Versions pinned to releases at least two weeks old.

## Top 4 for a React 19 PWA with plain CSS

| # | Library | Stars / license | Pinned | Use in this app |
|---|---|---|---|---|
| 1 | motion (motiondivision/motion) | 35.4k / MIT | `motion@14.10.1` | **Installed** via `LazyMotion` + `domAnimation` (~15 KB): double-tap heart spring, sheet drag-to-dismiss, toasts, `MotionConfig reducedMotion="user"` |
| 2 | embla-carousel-react | 8.5k / MIT | `embla-carousel-react@8.6.0` | **Installed** (~7 KB): carousel posts and the Studio preview; dots built from `selectedScrollSnap()` |
| 3 | vaul (emilkowalski/vaul) | 8.8k / MIT | `vaul@1.1.2` | **Pattern only** (repo unmaintained): 500 ms `cubic-bezier(0.32,0.72,0,1)`, close at ~25 % drag or velocity > 0.4, 36x5 grabber |
| 4 | Ionic Framework | 52.8k / MIT | `@ionic/react@9.0.10` | **Pattern only**: 50 pt tab bar + safe-area, 24 pt icons / 10 pt labels, translucent `saturate(210%) blur(20px)` bars |

Checked, not used: Konsta UI (needs Tailwind), Swiper (heavier than Embla), @use-gesture (stale),
react-spring (duplicates motion), Sonner (own toast kept), shadcn/Radix (Tailwind-first; a11y
patterns copied), Tamagui / NativeWind / gluestack (React Native), Framework7 (full framework).
The vertical Reels feed uses native CSS `scroll-snap-type: y mandatory` (0 KB).

## The 10 rules applied

1. Touch targets >= 44 pt; primary actions in the thumb zone.
2. Tab bar 49-50 pt + home indicator, 5 tabs, icon + label, active = brand yellow.
3. App bar 44-50 pt, translucent.
4. Type: 17 headline / 15 body / 13 footnote / 12 caption; Archivo for display, Inter for text; inputs 16 px (no iOS zoom).
5. Sheets: grabber, drag down to close, dimmed background, `overscroll-behavior: contain`.
6. Motion: 50-200 ms taps, 250-400 ms cards, 450-600 ms full screen; exits ~25 % faster.
7. Easing: iOS `cubic-bezier(0.32,0.72,0,1)`, M3 emphasized `cubic-bezier(0.2,0,0,1)`; animate transform/opacity only.
8. Contrast: text >= 4.5:1; black text on yellow; secondary grey #A8A8A8.
9. Safe areas: `viewport-fit=cover` + `env(safe-area-inset-*)`, `100dvh`, `touch-action: manipulation`.
10. Every gesture has a visible button; respect reduced motion; tabular numbers in analytics.

## Instagram layout used as the pattern (no brand assets)

Home header (create / wordmark / notifications), stories row (66 pt rings), post card (54 pt
header, full-bleed 4:5 or 16:9 media, 44 pt action row with heart / comment / send left and a
right-aligned action, carousel dots centred with max 5 visible, bold first caption line, grey
timestamp), Reels (right rail, bottom-left caption, tap = sound, double-tap = like), Profile
(avatar + 3 counters, icon tabs with underline, 3-column grid), Insights (period chips, overview
tiles, content-type breakdown, top content). Dark palette: #000 / #F5F5F5 / #A8A8A8 / #262626.
