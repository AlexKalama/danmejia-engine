# Postiz setup: self-host on the VPS and connect YouTube, Instagram, TikTok

Who this is for: Dan's team. No coding needed, but you will type a few commands into the VPS terminal.
Every step says what it does and why. Where the official docs don't confirm something, it is marked
**(check in the console, the docs don't say)**.

Sources: the official Postiz docs (docs.postiz.com, read November 2026), the official Postiz
`postiz-docker-compose` repository, and the Google, Meta and TikTok developer docs.
Postiz changes often. If a screen looks different from what this guide describes, trust the screen
and the linked doc page.

Placeholders used below:

- `<DOMAIN>` = our domain, for example `example.com`. Postiz lives at `https://post.<DOMAIN>`, the swipe app at `https://app.<DOMAIN>`.
- `<VPS_IP>` = the public IPv4 address of the Hostinger VPS (hPanel, VPS, Overview).

---

## 1. What you'll end up with

Postiz is an open-source social media scheduler. We run our own copy on the VPS. It holds the
logins for Dan's YouTube, Instagram and TikTok and publishes at the scheduled time. Our swipe app
never talks to the platforms directly. When you swipe right on a piece, the app hands it to Postiz
through Postiz's Public API. Postiz then shows it on its calendar and publishes it when its time
comes. Nothing reaches Postiz without a swipe-approve, and Postiz is where you see the full schedule.

```
  swipe app (app.<DOMAIN>)                 Postiz (post.<DOMAIN>)                platforms
  ------------------------                 ----------------------                ---------
  swipe right  -> publish queue  --API-->  calendar (QUEUE)  --at slot time-->   YouTube
  (max POSTIZ_RATE_LIMIT calls/hour)       time slots per channel                Instagram
  Queue tab  <-- reads states every 2 min  PUBLISHED / ERROR                     TikTok
```

---

## 2. Before you start

### 2.1 Checklist

1. **The VPS.** One Hostinger VPS that runs the whole Docker Compose stack: the swipe app, Postiz and
   its helpers (Postgres, Redis, Temporal), and Caddy. Postiz's docs give these sizes:
   at least 2 vCPU and 2 GB RAM, **4 vCPU and 8 GB RAM recommended**, 20 GB disk minimum, and
   50 GB or more if uploads stay on the VPS disk. The VPS also runs our own app and database, so
   pick a plan with **at least 8 GB RAM**.
2. **DNS records.** Wherever the domain's DNS is managed (Hostinger hPanel or Cloudflare):
   - `A` record, name `post`, value `<VPS_IP>`.
   - `A` record, name `app`, value `<VPS_IP>` (the swipe app).
   - If the domain's DNS is on **Cloudflare**, set both records to **DNS only (grey cloud)**, not
     proxied. Cloudflare's proxy caps uploads at 100 MB on the free plan, which breaks video uploads.
     It also gets in the way of Caddy's automatic certificates.
   - Check that it worked: `ping post.<DOMAIN>` from your own computer should show `<VPS_IP>`.
     DNS changes take from a few minutes to a few hours.
3. **VPS firewall.** Only ports 22 (SSH), 80 and 443 should be open to the internet (hPanel,
   VPS, Firewall). Postgres, Redis, Temporal (7233), the Temporal UI (8080) and Postiz's own port
   (5000/4007) must **not** be reachable from outside. Caddy is the only way in.
4. **Accounts you need, with who must log in:**
   | Platform | Account needed |
   |---|---|
   | YouTube | The Google account that owns or manages Dan's YouTube channel. If the channel is a **Brand Account**, you also need a Google account that has a role on it. |
   | Instagram | Dan's Instagram set to a **Professional** account (Business or Creator), **linked to a Facebook Page**. You also need a Facebook account that has full control of that Page. |
   | TikTok | Dan's TikTok login, plus a TikTok for Developers account. |
   | Cloudflare | Our existing Cloudflare account, the one that has the `dan-content` R2 bucket. You only need it if Postiz stores its uploads in R2 (recommended, see 3.3). |
5. **Public legal pages.** TikTok and Meta (and Google, if you ever verify) ask for a **Privacy
   Policy URL** and a **Terms of Service URL** on a public HTTPS page we control, for example
   `https://app.<DOMAIN>/privacy` and `https://app.<DOMAIN>/terms`. Get these pages online before
   you start step 4. *(Our swipe app doesn't serve these pages yet. Ask the app lane to add them.)*

### 2.2 Time estimates and waiting times

| Step | Your time | Waiting on someone else |
|---|---|---|
| DNS + Postiz install + first login | 45-90 min | DNS propagation: minutes to hours |
| YouTube app + connect | 30-45 min | None for our own channel in Testing mode. Google verification is optional and takes days to weeks. |
| Instagram (Meta app) + connect | 45-60 min | None for our own account (app roles). Meta App Review and Business Verification are only for other people's accounts and take days to weeks. |
| TikTok app + connect | 45-60 min | **TikTok app review takes days. The Direct Post audit takes days to weeks, and until it passes TikTok forces every post to private (see 4.3).** |
| Time slots | 10 min | None |

Start the TikTok application on day one, because it has the longest wait.

---

## 3. Install Postiz on the VPS

The Docker Compose files live in `deploy/vps/` and are written by the VPS build lane. This guide
calls the Postiz part **"the Postiz service in deploy/vps/docker-compose.yml"**. It is based on the
official `gitroomhq/postiz-docker-compose` file. That file brings up Postiz together with Postgres,
Redis and Temporal (Temporal runs the scheduled-post timers). Don't copy settings from blog posts.
Use the names below. They come from the Postiz configuration reference.

### 3.1 Where settings go

1. Log in to the VPS: `ssh root@<VPS_IP>` (or the user the VPS lane set up).
2. Go to the project folder on the server, the one that contains `deploy/`.
3. Open the secrets file in a terminal editor **on the server**: `nano deploy/.env`.
   - All secrets go into this file, typed or pasted **by you, in your own terminal**. Never paste a
     key into a chat, an email, a ticket or a screenshot.
   - Save: `Ctrl+O`, `Enter`. Exit: `Ctrl+X`.
   - Lock the file so only its owner can read it: `chmod 600 deploy/.env`.
4. The Postiz service reads its settings from the environment. We expect it to read them from this
   same `deploy/.env`. If the compose file says otherwise, follow the compose file.
5. **After every change to Postiz settings, recreate the Postiz container.** A plain restart does
   not reload settings. The docs say to run `docker compose down` and then `docker compose up`.
   To recreate only Postiz:
   ```bash
   docker compose -f deploy/vps/docker-compose.yml up -d --force-recreate postiz
   ```
   (Replace `postiz` with the service name if the VPS lane named it differently.)
6. Follow the logs while it starts: `docker compose -f deploy/vps/docker-compose.yml logs -f postiz`
   (stop watching with `Ctrl+C`). Startup errors usually name the missing or broken setting.

### 3.2 The settings Postiz needs, in plain English

**Core (required. Postiz will not start if any of these is missing or wrong):**

| Setting | Our value | What it means |
|---|---|---|
| `MAIN_URL` | `https://post.<DOMAIN>` | Main address, used in links. |
| `FRONTEND_URL` | `https://post.<DOMAIN>` | The address you type in the browser. **It is also the base of every redirect URI** you give Google, Meta and TikTok. It must match exactly: https, no trailing slash. |
| `NEXT_PUBLIC_BACKEND_URL` | `https://post.<DOMAIN>/api` | Where your browser reaches Postiz's backend. Keep it on the same host, or channel connects fail with "Invalid state". |
| `BACKEND_INTERNAL_URL` | `http://localhost:3000` | Postiz talking to itself inside the container. Leave as in the official file. |
| `JWT_SECRET` | long random string | Signs login sessions. Create one with `openssl rand -base64 48`. Set it once and keep it. Changing it logs everyone out. |
| `DATABASE_URL` | set by the VPS lane | Postiz's own Postgres database. |
| `REDIS_URL` | set by the VPS lane | Postiz's Redis. |
| `TEMPORAL_ADDRESS` | set by the VPS lane | Temporal, which fires the scheduled posts. |

**Behaviour:**

| Setting | Our value | What it means |
|---|---|---|
| `IS_GENERAL` | `true` | Branding switch. The official file sets `true`. Leave it. |
| `RUN_CRON` | `true` | Runs the background workers in the same container. Leave it on. |
| `DISABLE_REGISTRATION` | `true` (see 3.5) | Only the first sign-up is allowed. After that the sign-up page closes. Note: this also turns off "sign in with OIDC/OAuth". We don't use that. |
| `API_LIMIT` | `30` (or `90`) | How many **create-post** API calls Postiz accepts per hour, across the whole install. The official compose file sets `30`. Postiz's own default is `90`. See 3.7. |
| `DISALLOW_PLUS` | `true` (optional) | Hides the "upgrade to a paid plan" buttons, which mean nothing on a self-hosted install. |
| `STRIPE_PUBLISHABLE_KEY` | **leave unset** | If this variable is present, Postiz switches into paid-plan mode with limits. The docs say leave the whole payments section out. |

**Storage, token encryption and email are covered in 3.3 and 3.4.** Platform keys
(`YOUTUBE_*`, `FACEBOOK_*`, `TIKTOK_*`) come in section 4.

### 3.3 Where Postiz keeps uploaded videos: local disk or R2

Our app sends each finished video to Postiz with `POST /upload`. Postiz stores its own copy, then
publishes from it. How each platform gets the file:

- **Instagram** downloads the video from a **public HTTPS URL**. Meta's docs say the media "must be
  hosted on a publicly accessible server" at publish time.
- **TikTok:** the Postiz docs say TikTok pulls media from a public URL, and that the media domain
  must be verified in the TikTok developer portal. The current Postiz code uploads **videos**
  straight to TikTok (`FILE_UPLOAD`) and only pulls **photos** from a URL. Verify the media domain
  anyway (step 4.3.4). It costs nothing and covers both cases.
- **YouTube:** Postiz uploads the file itself. No public URL is needed.

So Postiz's media must be reachable at a public HTTPS address. You have two options:

**Option A: local disk (the official default).**
`STORAGE_PROVIDER=local`, `UPLOAD_DIRECTORY=/uploads`, with the uploads folder kept on a Docker volume.
Files are served at `https://post.<DOMAIN>/uploads/...` through Caddy, so they are public over HTTPS.
That satisfies Instagram and TikTok.
Downside: every video ever scheduled stays on the VPS disk. At up to 30 pieces a day that grows by
gigabytes per week, and a full disk stops everything.
Note: the docs call the public-prefix setting `NEXT_PUBLIC_UPLOAD_STATIC_DIRECTORY=/uploads`. The
official compose file writes it as `NEXT_PUBLIC_UPLOAD_DIRECTORY`. Set both to `/uploads` to be safe.

**Option B: Cloudflare R2 (recommended for us).**
`STORAGE_PROVIDER=cloudflare`. Files go to an R2 bucket and get public HTTPS URLs. The docs say R2
"gives you public HTTPS URLs out of the box", so disk space on the VPS is no longer a concern.

Use a **separate bucket for Postiz**, for example `dan-postiz`. Don't use our `dan-content` bucket or
a folder inside it. Postiz needs its bucket to be **publicly readable** and needs **write** keys for
it. `dan-content` holds raw footage and unreleased pieces, so it should stay private, and Postiz
should never hold its keys. Our app downloads from `dan-content` and uploads to Postiz itself.

Steps (based on the Postiz R2 guide):

1. Cloudflare dashboard, **R2**, **Create bucket**: name `dan-postiz`, location Automatic, class Standard.
2. Bucket, **Settings**, **Custom Domains**, **Connect domain**: for example `media.<DOMAIN>`.
   A custom domain only works if `<DOMAIN>`'s DNS is on Cloudflare. If it isn't, you can turn on
   the bucket's `r2.dev` public URL instead. Cloudflare marks `r2.dev` as rate-limited and not meant
   for production, so prefer moving DNS to Cloudflare.
3. Bucket, **Settings**, **CORS policy**: paste the JSON from the Postiz R2 guide, with
   `"AllowedOrigins": ["https://post.<DOMAIN>"]`.
4. R2 overview, **Manage API tokens**, **Create Account API token**. Permission
   **Object Read & Write**, limited to **only** `dan-postiz`. Copy the Access Key ID and the Secret
   Access Key. Also copy the **Account ID** shown on that page.
5. In `deploy/.env` (your own terminal):
   ```
   STORAGE_PROVIDER=cloudflare
   CLOUDFLARE_ACCOUNT_ID=...
   CLOUDFLARE_ACCESS_KEY=...
   CLOUDFLARE_SECRET_ACCESS_KEY=...
   CLOUDFLARE_BUCKETNAME=dan-postiz
   CLOUDFLARE_BUCKET_URL=https://media.<DOMAIN>
   CLOUDFLARE_REGION=auto
   ```
   - `CLOUDFLARE_BUCKET_URL` must be the **public** address (the custom domain or the r2.dev URL).
     Do **not** use the `...r2.cloudflarestorage.com` address that appears as an example in the
     official compose file. That is the private API address, and Instagram can't download from it.
   - The docs show this URL both with and without a trailing `/`. Start without one. After your
     first test upload, open the file's URL in a private browser window. If the video plays, the
     setting is correct.
6. Recreate Postiz (3.1 step 5).
7. Optional: an R2 **lifecycle rule** that deletes objects older than 60 days keeps the bucket small.
   Old posts in Postiz's media library will then show broken previews, which is harmless.
   **(check in the console, the docs don't say whether Postiz needs the file after publishing)**

Either way, test it: in Postiz, open a scheduled test post, copy its media URL, and open it in a
private window. It must play without a login.

### 3.4 Token encryption and email

**Token encryption: turn it on before you connect any channel.** When a channel is connected,
Postiz saves that platform's access token in its database. Without encryption the tokens are saved
as plain text.

1. On the server, create a key: `openssl rand -base64 32`.
2. In `deploy/.env`: `ENCRYPTION_PROVIDER=local` and `ENCRYPTION_KEY=<the key>`.
3. **Back up this key somewhere safe**, for example the team password manager. If the key is lost,
   every channel has to be connected again. Never change it later. The docs say replacing the key
   is not supported yet.
4. Recreate Postiz. The log should show `Encryption provider: local`.
5. Because encryption is on before the first channel is connected, you never need the
   "encrypt existing tokens" workflow from the docs.

**Email: skip it.** If no email provider is set, Postiz activates new accounts immediately. If you
ever add one (`EMAIL_PROVIDER`, `RESEND_API_KEY`, or the SMTP settings `EMAIL_HOST`, `EMAIL_PORT`,
`EMAIL_USER`, `EMAIL_PASS`, `EMAIL_SECURE`, `EMAIL_FROM_NAME`, `EMAIL_FROM_ADDRESS`), new users
will need an activation email.

### 3.5 Caddy (the front door)

The VPS lane writes the Caddy config. Postiz needs the following, based on the Postiz Caddy guide:

1. A site block for `post.<DOMAIN>` that reverse-proxies **everything** to the Postiz container's
   port `5000`, the container's built-in combined frontend and backend. Inside the Docker network
   that is the Postiz container name, port 5000.
2. Do **not** use `tls internal` from the docs example. That is for private test networks. On a
   public domain Caddy gets a free Let's Encrypt certificate automatically, as long as ports 80 and
   443 are open and DNS points at the VPS.
3. Postiz uses secure cookies, so it has to be served over HTTPS. Postiz, its `/api` and its
   `/uploads` all go through this one host. That keeps logins and channel connects working.
4. Caddy has no upload size limit by default, which suits large videos.

### 3.6 First start, first login, admin account

1. Check that `FRONTEND_URL`, `MAIN_URL` and `NEXT_PUBLIC_BACKEND_URL` are set as in 3.2, and that
   `DISABLE_REGISTRATION=true`.
2. Start or recreate Postiz and watch the logs (3.1 steps 5-6) until the errors stop. The first
   start takes a few minutes while the database is created.
3. In your browser open `https://post.<DOMAIN>`. You should see the padlock (valid certificate)
   and the Postiz sign-up page.
4. **Sign up right away.** This first account becomes the owner of the organisation. Use a team
   mailbox and a strong password stored in the team password manager. The docs say that with
   `DISABLE_REGISTRATION=true` only this single first sign-up is allowed, and then the sign-up page
   closes.
5. Check it worked: open `https://post.<DOMAIN>` in a private window. The sign-up option should
   be gone, and only login should be offered.
   - If you prefer, you can sign up first with `DISABLE_REGISTRATION=false`, then set it to `true`
     and recreate. Do it within minutes, because until then anyone who finds the page can sign up.
6. More teammates: Postiz has team invites in Settings. **(check in the console, the docs don't say
   whether invites still work with registration disabled)**. If they don't, share the owner login
   through the password manager.

### 3.7 Public API key for the swipe app

1. In Postiz: **Settings**, **Developers**. Your API key is shown there, with a button to
   **rotate** it. Keys never expire on their own. Rotating is the only way to cancel a key.
2. Copy the key. **In your own terminal on the server**, add these to `deploy/.env`:
   ```
   POSTIZ_API_URL=https://post.<DOMAIN>/api/public/v1
   POSTIZ_API_KEY=<paste the key here>
   POSTIZ_RATE_LIMIT=30
   ```
   - The app sends the key as the header `Authorization: <key>`. No "Bearer", just the key.
   - `POSTIZ_RATE_LIMIT` (default 30) is how many create-post calls **our app** makes per hour.
     It must be **less than or equal to Postiz's `API_LIMIT`**. If it is higher, Postiz answers
     `429 Too Many Requests` and posts get delayed.
   - Each approved piece is **one** create-post call, however many channels it goes to. So 30 per
     hour means up to 30 pieces per hour, which is plenty. Uploads, `find-slot` and reading the post
     list don't count toward the limit. Per the docs, only create-post does.
   - To go faster: raise `API_LIMIT` in the Postiz settings (for example to 90), recreate Postiz,
     then raise `POSTIZ_RATE_LIMIT` to the same number or lower, and recreate the app.
3. Recreate the app container so it picks up the new settings (same command as in 3.1 step 5, with
   the app's service name).
4. **Test it without printing the key.** On the server, from the project folder:
   ```bash
   KEY="$(grep '^POSTIZ_API_KEY=' deploy/.env | cut -d= -f2- | tr -d '"')"
   curl -s -H "Authorization: $KEY" "https://post.<DOMAIN>/api/public/v1/is-connected"; echo
   curl -s -o /dev/null -w "%{http_code}\n" -H "Authorization: $KEY" "https://post.<DOMAIN>/api/public/v1/integrations"
   unset KEY
   ```
   - The first command should print `{"connected":true}`.
   - The second should print `200`. (Once channels are connected, remove the `-o /dev/null -w ...`
     part to see the list. It shows channel names and IDs, never secrets.)
   - `401` means the key is wrong or missing. Copy it again from Settings, Developers.
   - A certificate error or no answer means a DNS or Caddy problem. See section 6.

---

## 4. Connect the platforms

**Rules that apply to all three platforms:**

- Every platform asks for a **redirect URI**: the address it sends you back to after you approve.
  Postiz always uses `https://post.<DOMAIN>/integrations/social/<platform>`. It must match
  **character for character**: https, no trailing slash, no `www`.
- Postiz lists every platform under **Add Channel**, even platforms whose keys aren't set. Clicking
  one that isn't set up just fails. If a connect fails on a fresh install, check the keys first.
- After you put keys in `deploy/.env`, **recreate Postiz** (3.1 step 5) before you try to connect.
- Always start a connect from **Add Channel** inside Postiz, in **one normal browser tab**.
  Don't use a private window unless the step says so. Turn off privacy extensions for
  `post.<DOMAIN>`, and don't refresh the platform's login page halfway through. Breaking any of
  these rules causes "Invalid state".
- When the platform shows its permission screen, **leave every box ticked**. Postiz checks that it
  received every permission it asked for. If even one box was unticked, the connect fails with a
  "not enough scopes" error.
- In the Postiz sidebar, a **red exclamation mark** on a channel means it needs reconnecting.
  A channel at **half opacity** is disabled.

Redirect URIs at a glance:

| Platform (Postiz name) | Redirect URI | Keys in `deploy/.env` |
|---|---|---|
| YouTube | `https://post.<DOMAIN>/integrations/social/youtube` | `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET` |
| Instagram (via Facebook Page) | `https://post.<DOMAIN>/integrations/social/instagram` | `FACEBOOK_APP_ID`, `FACEBOOK_APP_SECRET` |
| Instagram (Standalone), alternative | `https://post.<DOMAIN>/integrations/social/instagram-standalone` | `INSTAGRAM_APP_ID`, `INSTAGRAM_APP_SECRET` |
| Facebook Page (optional) | `https://post.<DOMAIN>/integrations/social/facebook` | `FACEBOOK_APP_ID`, `FACEBOOK_APP_SECRET` (same Meta app) |
| TikTok | `https://post.<DOMAIN>/integrations/social/tiktok` | `TIKTOK_CLIENT_ID`, `TIKTOK_CLIENT_SECRET` |

### 4.1 YouTube

**4.1.1 Open the developer account**

1. Go to `https://console.cloud.google.com`. Sign in with the Google account that owns or manages
   Dan's channel, or with a team Google account. If you use a team account, step 4.1.3 adds Dan's
   account as a test user.
2. Accept the terms if asked.

**4.1.2 Create the project and turn on the APIs**

1. Top bar, project picker, **New Project**. Name: `Dan Postiz`. **Create**, then select it.
2. Menu, **APIs & Services**, **Library**. Search for each of these, open it, and click **Enable**:
   - **YouTube Data API v3** (uploads)
   - **YouTube Analytics API**
   - **YouTube Reporting API**

   The Postiz docs ask for all three. Postiz also asks for analytics access when connecting.

**4.1.3 Consent screen (what Google shows when you connect)**

Google now calls this section **Google Auth Platform**, with the pages Branding, Audience,
Data Access and Clients. **(check in the console, the docs don't say. Menu names change.)**

1. **Google Auth Platform**, **Get started**:
   - App name: `Dan Postiz`. Support email: a team address.
   - Audience: **External**. ("Internal" only exists for Google Workspace organisations and only
     works for users inside them.)
   - Contact email: a team address. Agree to the policy, then **Create**.
2. **Branding**: under **Authorized domains**, add `<DOMAIN>`. Home page `https://app.<DOMAIN>`,
   privacy policy `https://app.<DOMAIN>/privacy`, terms `https://app.<DOMAIN>/terms`. **Save**.
3. **Audience**, **Test users**, **Add users**: add the Google account that will click Connect
   (Dan's, and the account that manages the Brand Account if the channel is one). The Postiz docs
   require this step ("Add yourself as a test user").
4. **Data Access** (optional for now): you can add the scopes Postiz will request, so they are
   listed:
   `userinfo.profile`, `userinfo.email`, `youtube`, `youtube.force-ssl`, `youtube.readonly`,
   `youtube.upload`, `youtubepartner`, `yt-analytics.readonly`.
   Postiz requests them at connect time either way.

**What "Testing" mode means, in plain terms:**

- While the app's publishing status is **Testing**, only the test users can connect. Google's
  OAuth docs say such an app "is issued a refresh token expiring in 7 days". In practice:
  **the YouTube channel goes red in Postiz every 7 days and has to be reconnected** (one click,
  section 4.1.5 step 1).
- To stop the weekly reconnect, go to **Audience** and click **Publish app** to move it to
  **In production**. The YouTube scopes are "sensitive", so Google will offer verification, which
  takes days to weeks. Without verification, the connect screen shows "Google hasn't verified this
  app". You click **Advanced**, then **Go to Dan Postiz (unsafe)**, and it still works for a small
  number of users. **(check in the console, the docs don't say exactly how Google treats an
  unverified production app today, so watch the channel after 7 days.)**
- Simplest plan: start in Testing, confirm everything works, then publish to production.

**4.1.4 Create the OAuth client and put the keys in**

1. **Google Auth Platform**, **Clients**, **Create client** (older layout: **APIs & Services**,
   **Credentials**, **Create credentials**, **OAuth client ID**).
2. Application type: **Web application**. Name: `Postiz`.
3. **Authorized JavaScript origins**: `https://post.<DOMAIN>` (harmless, and some screens ask for it).
4. **Authorized redirect URIs**, **Add URI**: `https://post.<DOMAIN>/integrations/social/youtube`
5. **Create**. Copy the **Client ID** and **Client secret** right away. Google now may show the
   secret only once. **(check in the console, the docs don't say)**. If you lose it, create a
   new secret on the same client.
6. In your own terminal: `nano deploy/.env`, then add:
   ```
   YOUTUBE_CLIENT_ID=...
   YOUTUBE_CLIENT_SECRET=...
   ```
7. Recreate Postiz.

**Brand Account channels, Google Workspace only:** if the Google account belongs to a Google
Workspace organisation, a Workspace admin must mark the app as trusted. In `admin.google.com`, go to
**Security**, **Access and data control**, **API controls**, **Manage Third-Party App Access**,
**Configure new app**, search for the Client ID, and set it to **Trusted**. The Postiz docs say to
allow **at least 5 hours** for this to take effect. Ordinary Gmail accounts skip this step.

**4.1.5 Connect the channel in Postiz**

1. `https://post.<DOMAIN>`, **Calendar** (home screen), left sidebar, **Add Channel**, **YouTube**.
2. Google sign-in: choose the account. If Google asks which channel or Brand Account, pick Dan's
   channel.
3. "Google hasn't verified this app": click **Advanced**, then **Go to Dan Postiz (unsafe)**. This
   is our own app, so it's safe.
4. Permission screen: **leave every box ticked**, then **Continue**.
5. Back in Postiz, a follow-up step asks **which channel** to use. Pick Dan's. The channel isn't
   usable until you finish this step.
6. The channel now appears in the left sidebar with its avatar.

**4.1.6 Check that it works (a private test post)**

1. In the Postiz sidebar, open the YouTube channel's **...** menu and choose **Create a new post**.
2. Attach a short MP4 test video. YouTube takes exactly one video. Write a description.
3. In the YouTube settings: **Title** (2-100 characters), visibility **Private** (or **Unlisted**),
   Made for kids **No**.
4. Schedule it 5 minutes ahead. **(check in the console, the docs don't name the exact buttons)**
5. Watch the calendar. The card should turn **published**, with no red ring. Open YouTube Studio,
   find the video as Private, then delete it.
6. If the card gets a red ring, hover over it. The tooltip shows YouTube's own error message.

**4.1.7 Common YouTube errors**

| What you see | Why | Fix |
|---|---|---|
| Google "Error 400: redirect_uri_mismatch" | The URI in Google Cloud differs from `https://post.<DOMAIN>/integrations/social/youtube`, or `FRONTEND_URL` is wrong | Make both match exactly, with no trailing slash. Recreate Postiz. |
| "Access blocked: ... has not completed the Google verification process" | The Google account isn't a test user | Add it under **Audience**, **Test users** |
| Connect returns with a scopes or permissions error | A box was unticked on Google's screen | Reconnect and leave every box ticked |
| Channel goes red after about 7 days, `invalid_grant` | Testing-mode refresh tokens last 7 days | **Reconnect channel**, or publish the app to production (4.1.3) |
| "YouTube Data API v3 has not been used in project..." | The API isn't enabled | Enable the three APIs (4.1.2) |
| `quotaExceeded` / `uploadLimitExceeded` | Daily upload quota used up. Google's current docs list uploads at "100 calls per day" in a separate Video Uploads quota. | Wait until midnight Pacific time, or ask for more quota in the console. **(check in the console under Quotas)** |
| Custom thumbnail fails, or videos longer than 15 minutes fail | The channel isn't phone-verified for those YouTube features | Verify the channel at `youtube.com/verify` |
| "App blocked" on a Workspace account | The Workspace admin hasn't trusted the app | Brand Account / Workspace step in 4.1.4, then wait 5 hours or more |

**4.1.8 Review status: what works before approval**

- **Before any Google verification:** everything works for the test users, which is all we need.
  The only cost is the 7-day reconnect while the app is in Testing.
- Google's current `videos.insert` docs say: "Videos uploaded from unverified API projects are not
  restricted to private viewing mode." Older projects were locked to private until a YouTube API
  audit. If a **Public** test upload ever comes out locked as private, that is why. The fix is
  Google's YouTube API Services audit. **(check in the console)**

### 4.2 Instagram

**Which connection to use.** Postiz has two Instagram connections:

- **"Instagram"** (Facebook Business login). For a Professional account **linked to a Facebook
  Page**. It uses the Meta app's `FACEBOOK_APP_ID` / `FACEBOOK_APP_SECRET`. **This is our setup.**
  It also supports adding music to Reels.
- **"Instagram (Standalone)"** (Instagram login). For a Professional account with no Page. It uses
  `INSTAGRAM_APP_ID` / `INSTAGRAM_APP_SECRET`. This is the fallback if the Page link gives trouble
  (4.2.8). Our swipe app supports either.

Both can live in the **same Meta app**. Feed videos are published as **Reels**. Postiz can also
publish Stories and carousels.

**4.2.1 Prepare the Instagram and Facebook accounts**

1. In the Instagram app, make sure Dan's account is **Professional** (Business or Creator):
   **Settings**, **Account type and tools**.
2. Link it to Dan's Facebook Page: from the Page's settings, go to **Linked accounts**,
   **Instagram**, or use Meta Business Suite. **(check in the console. Meta moves this menu
   often.)**
3. The Facebook account that will click Connect must have **full control** (admin) of that Page.
4. If Meta says the Page needs **Page Publishing Authorization**, complete it in the Page settings
   first. Meta's docs say publishing is blocked until it's done.

**4.2.2 Create the Meta app**

1. Go to `https://developers.facebook.com/apps`. Log in with the Facebook account from 4.2.1 step 3.
   If asked, register as a developer (phone or email confirmation).
2. **Create App**. If asked, pick or create a **business portfolio** for Dan's business.
3. Use case screen: select the **All** filter on the left, scroll to the bottom, and under
   "Looking for something else?" choose **Other**, then **Next**.
4. App type: **Business**, then **Next**. Name: `Dan Postiz`. Contact email: a team address.
   **Create app**.
   (These steps follow the Postiz docs. Meta's wizard changes often, so if your screens differ,
   pick the options closest to "Other" and "Business".)

**4.2.3 Add Facebook Login for Business and the redirect URI**

1. App dashboard, **Add product** (or **Use cases**), **Facebook Login for Business**, **Set up**.
2. **Facebook Login for Business**, **Settings**:
   - **Valid OAuth Redirect URIs**: `https://post.<DOMAIN>/integrations/social/instagram`
     (add `https://post.<DOMAIN>/integrations/social/facebook` too if you'll ever connect the
     Facebook Page itself).
   - Client OAuth login: **On**. Web OAuth login: **On**. Enforce HTTPS: **On**.
     **(check in the console, the docs don't list these switches)**
   - **Save changes**.

**4.2.4 Permissions**

The current Postiz code asks for these permissions on the Instagram (Business) connect:
`instagram_basic`, `pages_show_list`, `pages_read_engagement`, `business_management`,
`instagram_content_publish`, `instagram_manage_comments`, `instagram_manage_insights`.

1. **App Review**, **Permissions and Features** (or the use case's **Permissions** tab): make sure
   each of these is added. **Standard access** is enough for people who have a role on the app.
2. **Advanced access** (needs Meta **App Review** plus **Business Verification**) is only required
   when accounts *without* a role on the app connect. The Postiz Facebook doc says personal-use
   installs don't need it. We only connect Dan's own accounts, so **skip App Review**.

**4.2.5 App roles, app settings, Live mode**

1. **App Roles**, **Roles**: the Facebook account that clicks Connect must be **Administrator** or
   **Developer** of the app. If another person's Facebook account manages the Page, **Add People**,
   choose Developer, and have them accept the invite. If Instagram ever says
   **"Insufficient developer role"**, also add Dan's Instagram handle as an **Instagram Tester**.
   Accept the invite in the Instagram app, under **Settings**, **Apps and websites**, **Tester
   invites** (web: `instagram.com/accounts/manage_access/`).
2. **App settings**, **Basic**: fill in **Privacy Policy URL**, **Terms of Service URL**,
   **User data deletion** (an instructions URL is fine), **App icon**, **Category**, and
   **App domains**: `<DOMAIN>`. **Save changes**.
3. Copy the **App ID** and the **App Secret** (click **Show**. Meta asks for the Facebook password).
4. **App Mode: Development or Live.** The Postiz Facebook doc says: switch to **Live**, otherwise
   posts "will display for yourself but will not be visible for other users". That warning is
   written for Facebook Page posts. Whether a Development-mode app's Instagram posts are public is
   **(check in the console, the docs don't say)**. To be safe, do the first test in Development
   (4.2.7), then switch the app to **Live**. That works once step 2 is filled in. Standard access
   stays fine for people with roles.

**4.2.6 Keys and connect**

1. In your own terminal: `nano deploy/.env`, then add:
   ```
   FACEBOOK_APP_ID=...
   FACEBOOK_APP_SECRET=...
   ```
2. Recreate Postiz.
3. Postiz: **Add Channel**, then **Instagram** (not "Instagram (Standalone)").
4. Facebook opens: **Continue as ...**. If it offers **Edit previous settings** or
   **Choose what you allow**, open it and tick **Dan's Instagram account and the linked Facebook
   Page**. If you pick only the Page and not the Instagram account, no Instagram account shows up
   in Postiz.
5. Leave every permission switched on, then **Save** / **Continue**.
6. Back in Postiz, pick the Instagram account if there are several. It appears in the sidebar.

**4.2.7 Check that it works**

Instagram has no "private" or "unlisted" option for API posts. Anything you publish to Dan's account
is live. Choose one of these:

- **Best:** create a throwaway Instagram Professional account linked to a test Facebook Page that
  the team controls. Connect it as a second Instagram channel. Post a short test video there. Then
  **Disable** that channel (**...** menu, **Enable / Disable Channel**) so the swipe app never picks
  it. Our app uses the first enabled Instagram channel, unless `POSTIZ_INTEGRATION_INSTAGRAM` in
  `deploy/.env` pins a specific channel ID (**...** menu, **Copy Channel ID**).
- **Or:** post one short test Reel to Dan's account and delete it from the Instagram app afterwards.

Then check the calendar card turns published, and open the Reel. If the card has a red ring, the
tooltip shows Meta's error text.

**4.2.8 Common Instagram errors**

| What you see | Why | Fix |
|---|---|---|
| Facebook: "URL blocked: This redirect failed because the redirect URI is not whitelisted" | Valid OAuth Redirect URIs don't match exactly | Fix 4.2.3, character for character |
| "Instagram must be business and connected to a Facebook page" / no accounts listed | Not Professional, not linked, or not selected during login | 4.2.1, then reconnect and tick both the Page and the IG account under **Edit previous settings** |
| "Insufficient developer role" | That account has no role on the Meta app | Add an app role / Instagram Tester (4.2.5 step 1) and accept the invite |
| Connects, but posts fail with permission errors | Permissions missing, or the account has no role | 4.2.4 and 4.2.5. Advanced access would only be needed for accounts with no role. |
| Error mentions **Page Publishing Authorization** | The Page needs PPA | Complete it in the Page settings (4.2.1 step 4) |
| "Media could not be fetched" / video download error | Postiz's media URL isn't public HTTPS | Fix storage (3.3). Open the media URL in a private window to test. |
| Channel goes red after about 2 months | Postiz treats the Instagram login as valid for about 59 days | **Reconnect channel** as the same account |
| Too many posts error | Meta limit: **100 API-published posts per 24 hours** per account | Space posts out |
| "Unsupported file type" while connecting | Profile picture format hiccup | Retry. The docs say it usually works the second time. |
| Can't get the Page link to work at all | Page or permission tangles | Use **Instagram (Standalone)**: Meta app, **Add product**, **Instagram**, **API setup with Instagram login**, **Set up Instagram business login**, redirect URI `https://post.<DOMAIN>/integrations/social/instagram-standalone`. Copy the **Instagram App ID / App Secret** shown there into `INSTAGRAM_APP_ID` / `INSTAGRAM_APP_SECRET`. Add the account as Instagram Tester and accept. Recreate. **Add Channel**, **Instagram (Standalone)**. (No Reels music in this mode.) |

**4.2.9 Review status: what works before approval**

- **Development mode, no App Review:** connect and publish work for accounts that have a role on the
  app. That covers Dan's own account.
- **Live mode with standard access:** same as above, plus the Facebook-side visibility issue
  described in 4.2.5 is resolved.
- **App Review and Business Verification** are only needed to let outside accounts connect. We
  don't need them.

### 4.3 TikTok

**Read this first: before TikTok's audit, posts are forced to private.** The Postiz docs and
TikTok's Content Sharing Guidelines say:

- "Unaudited API Clients can only post contents in `SELF_ONLY` viewership". In other words, private.
- At most **5 users** can post through an unaudited app in 24 hours.
- "All user accounts using the API client to post must be set to private at the time of posting."

So **until the audit passes, Postiz cannot publish public TikToks to Dan's public account at all.**
Posts fail with "App not approved for public posting" (TikTok code
`unaudited_client_can_only_post_to_private_accounts`). What you can do in the meantime:

- Test the whole chain on a **private test TikTok account** with privacy **Only me** (`SELF_ONLY`).
- Or use Postiz's **"Upload without posting"** mode (API: `content_posting_method: UPLOAD`). This
  sends the video to Dan's TikTok app **inbox**, where he finishes and posts it by hand **within
  24 hours**, otherwise it is discarded. Whether unaudited apps may use inbox upload is **(check in
  the console, the docs don't say)**. Warning from the Postiz docs: in this mode Postiz reports the
  post as **published** even though it isn't live until Dan finishes it.

Separately, TikTok caps **all** apps (audited or not) at about **15 Direct Posts per creator per
24 hours**, shared across every app that posts to that account.

**4.3.1 Open the developer account**

1. Go to `https://developers.tiktok.com` and **Log in** / sign up. Use a team login. Dan's TikTok
   is connected later, in 4.3.6.
2. Create or join an **organization** for Dan's business if asked. **(check in the console)**

**4.3.2 Create the app**

1. **Manage apps** (`developers.tiktok.com/apps`), **Connect an app** / **Create app**.
2. Fill in **App details**:
   - App icon, name (for example `Dan Postiz`. TikTok rejects names containing "TikTok"),
     category, description ("Schedules and publishes our own creator's videos from our internal
     dashboard").
   - **Terms of Service URL** and **Privacy Policy URL**: our public HTTPS pages (2.1 step 5).
   - **Platforms**: tick **Web** only. Website URL: `https://app.<DOMAIN>`.
   - If TikTok asks you to **verify the URL / domain**, do it with the file or DNS TXT record it
     gives you. TikTok requires a public HTTPS site you control.

**4.3.3 Add products and the redirect URI**

1. **Add products**, **Login Kit**. Under Login Kit, **Redirect URI** (Web):
   `https://post.<DOMAIN>/integrations/social/tiktok`
   TikTok doesn't accept `http://`. (The Postiz docs also mention a `http://localhost:4200/...`
   address. That only applies to developers running Postiz on their own laptop. Ignore it.)
2. **Add products**, **Content Posting API**. Inside it, turn **Direct Post** **on**.

**4.3.4 Scopes and verified domains**

1. **Scopes**: add all of these. The current Postiz code refuses to connect if any is missing:
   - `user.info.basic`, `user.info.profile`, `user.info.stats`
   - `video.list`
   - `video.upload`, `video.publish`

   (The Postiz docs list `user.info.basic`, `video.create`, `video.publish`, `video.upload` and
   `user.info.profile`. The Postiz code checks for the six above. If `video.list` or
   `user.info.stats` isn't offered, it may need an extra product such as **Display API**:
   **(check in the console, the docs don't say)**.)
2. **Verified domains / URL properties** for the Content Posting API: add the domain Postiz serves
   media from. That is `media.<DOMAIN>` (R2, option B in 3.3) or `post.<DOMAIN>` (local disk,
   option A). The Postiz docs require it ("Ensure the media domain is listed under your TikTok
   developer account's verified sites"). TikTok's error `url_ownership_unverified` means this step
   is missing.

**4.3.5 Keys**

1. App page, **Credentials**: **Client key** (16 characters) and **Client secret** (32 characters).
2. In your own terminal: `nano deploy/.env`, then add:
   ```
   TIKTOK_CLIENT_ID=<client key>
   TIKTOK_CLIENT_SECRET=<client secret>
   ```
3. Recreate Postiz.

**4.3.6 Submit for review, connect, then apply for the Direct Post audit**

1. **App review**: TikTok reviews the app itself before outside logins work in production. Click
   **Submit for review**. Explain the use case and attach a **demo video** of the real flow:
   Postiz login, **Add Channel**, TikTok authorisation, composing and scheduling a post on
   `https://post.<DOMAIN>`. Expect **several days**. Before approval, TikTok offers a **Sandbox**
   for testing with listed target users. It may have its own client key and secret.
   **(check in the console, the docs don't cover sandbox or review)**
2. **Connect in Postiz** (after approval, or with sandbox keys): **Add Channel**, **TikTok**, log in
   as Dan, **Authorize** with every permission. You are sent back to Postiz and the channel appears.
   - Known issue: the `/integrations/social/tiktok` page sometimes crashes with
     "cannot read properties of undefined". Start over from **Add Channel** in a fresh **private**
     window. This is the one exception to the no-private-window rule.
3. **Direct Post audit**: apply from the **Content Posting API** section of the app. TikTok checks
   that the posting experience follows its Content Sharing Guidelines, for example that the creator
   chooses privacy and interaction settings. Expect **days to weeks**. Until it passes, the
   restrictions at the top of 4.3 apply. **(check in the console. Postiz's docs don't describe the
   audit form.)**

**4.3.7 Check that it works**

- **Before the audit:** use a **private** test TikTok account. Connect it as a second TikTok channel,
  post a short video with **Post directly to TikTok** and privacy **Only me** (`SELF_ONLY`), then
  check it in the TikTok app. Afterwards **Disable** that channel, or pin Dan's channel with
  `POSTIZ_INTEGRATION_TIKTOK=<channel id>` in `deploy/.env`.
- **After the audit:** post one video to Dan's account with privacy **Only me**, check it, then
  delete it or switch it to Everyone in the TikTok app.
- Note: TikTok doesn't return a post link for **Only me** posts, so the Postiz card shows no link
  to the video. That's normal.

**4.3.7b The swipe app's TikTok switches (set in `deploy/.env`, then recreate the app container)**

| Stage | Set | What happens |
|---|---|---|
| Testing on a private test account, before the audit | `POSTIZ_TIKTOK_PRIVACY=SELF_ONLY` | Every TikTok post goes out as **Only me**; the approve sheet shows the visibility locked. |
| Dan's public account, before the audit | `POSTIZ_TIKTOK_METHOD=UPLOAD` | The video lands in Dan's TikTok **inbox** as a draft; he finishes and posts it in the TikTok app within 24 h. Postiz (and the Queue tab) show it as published as soon as the draft arrives. |
| After the audit passes | remove both lines | Direct Post with the visibility picked in the approve sheet (default Everyone). |

TikTok captions are trimmed to 2,000 characters (the sheet's counter turns red near the limit).



| What you see | Why | Fix |
|---|---|---|
| TikTok page: redirect_uri error | Login Kit redirect URI doesn't match, or isn't https | 4.3.3 step 1, exactly |
| "Missing required permissions, please re-authenticate with all scopes" / not enough scopes | A scope isn't enabled on the app, or wasn't approved at login | 4.3.4 step 1, then **Reconnect channel** |
| "App not approved for public posting" (`unaudited_client_can_only_post_to_private_accounts`) | No Direct Post audit yet | Audit (4.3.6 step 3). Until then use a private account with `SELF_ONLY`, or inbox upload. |
| "Privacy level mismatch" (`privacy_level_option_mismatch`) | The chosen privacy isn't allowed for this account or app | Use **Only me** before the audit. After it, use a level the account allows. |
| "You have to upload the picture/video to Postiz when sending a URL" (`url_ownership_unverified`) | Media domain not verified | 4.3.4 step 2 |
| "TikTok daily user limit reached, please re-connect your account" | The app's 24-hour active-creator cap was hit, and Postiz disconnects the channel | Wait, then **Reconnect channel** |
| "TikTok detected potential spam" | Too many similar posts, or too fast | Space posts out. Remember the roughly 15 posts per day per creator cap. |
| "Invalid file format or specifications not met" | Video format | MP4, H.264, AAC, 30 fps or less, 1080x1920 (from the Postiz upload guide) |
| Blank page / "cannot read properties of undefined" on connect | Known Postiz bug | Retry from **Add Channel** in a fresh private window |

**4.3.9 Review status: what works before approval**

| Stage | What works |
|---|---|
| App not reviewed | Sandbox testing only, with listed target users **(check in the console)** |
| App approved, **no** Direct Post audit | Posts only as **Only me**, only to **private** accounts, max 5 users per day. Dan's public account can't receive posts. |
| Audited | All privacy levels. The roughly 15 posts per day per creator cap still applies. |

---

## 5. Time slots and seeing the schedule

### 5.1 Set each channel's posting times (time slots)

A time slot is a time of day a channel normally posts at. Our app's **"next free slot"** option asks
Postiz's `find-slot` for each channel's next free slot, so **these slots decide when approved pieces
go out.**

1. Postiz, **Calendar**, left sidebar, the **...** menu on a channel (for example YouTube),
   **Edit Time Slots**.
2. Pick **Hour** and **Minutes**, then **Add**. Repeat for every slot. Example starting point:
   YouTube 09:00 and 18:00; Instagram 08:00, 12:30, 19:00; TikTok 11:00, 17:00, 21:00. Agree
   the real times with Dan.
3. Click **Save Changes**. Nothing takes effect until you save.
4. Do the same for each channel. A channel with no slots shows "No time slots added yet". That's
   allowed, but then "next free slot" has no times to choose from.

Things to know:

- **Slots use the timezone of the browser where you set them.** Postiz has no per-account timezone.
  09:00 means 09:00 wherever the person setting it is sitting, not where the audience is. Convert
  the times yourself if needed, and check the result on the calendar.
- Slots are a convenience, not a limit. Any time can still be chosen by hand.
- When one piece goes to several channels, our app takes the **latest** of the channels' next free
  slots, so the piece goes out on all of them together.
- The app spaces create-post calls across the hour (`POSTIZ_RATE_LIMIT`), so 30 approvals in a row
  arrive in Postiz over about an hour, not all at once.

### 5.2 Where the calendar is

The **Calendar** is Postiz's home screen. Scheduled posts, drafts and published posts all sit on it.

| View | Shows |
|---|---|
| **Day** | Rows built from your time slots, plus any time that already has a post. This is the best "what goes out today" view. |
| **Week** | 7 columns by 24 hours |
| **Month** | 6 by 7 grid |
| **List** | Posts grouped by date, with filters **All / Scheduled / Draft / Published**, 100 per page |

Reading a post card:

- A **red ring** means it failed. Hover over it for the platform's own error message.
- **`Draft:`** at the start means it will never publish until someone schedules it.
- **Struck through** means the time is in the past.
- Card colour comes from the post's first tag.
- Hover a card for **Preview** (a public read-only link: anyone with the link can see it),
  **Statistics**, **Duplicate** and **Delete**.

Careful when changing things in Postiz:

- **Dragging** a scheduled card to another time reschedules it straight away, with no confirmation.
  Our app picks up the new time on its next sync.
- Dragging an **already published** card asks what you mean. Choose **"Just update the post details"**.
  **"Reschedule the post" publishes it again.**
- A post going to three channels shows as three cards. Deleting one card deletes only that channel's
  post. Prefer cancelling from the swipe app. If you delete in Postiz, the app's Queue card may not
  notice. **(check)**

### 5.3 What the states mean

The Public API reports one state per channel post:

| State | In Postiz | Meaning |
|---|---|---|
| `QUEUE` | Scheduled card | Waiting for its time. Postiz will publish it. |
| `PUBLISHED` | Published card, with a link to the live post (none for TikTok "Only me") | Done. Note: TikTok **Upload without posting** also reports `PUBLISHED`, even though Dan still has to finish it in the app. |
| `ERROR` | Red ring, error in the tooltip | The platform refused it. Failed posts are **not retried automatically**. Fix the cause, then reschedule it (or retry from the app). |
| `DRAFT` | `Draft:` card | Never publishes until someone moves it to scheduled. Our app doesn't create drafts. |

### 5.4 How the swipe app's Queue tab mirrors this

- Swipe right: the piece becomes **approved** and joins the app's publish queue. At most
  `POSTIZ_RATE_LIMIT` pieces per hour are sent to Postiz. Once Postiz accepts one, the piece becomes
  **scheduled** and appears on the Postiz calendar.
- About every 2 minutes (`POSTIZ_SYNC_S`, default 120 seconds) the app reads the post list from
  Postiz and copies each channel's state, time and live link onto the Queue card.
- When **every** channel of a piece is `PUBLISHED`, the piece becomes **posted**.
- An `ERROR` shows on the Queue card with the platform's message and a retry button.
- The Queue tab shows approved, scheduled and posted pieces from the **last 14 days**. Postiz's
  calendar is the full history, and the place to see exactly what posts when.
- If `POSTIZ_API_URL` or `POSTIZ_API_KEY` is missing, approvals simply wait in the queue. Nothing
  is lost.

---

## 6. Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `https://post.<DOMAIN>` doesn't load, or shows a certificate error | DNS not pointing at the VPS yet, ports 80/443 closed, or Cloudflare proxy turned on | `ping post.<DOMAIN>` shows `<VPS_IP>`. Open 80/443 in the hPanel firewall. Set Cloudflare DNS-only. Check the Caddy logs. |
| Postiz container keeps restarting | A required setting is missing or wrong, or Postgres/Redis/Temporal is unreachable | `docker compose -f deploy/vps/docker-compose.yml logs postiz`. Check the settings in 3.2. |
| `postgres ECONNREFUSED` in the logs | Wrong host in `DATABASE_URL`, or Postgres not ready | Use the Postgres service name, not `localhost`. Check the Postgres logs. |
| "Origin not allowed" on the calendar, or login loops / 404 on `/api/...` | `FRONTEND_URL` / `NEXT_PUBLIC_BACKEND_URL` don't match the address in the browser | Set them exactly as in 3.2 (https, same host). Recreate. |
| Everyone logged out after a restart | `JWT_SECRET` changed | Set it once and keep it |
| Postiz won't start after enabling encryption | `ENCRYPTION_KEY` missing or invalid | Restore the backed-up key. Never change it. |
| "Invalid state" after approving on the platform | Two tabs, refreshed login page, privacy extension, or split domains | One fresh normal tab, start again from **Add Channel**. Keep everything on `post.<DOMAIN>`. |
| `invalid_grant` | Code reused or expired, redirect URI mismatch, or YouTube 7-day Testing expiry | Start the connect again. Check the URI. See 4.1.3. |
| "Failed to fetch" when connecting | The VPS can't reach the platform's API | Check outbound HTTPS from the VPS. No egress firewall blocking `googleapis.com`, `graph.facebook.com`, `open.tiktokapis.com`. |
| Platform listed but connect fails instantly | That platform's keys aren't set, or Postiz wasn't recreated | Section 4 keys, then recreate |
| Channel shows a red exclamation | Token expired | **...** menu, **Reconnect channel**, as the **same** account. Reschedule posts that failed. |
| API returns `401` | Wrong or rotated key | New key from Settings, Developers into `deploy/.env`. Recreate the app. |
| API returns `429` | More create-post calls than `API_LIMIT` this hour | Make `POSTIZ_RATE_LIMIT` less than or equal to `API_LIMIT` |
| API returns `413` / PayloadTooLarge | Media sent inside the post body | The app uploads with `/upload` first. If you see this, report it to the app lane. |
| "Failed to load video metadata" | Unusual video format | MP4, H.264, AAC, 30 fps or less |
| Instagram or TikTok can't fetch media | Media URL isn't public HTTPS, or the domain isn't verified (TikTok) | 3.3 test in a private window. 4.3.4 step 2. |
| VPS disk filling up | Local uploads (option A) | Move to R2 (option B), or clean old uploads |
| Post published but shows no statistics or link | Platform didn't return the post ID | Statistics modal, **connect** step: paste the live post URL |
| A post went out twice | A published card was dragged and **Reschedule** chosen | Delete the duplicate on the platform. Next time choose **Just update the post details**. |

---

## 7. Security

1. **Keys live only in `deploy/.env` on the server**, typed or pasted by you in your own SSH
   terminal (`nano deploy/.env`), with `chmod 600 deploy/.env`. Never paste a key into a chat
   (including with Claude), an email, a ticket, a screenshot or a git commit. If one is ever pasted
   somewhere, treat it as leaked and rotate it.
2. **Rotate the Postiz API key** in Postiz under **Settings**, **Developers**, whenever someone with
   access leaves or a key may have leaked. Rotating is the only way to cancel a key, since keys
   never expire on their own. Then update `POSTIZ_API_KEY` in `deploy/.env` and recreate the app
   container. Until you do, the app's approvals wait in the queue.
3. **Platform secrets** (`YOUTUBE_CLIENT_SECRET`, `FACEBOOK_APP_SECRET`, `TIKTOK_CLIENT_SECRET`,
   R2 keys) can each be reset in their own console. Reset the secret, update `deploy/.env`,
   recreate Postiz. Connected channels usually keep working. If one turns red, reconnect it.
4. **Token encryption** (3.4) keeps the platform logins encrypted in the database. Back up
   `ENCRYPTION_KEY` in the team password manager. Losing it means reconnecting every channel, and
   changing it is not supported. Database backups made before encryption was turned on still hold
   plain tokens, so delete them.
5. **`JWT_SECRET`**: set it once, keep it secret, and change it only if it leaked. Changing it logs
   everyone out.
6. **Sign-up closed:** keep `DISABLE_REGISTRATION=true`. Owner login in the password manager.
7. **Nothing public except Caddy:** only ports 22, 80 and 443 open. The Temporal UI (8080) shows
   internal jobs and must never be public. If you ever need it, use an SSH tunnel from your
   computer, for example `ssh -L 8080:localhost:8080 root@<VPS_IP>`, and only if the VPS lane
   bound it to localhost.
8. **Least access for storage:** Postiz gets its own R2 bucket and a token limited to that bucket.
   It never holds the keys to `dan-content`.
9. **Preview links** from the calendar are readable by anyone who has the link. Treat them as
   unlisted, not private.
10. **Nothing posts by itself:** only a swipe-approve in our app creates a post in Postiz. To stop
    all posting immediately, **Disable** the channels in Postiz (**...** menu). Posts and history
    are kept.

---

### Appendix: every setting named in this guide

Postiz service: `MAIN_URL`, `FRONTEND_URL`, `NEXT_PUBLIC_BACKEND_URL`, `BACKEND_INTERNAL_URL`,
`JWT_SECRET`, `DATABASE_URL`, `REDIS_URL`, `TEMPORAL_ADDRESS`, `IS_GENERAL`, `RUN_CRON`,
`DISABLE_REGISTRATION`, `API_LIMIT`, `DISALLOW_PLUS`, `STRIPE_PUBLISHABLE_KEY` (leave unset),
`STORAGE_PROVIDER`, `UPLOAD_DIRECTORY`, `NEXT_PUBLIC_UPLOAD_STATIC_DIRECTORY`,
`NEXT_PUBLIC_UPLOAD_DIRECTORY`, `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_ACCESS_KEY`,
`CLOUDFLARE_SECRET_ACCESS_KEY`, `CLOUDFLARE_BUCKETNAME`, `CLOUDFLARE_BUCKET_URL`,
`CLOUDFLARE_REGION`, `ENCRYPTION_PROVIDER`, `ENCRYPTION_KEY`, `EMAIL_PROVIDER`, `RESEND_API_KEY`,
`EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USER`, `EMAIL_PASS`, `EMAIL_SECURE`, `EMAIL_FROM_NAME`,
`EMAIL_FROM_ADDRESS`, `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `FACEBOOK_APP_ID`,
`FACEBOOK_APP_SECRET`, `INSTAGRAM_APP_ID`, `INSTAGRAM_APP_SECRET`, `TIKTOK_CLIENT_ID`,
`TIKTOK_CLIENT_SECRET`.

Swipe app: `POSTIZ_API_URL`, `POSTIZ_API_KEY`, `POSTIZ_RATE_LIMIT`,
`POSTIZ_INTEGRATION_<PLATFORM>` (for example `POSTIZ_INTEGRATION_TIKTOK`), `POSTIZ_SYNC_S`,
`POSTIZ_TIKTOK_PRIVACY`, `POSTIZ_TIKTOK_METHOD`, `POSTIZ_YOUTUBE_THUMBNAIL`, `POSTIZ_UPLOAD_MODE`.
