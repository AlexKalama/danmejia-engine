# Golf app strategy, reverse-engineered for DepthMe + Dan

Research date: 2026-11-20. Research only; nothing in the app was changed.

Legend: **[V]** = verified from a primary page (App Store, the company's own site/help centre, a press
release, official docs). **[E]** = third-party estimate (Sensor Tower-style trackers, NGF survey, Adapty).
**[U]** = unverified (vendor blog, self-reported, my inference). Every claim links to its source in
section 6.

---

## 0. TL;DR

- "The app called the best app for golfing" is almost certainly **18Birdies**. Its own App Store
  listing says Apple featured it as **"The Best App for Golfers"** [V], it is the most-downloaded US golf
  app in 2025 (about 1.97M US downloads, 51.5% of a five-app set) [E], it claims 10M+ golfers and
  120M rounds scored [V], 4.9 stars from about 307K ratings [V], and an estimated ~$1M a month in
  revenue [E].
- **Its growth is product-led, not content-farm-led.** 18Birdies does not run a viral TikTok
  slideshow or faceless account strategy that I could find. Its Instagram has only 61.6K followers
  [V]. The engine is: a free utility that golfers need every round (GPS yardages), a social layer
  that pulls in playing partners (live leaderboards, side games, leagues), a freemium paywall with
  weekly/monthly/yearly plans, referral and sweepstakes loops that reward logging rounds and inviting
  friends, Apple featuring plus ASO, and paid influencer "ambassadors".
- If the user meant an app famous for **content-driven** growth, no golf app fits that story. The
  famous content playbooks are outside golf: **Cal AI** (12 brand-owned TikTok accounts with
  carousels and faceless videos, then influencers, then paid ads) and **Stronger Mobile** (one
  founder account, 2.5 slideshows a day). Section 3 merges both: 18Birdies' product loops plus the
  content-farm distribution.
- For DepthMe the transferable pieces are: a free daily-use core, a **Practice Score** (handicap
  analog), **sits with friends** (playing partners), **group challenges** (side games), **weekly
  sweepstakes** that reward practice and invites, **share cards** after a session, annual-first
  paywall with a win-back price, and a tracked link per content piece.

> Ask the user to confirm the app name. If they meant a different app (for example a creator-founded
> golf app or one they saw in an ad), the section 3 playbook still applies; only section 2 changes.

---

## 1. Candidates

| App | Why it's a candidate | Key numbers (date) | Content-growth fit |
|---|---|---|---|
| **18Birdies** (chosen) | Apple feature "The Best App for Golfers" [V]; #1 downloads | 1,965,513 US downloads in 2025, 51.5% of five-app set [E, NGF]; 10M users, 120M rounds [V, site, 2026]; ~$1M/mo revenue, 50K+ monthly downloads [E, Adapty, Oct 2026]; est. $15.9M/yr revenue [E, Crunchbase/ZoomInfo via NGF]; #77 Top Free Sports on US App Store on research date [V] | Medium: product + social loops + ambassadors; light owned social |
| GHIN (USGA) | Most-used golf app | 31% of core golfers use it; 29% of play-app time [E, NGF May 2025]; 3.68M handicap holders (2025) [V via NGF] | Low: official handicap utility, not a growth playbook to copy |
| Arccos | Most "innovative" (78/100) [E, NGF]; PGA TOUR's "Official Game Tracker" [V] | 650K+ members (2024) [V via NGF]; $8M revenue (2023, GetLatka) [E]; $20M Series C Aug 2023 [V] | Low-medium: hardware bundles and brand partnerships (Titleist, EA Sports) |
| TheGrint | #2 downloads in the five-app set | 608,863 US downloads 2025 [E] | Low |
| Golfshot (Golf Genius) | 96% satisfaction [E] | 515,334 US downloads 2025 [E]; "9M+ registered" [U, self-reported] | Low |
| Hole19 | Strong in Europe | 380,476 US downloads 2025 [E]; ~$50K+/mo, 72% ad revenue [E, AppGoblin] | Low |
| SwingU (Golf Genius) | | 345,764 US downloads 2025 [E]; "7M+ registered" [U] | Low |
| V1 Golf / V1 Sports | Best-documented monetisation pivot | +90% revenue in 12 months after dropping freemium (podcast, Nov 2024) [V, RevenueCat] | Monetisation lesson, not content |
| GolfFix (MOAIS) | AI swing coach | ~861K Google Play installs; $14.99/mo, $99.99/yr (US) [E] | Low: no public growth story found |
| Garmin Golf, Shot Scope, Sportsbox AI, Golf Pad, Golf GameBook | Category players | No usable growth data found | Not researched further |

**Runner-up for the "content" interpretation:** none in golf. I searched for golf apps with TikTok
slideshow, faceless or UGC growth stories and found none. The nearest golf items were a TikTok ads
case study for a golf **game** (TapNation *Golf Orbit*, paid Mini Games, 3% CTR) and creator-driven
golf hardware (Shot Scope LM1). Neither is a golf app growth story.

**Runner-up for the "best golf app" interpretation:** Arccos. It has a real moat (sensors, a dataset
of 1.2B shots [U, 2026 agency release]) and a partner-distribution strategy, but that strategy is
hardware bundles and does not transfer to a meditation app as well as 18Birdies' does.

---

## 2. 18Birdies, reverse-engineered

### 2.1 Positioning and App Store optimisation (ASO)
- Title "18Birdies: Golf GPS Tracker", subtitle "Range Finder, Handicap, Score" [V]. Every word is
  a high-volume search term, and the title says the job the app does, not a slogan.
- Social proof leads the description: "featured by Apple as The Best App for Golfers", "trusted by
  more than 10 million golfers", 4.9 stars [V]. The website repeats "THE #1 RATED GOLF GPS APP",
  "10M global users", "120M rounds scored" [V].
- Apple editorial: also featured in Apple's "Your Ultimate Fitness Toolkit" story [V]. They ship
  Apple Watch, iOS 16+ and visionOS support, which is the kind of platform-first work that helps get
  Apple features [U, inference].
- Release cadence: a version roughly every 1-4 weeks (16.26.1 on 12 May up to 16.43.0 in Nov 2026),
  all labelled "Bug Fixes and Improvements" [V]. A steady update rhythm helps ranking and reviews [U].
- Localised in English, Japanese and Korean (the Korean listing name is localised) [V].
- Review base: about 307K ratings at 4.9 [V]. The developer replies to reviews [V].

### 2.2 Freemium funnel and paywall
- **Free hook = the thing you need every round:** GPS yardages on 45,000+ courses, scorecard,
  handicap, basic stats, shot tracking, Apple Watch, community, side games, leagues [V].
- **Premium = "play better":** plays-like distances, club recommendations, 3D greens, heatmaps,
  strokes gained, auto swing detection, AI swing analysis, unlimited Golf School, 25% off a pro
  swing review [V].
- Prices on the US store: Weekly $7.99, Monthly $9.99 / $19.99, Yearly $99.99, Yearly "WB" $69.99,
  plus one-off $2.99 / $9.99 [V]. The "WB" SKU at a 30% discount is most likely a **win-back** offer
  [U, inference]. Several prices on one plan suggests ongoing price tests [U].
- Trial: "free trial for eligible users after download" [V]; an older help page said 14 days [U].
- Premium has existed since July 2017. The CEO's launch letter promised "we will always support
  the free version" [V]. That promise protects the free install funnel.
- Survey evidence the free tier matters in golf: 34% prefer free with ads and only 19% prefer
  premium with no ads; the fair price is ~$30/yr against $50-100 list prices; 40% of lapsed users
  quit on price [E, NGF]. Only 26% of 18Birdies users pay, against 82% for Arccos [E, NGF]. 18Birdies
  wins on **volume**: a huge free base with a small paid share.
- Contrast: **V1 Sports** removed freemium entirely, went paid-only with a free trial, and grew
  revenue 90% in 12 months despite a wave of negative reviews ("for every four users who
  complained, ten would subscribe") [V, RevenueCat, Nov 2024].

### 2.3 Community, gamification and network effects
- **Playing partners are the viral unit.** Add friends, shared rounds, live scoring and live
  leaderboards, up to 10 side games (Skins, Nassau, Wolf, Vegas and more), team mode, leagues,
  tournaments with registration and live scoring, and a feed for swing videos and hole-in-ones [V].
  Every round played with a group shows the app to 3 more golfers [U, inference].
- **Handicap** = the long-term status number that keeps people logging rounds [V].
- **Golf Bucks / DreamGames** (2017-2019): a points currency for logging rounds, accepting friend
  requests (+20) and Premium (2x), spent on prize draws. It was later discontinued [V, old posts].
- **Coach Connect** and Pro Swing Analysis link users to coaches, which is also a paid upsell [V].

### 2.4 Referral and sweepstakes loops (dated)
- 2019: invite a friend and they get a **$5 tee-time credit** [V, Aug 2019 post].
- Until Oct 2023: tiered **referral for Premium**: 1 task = 1 month, 2 = 3 months, 3 = 5 months of
  Premium. Closed Oct 2023 [V, help centre].
- June 2026: **"10 Million Golfers. 10 Dream Courses. 10 Weeks."**: a weekly sweepstakes for a
  dream-course round for two plus a travel stipend. Entry = log a full 9/18-hole round. Bonus entries:
  comment on a friend's round (+1, max 5/wk), refer a new golfer (+3, max 9/wk), share a round (+3,
  max 9), comment with the campaign hashtag on the social post (+5), active Premium (+10). Capped at
  25 entries a week. Prizes were picked by surveying thousands of users [V].
  **This is the key mechanic to copy:** one prize campaign rewards practice, social engagement,
  referrals, social-post comments and paying, all at once, with a weekly reset.

### 2.5 Content and creators
- **Owned social is small.** Instagram @18birdiesapp: 61.6K followers, verified, bio "The Top Rated
  Golf App ... Play Better Golf". About 10 of the last 12 posts are Reels, roughly 2-4 posts a week in
  Oct-Nov 2026, with one collab carousel with another golf club account [V, on the research date].
  TikTok and YouTube pages would not load for measurement [not measured].
- **Paid influencer ambassador program:** "Are you a social media influencer? ... we pay you" with
  an application form [V]. MyGolfSpy named ambassadors Tony Finau, Wesley Bryan and Paige Spiranac
  [U: from a search snippet; the article returned 403].
- **Content partners inside the app:** MyGolfSpy content in the app [U, 403 on fetch]; GolfPunk
  official content partner [U, search snippet].
- **Golf School** lessons and a "Clubhouse" blog: in-app content that is also SEO for the website [V].
- Campaigns run on community hashtags (#18Birdies10M) to tie the social post to the in-app sweepstakes [V].

### 2.6 Conversion path from content to install
- Instagram link in bio = an **AppsFlyer OneLink** (`18birdies.onelink.me/...`) plus two more links [V].
- Website: every CTA ("Try for Free") routes through tracked OneLink URLs to the App Store or Play
  Store, and a pixel logs a "lead" event [V]. OneLink gives per-link install attribution and deep
  links [U: standard AppsFlyer behaviour].
- In-app: friend invites with a referral link, shared rounds and scorecards [V].

### 2.7 Seasonality and metrics
- Downloads peak in July and bottom out in Dec/Jan; 18Birdies goes from about 58K (Jan) to about
  362K (Jul), 6.3x [E, NGF]. Marketing pushes such as the June sweepstakes land just before the peak.
- Funding: revenue-based financing from Decathlon Capital (Sept 2022). That only works with
  predictable subscription revenue [V]. "Most downloaded golf app in 2020 and 2021" [V, quoted in the
  release].
- Reported metrics over time: 1.5M users ("doubled in a year", undated profile) [U]; 2M+ MAU [U];
  10M users (June 2026) [V]; 120M rounds [V].

### 2.8 Runner-up mechanics worth stealing
- **Arccos:** partner bundles (Titleist loyalty members get free sensors plus a **45-day trial**, Apr
  2025; EA Sports PGA TOUR game buyers got sensors plus a trial), PGA TOUR investment and the "Official
  Game Tracker" title (Aug 2023), Meta AI glasses integration (Jul 2026), and a PR agency of record
  (May 2026) [V/U mix, see sources]. The lesson: **borrowed authority plus trials bundled with
  partners**.
- **V1 Sports:** a hard paywall with a trial can beat freemium for a niche coaching app; segment
  users (golfers vs coaches) [V].
- **GHIN:** the official status number (handicap) is the most-used feature in the whole category.
  58% of app use is posting scores [E, NGF]. A status score is the retention hook.

### 2.9 Content-led benchmarks outside golf (for distribution)
- **Cal AI** (calorie app, launched May 2024): about 12 brand-owned TikTok accounts posting carousels
  and faceless videos, plus influencers, then a plateau broken by paid performance ads. MyFitnessPal
  acquired it; reports say 15M downloads and $30M+ annual revenue in under two years [U: secondary
  blogs, figures conflict].
- **Stronger Mobile** (gym app): one founder account, 725 slideshows in 295 days (2.5 a day). Slide 1
  is a tension hook over a selfie ("Grandpa was right", "Skipping legs..."), and slide 2-3 reveals
  the app. It claims 11 videos over 1M views and "700K users" [U: vendor blog, internally inconsistent].
- Shared pattern: **volume** (2-5 posts a day across several accounts), slideshows as cheap test
  units, a soft product reveal inside the story, comment demand ("what app is this?") as the signal,
  and paid ads after organic plateaus [U].

---

## 3. Reverse-engineered playbook for DepthMe + Dan

### 3.1 Mechanic map (golf to meditation)

| 18Birdies mechanic | DepthMe equivalent | Notes |
|---|---|---|
| Free GPS every round (the daily need) | **Free daily sit**: a timer plus one free guided session a day by Dan | Keep it free forever, and say so publicly like the 2017 CEO letter |
| Handicap (status number) | **Practice Score**: a 0-100 rolling score from sessions in the last 20 days, minutes, consistency and depth check-ins | Lower handicap = better, so use "higher score = deeper practice" instead |
| Course stats / strokes gained | **Mind Stats**: calm before/after (1-tap check-in), focus minutes, best time of day, streak, "mind wandering" trend | Premium = the advanced charts, like their strokes-gained |
| Shot tracking / Apple Watch | Watch sit plus heart-rate / HRV during sits (HealthKit) | Platform-first work invites Apple featuring [U] |
| Playing partners, live scoring | **Sit Together**: invite friends to a group sit with live "who's sitting now" | The viral unit: every group sit exposes 2-4 non-users |
| Side games (Skins, Nassau) | **Challenges**: 7-day "No-phone mornings", 21-day "Monk Month", couples or family streaks | Each challenge creates an invite link |
| Leagues / tournaments | **Sangha Circles**: monthly community challenge with a leaderboard of minutes or consistency (opt-in, kind framing) | Avoid "competitive meditation" tone: rank by consistency, not ego |
| Golf School | **Monk School**: short lesson courses by Dan (Premium unlimited, 1 free) | Repurposes long-form YouTube into lessons |
| Coach Connect / Pro Swing Analysis | **Ask Dan**: monthly live Q&A or voice-note answers (Premium or paid add-on) | The high-ticket upsell like their 25%-off pro review |
| Share round / hole-in-one feed | **Share card** after each sit (streak, score, Dan quote, 9:16 for Stories with the app link) | Every share is a tracked link |
| Sweepstakes "10 Dream Courses" | **"Sit with Dan" monthly draw**: a retreat seat or 1:1 call. Entries: complete sits (base), invite a friend (+3), comment on a friend's sit (+1), share a card (+3), comment the keyword on Dan's post (+5), Premium (+10), weekly cap | Needs official rules and no-purchase-necessary terms [legal check] |
| Referral for Premium (1/3/5 months) | Give 1 week Premium to both; 3 friends = 1 month | Simple; RevenueCat promotional entitlements |
| Paid ambassador program | **DepthMe Guides**: yoga/meditation teachers and creators get a code, rev share and free Premium | Application form like 18Birdies' |
| Win-back yearly SKU (WB $69.99) | Win-back annual at about 30% off, offered on cancel or lapse | RevenueCat offerings / Apple win-back offers |
| July seasonality | **January (New Year) and back-to-school/exam stress peaks** [U: assumption, check our own data] | Run the draw just before the peak, as they did in June |

### 3.2 Paywall and onboarding
1. Onboarding quiz (3-5 taps): goal (sleep, anxiety, focus, spiritual), experience, minutes a day,
   **"Where did you hear about DepthMe?"** (YouTube Dan / Instagram / TikTok / friend / other). That
   self-report is the fallback attribution.
2. First sit happens **before** the paywall (value first), then a "Your Practice Score starts today" card.
3. Paywall: annual first with a 7-day trial, monthly as the anchor. Test a weekly plan only if
   the data supports it. A/B test **freemium vs hard paywall** (V1's +90% result says it's worth
   testing) [V for V1, U for us].
4. Win-back annual on cancel. Referral week for both people.

### 3.3 Account structure
- **Dan (face, authority):** YouTube "Dan Free Mind" (long-form + Shorts), Instagram @danmejia3d,
  TikTok (Dan). This is the trust engine, like Arccos's PGA TOUR authority.
- **DepthMe brand account** (IG + TikTok + YouTube Shorts): product demos, app screen recordings,
  share-card reposts, challenge launches, Innertune-style reels (see the `depthme-reel-style` skill).
- **2-3 faceless niche accounts** (the Cal AI pattern): for example "monk wisdom slideshows", "calm
  for anxious minds", "Buddhist quotes/lessons". Carousels plus B-roll Shorts with a soft DepthMe
  mention on the last slide or in the caption. Same team, different audiences, testing hooks cheaply.
  **Check the platform rules:** TikTok and Instagram prohibit inauthentic or deceptive behaviour.
  Keep accounts clearly branded ("by DepthMe") and do not run engagement rings between them.
- **Guides (ambassadors):** 10-30 micro creators (5-50K followers) with codes.

### 3.4 Weekly content plan (starting point; adjust after 4 weeks of data)

| Platform / account | Shorts / Reels | Long-form | Carousels / slideshows | Stories / community | Notes |
|---|---|---|---|---|---|
| YouTube Dan Free Mind | 7 (1/day) | 1 (interview, vlog or guided meditation) | 1 community post | - | Long-form = trust; Shorts chopped from it (dan-shorts-chop) |
| Instagram @danmejia3d | 7 Reels (same Shorts, native upload) | - | 3 carousels (lesson / quote / "monk vs normal life") | 5+ Stories incl. share cards and polls | Every Reel/carousel has a comment keyword |
| TikTok Dan | 7-10 (Shorts plus extra hook variants) | - | 3 photo-mode slideshows | - | TikTok rewards volume; reuse with new hooks |
| DepthMe brand (IG + TikTok + YT Shorts) | 5 (app-in-use, challenge, user share cards) | - | 2 | Challenge stickers | Product-forward; screen recordings |
| Faceless niche accounts (x2-3) | 3-7 each (B-roll + voice/text) | - | 7-14 each (1-2 slideshows/day) | - | The Stronger/Cal AI volume test lane; soft CTA |
| Guides (ambassadors) | 1-2 each/week | - | - | - | Code + tracked link |

Totals: roughly 30-45 short videos and 25-50 slideshows a week. That matches the existing ~30-piece
slate per long video. Approval still stays manual (pieces wait in `pending/`).

**Hook and story patterns to reuse:**
- Tension-then-reveal slideshow (Stronger): slide 1 "I lived as a monk for X years. This is what I
  stopped doing every morning", slides 2-6 the lessons, slide 7 "I put the daily practice in an app ->
  DepthMe (comment SIT)".
- Status/score hooks (handicap analog): "My Practice Score went from 22 to 71 in 30 days. Here's what
  changed."
- Challenge launches (side games): "7-day no-phone morning with me. Comment SIT and I'll send the
  link."
- Social proof (ASO-style): "4.9 stars from N meditators", "N sits logged this week" (only real numbers).
- Sweepstakes post: "Win a seat at my next retreat. Comment the keyword for +5 entries." Mirrors #18Birdies10M.

### 3.5 Conversion path and tracking
1. **One tracked link per piece:** `go.depthme.app/<piece_id>`, our own redirect (or an MMP link
   such as AppsFlyer OneLink, Branch or Adjust). It:
   - logs the click (piece_id, platform, account, timestamp) to Postgres;
   - adds `utm_source=<platform>&utm_medium=<format>&utm_campaign=<piece_id>&utm_content=<hook_variant>`
     for the web landing page;
   - adds the App Store campaign tokens `pt=<provider token>&ct=<piece_id or short code>` (ct is
     limited to a short string, so map long IDs to short codes [U: check the length limit]) so App
     Store Connect counts impressions, product page views, downloads and subscriptions per campaign.
     Shown only after 24 h and 5+ first-time downloads [V].
   - On Google Play, passes `referrer=utm_...` (Install Referrer API) [U: standard].
   - Per-user attribution through install needs an MMP or a deferred deep link. Without one, use
     ct aggregates plus the onboarding survey.
2. **Comment-keyword DMs:** on Instagram (and Facebook), a ManyChat-style automation replies to a
   keyword with a DM that contains the tracked link [U: Meta permits this through official
   Messenger API partners]. TikTok has no equivalent official automation, so use link in bio, pinned
   comment and "search DepthMe". On YouTube use a description link, pinned comment and end screen.
3. **Link in bio:** one landing page with the latest offer. Give each platform its own bio link
   (`go.depthme.app/ig-bio`, `/tt-bio`, `/yt-desc`) so bio clicks separate from per-piece links.
4. **Codes:** per-ambassador and per-campaign promo codes (RevenueCat offer codes) as a second
   attribution signal.
5. **Store the attribution on the user:** RevenueCat subscriber attributes `$mediaSource`, `$campaign`,
   `$creative` = platform / piece_id / hook, set at first launch from the deep link or survey. Every
   purchase webhook then carries the source.

### 3.6 The 10 metrics the analytics screen must show

| # | Metric | Why | How to measure (source) |
|---|---|---|---|
| 1 | **Follower growth** (net new per day/week per account) | Audience compounding | Postiz `GET /api/public/v1/analytics/{integration}?date=7|30` (YouTube also 90) returns daily series plus % change; label "Followers"/"subscribers gained/lost" [V]. Rate limit **30 requests/hour**, so cache nightly into Postgres |
| 2 | **Reach / views** (per account and per piece) | Top of funnel | Postiz platform analytics (IG reach/views, TikTok views, YT minutes watched) plus `GET /analytics/post/{postId}` per piece using `pieces.postiz_post_ids` [V] |
| 3 | **Saves** | Strongest intent signal on carousels/Reels | Postiz IG metrics include saves [V]; TikTok and YT have no saves in Postiz, so use favourites if exposed [U] |
| 4 | **Shares** | Viral spread | Postiz IG + TikTok "shares" [V]; YT shares via YouTube Analytics API [U] |
| 5 | **Engagement rate / keyword comments** | Hook quality; comment-DM volume | Postiz likes + comments; keyword-comment count from the DM automation logs |
| 6 | **Profile visits** | Content -> curiosity about Dan/DepthMe | Instagram native insights; the Graph API removed the `profile_views` time series in Jan 2025 (the scalar may still work, test it) [V/U]. TikTok: not in Postiz. If unavailable, show "n/a" rather than guess |
| 7 | **Link clicks** (per piece, per bio link) | The handoff out of the platform | **Our redirect logs** (IG `website_clicks` was deprecated in the API, Jan 2025 [V]), so our own redirect is the only reliable count |
| 8 | **Installs** (per campaign and total) | Conversion to app | App Store Connect Analytics (campaign `ct` tokens; Analytics Reports API for bulk export) [V]; Google Play Console with UTM referrer; MMP if adopted |
| 9 | **Trial starts** | Paywall conversion | RevenueCat webhook `INITIAL_PURCHASE` with `period_type = TRIAL` (or Stripe `customer.subscription.created` with `status = trialing` for web) [U: check field names in current docs] |
| 10 | **Paid conversions and revenue** (trial -> paid %, new MRR, churn) | The business result | RevenueCat `RENEWAL` events flagged as trial conversion, `CANCELLATION`, `EXPIRATION` (or Stripe `invoice.paid`, `customer.subscription.deleted`) joined to `$campaign` = piece_id [U: check field names] |

Derived ratios to show on top: **click-through rate** (link clicks / reach), **install rate** (installs
/ link clicks), **trial rate** (trials / installs), **trial -> paid**, and **revenue per 1,000 views per
piece**. The last one is the single number that tells Dan which content to make more of.

Data plumbing (fits the current stack: Next.js app + Postgres + Postiz on the VPS):
- A nightly job pulls Postiz platform + per-post analytics for every `pieces` row with
  `postiz_post_ids` into a new `metrics_daily` table (staying under 30 req/h).
- The redirect endpoint writes `clicks(piece_id, platform, ts, ua_hash)`.
- RevenueCat/Stripe webhooks write `subscription_events(user_id, event, period_type, campaign, ts)`.
- App Store Connect Analytics Reports export runs daily for campaign downloads.

### 3.7 First 30 days
1. Week 1: build the redirect plus UTM/ct per piece; add the onboarding source question; connect
   RevenueCat/Stripe webhooks; start the nightly Postiz pull.
2. Week 2: launch Practice Score, share cards and invite links (the minimum social loop).
3. Week 3: start 2 faceless slideshow accounts at 1-2 slideshows a day each; set up the IG keyword DM.
4. Week 4: run the first monthly "Sit with Dan" draw (with legal rules) and open the Guides
   (ambassador) application. Review revenue per 1,000 views per piece and cut the bottom formats.

---

## 4. What is unverified or still open
- Whether the user meant 18Birdies. Confirm the name.
- 18Birdies TikTok and YouTube follower counts, posting cadence and hooks (pages would not load).
- 18Birdies ambassadors (Finau, Bryan, Spiranac) and the MyGolfSpy/GolfPunk partnerships: search
  snippets only.
- All revenue figures for golf apps are estimates. NGF download numbers are third-party estimates.
- Cal AI and Stronger Mobile figures come from secondary or vendor blogs and conflict.
- RevenueCat/Stripe webhook field names, App Store `ct` length limits, ManyChat policy details and the
  Instagram `profile_views` scalar: check the current docs before building.
- The meditation seasonality (January peak) is an assumption; measure it.

---

## 5. Note on the source page "Golf App Competitive Landscape"
Most category numbers come from an NGF "Golf Oracle" page labelled an internal strategy working draft
for USGA meeting prep (Jan 26, 2026), written by NGF's SVP Business Intelligence. It is publicly
reachable on a pages.dev domain. It cites an NGF survey (n=864, May 2025) and third-party download
estimates. Treat it as **[E]**, not official.

---

## 6. Sources
- 18Birdies App Store listing (US): https://apps.apple.com/us/app/18birdies-golf-gps-tracker/id892700751
- 18Birdies website: https://18birdies.com/
- 18Birdies ambassador program: https://18birdies.com/ambassador/
- 18Birdies "10 Million Golfers. 10 Dream Courses. 10 Weeks." (June 2026): https://18birdies.com/clubhouse/community/10-million-golfers-10-dream-courses-10-weeks
- 18Birdies referral program rules (closed Oct 2023): https://help.18birdies.com/article/631-referral-program-rules
- 18Birdies scoring redesign post (Aug 2019, $5 tee-time credit): https://18birdies.com/clubhouse/18birdies-news/why-we-made-changes-to-the-most-important-feature-in-18birdies/
- 18Birdies CEO letter introducing Premium (Jul 18, 2017): https://18birdies.com/clubhouse/18birdies-news/message-ceo-introducing-18birdies-premium/
- Golf Bucks post: https://18birdies.com/clubhouse/news-entertainment/new-ways-to-earn-golf-bucks
- 18Birdies Instagram: https://www.instagram.com/18birdiesapp/
- 18Birdies / Decathlon Capital press release (Sep 29, 2022): https://prnewswire.com/news-releases/18birdies-scores-with-growth-funding-from-decathlon-capital-partners-301636377.html
- Adapty paywall library, 18Birdies: https://adapty.io/paywall-library/18birdies-golf-gps-tracker/
- MyGolfSpy x 18Birdies partnership (403, snippet only): https://mygolfspy.com/mygolfspy-announces-partnership-with-18birdies/
- GolfPunk x 18Birdies (snippet only): https://golfbusinessnews.com/news/media/golfpunkhq-com-partners-with-18birdie/
- NGF Golf App Competitive Landscape (Jan 2026): https://ngf-oracle-reports.pages.dev/usga/golf-app-landscape.html
- AppBrain 18Birdies: https://www.appbrain.com/appstore/18birdies-golf-gps-tracker/ios-892700751
- Hole19 AppGoblin: https://appgoblin.info/apps/794462227
- GolfFix App Store: https://apps.apple.com/us/app/id1586120680 ; AppGoblin: https://appgoblin.info/apps/kr.co.moais.golffix
- V1 Sports on Sub Club (RevenueCat, Nov 27, 2024): https://www.revenuecat.com/blog/growth/alex-prasad-v1-sports-sub-club-podcast
- Arccos x PGA TOUR investment (Aug 15, 2023): https://www.pgatour.com/article/news/company/2023/08/15/arccos-announces-strategic-fundraising-round-headlined-by-the-pga-tour-and-golfs-top-equipment-manufacturers
- Arccos x Titleist: https://www.arccosgolf.com/blogs/community/arccos-and-titleist-announce-new-global-partnership
- Arccos x Meta: https://au.arccosgolf.com/blogs/community/arccos-golf-partners-with-meta-to-elevate-the-performance-of-competitive-and-casual-golfers
- Arccos x EA Sports: https://www.golfmonthly.com/gear/arccos-joins-forces-with-ea-sports-pga-tour-game
- TikTok case study, TapNation Golf Orbit: https://ads.tiktok.com/business/en-US/inspiration/tapnation-golf-orbit
- TikTok newsroom on GolfTok: https://newsroom.tiktok.com/golftok-inspiring-a-new-generation-of-swingers?lang=en-AU
- Stronger Mobile slideshow strategy (vendor blog): https://shortimize.com/blog/the-slideshow-strategy-that-generated-700000-users-in-275-days
- Cal AI multi-account (secondary): https://www.8x.social/en/blog/cal-ai-multi-account
- Cal AI acquisition coverage (secondary): https://www.founded.com/this-teenager-built-a-30m-a-year-calorie-app-in-high-school-then-sold-it-to-myfitnesspal-two-years-later/
- Cal AI influencer-to-paid ladder (secondary): https://founder-playbooks.pages.dev/insight/influencer-to-paid-ads-growth-ladder
- Postiz platform analytics API: https://docs.postiz.com/public-api/analytics/platform
- Postiz post analytics API: https://docs.postiz.com/public-api/analytics/post
- Postiz analytics metrics per platform: https://docs.postiz.com/general/analytics
- App Store Connect campaign links: https://developer.apple.com/help/app-store-connect-analytics/acquisition/campaign-links/
- Instagram Platform changelog (metric deprecations): https://developers.facebook.com/docs/instagram-platform/changelog
