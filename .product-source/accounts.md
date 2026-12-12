# Accounts made for MD Nexa (2026-12-11)

Not in git: `.product-source/` is gitignored.

## Tumblr — live
- URL: https://www.tumblr.com/mdnexabuildnotes
- email: mdnexa9@gmail.com
- password: Nx7-Bramble-Quiet-2026
- Post: "Play rejected my WebView app — the four reasons and the fix" (published, links to the article with utm_source=tumblr).
- Email verification link expired; "Resend email" is on the dashboard banner if verification is needed again.

## WordPress.com — post published, blog still private
- Login: mdnexa9@gmail.com, "Email me a login link" (no password). Magic links work.
- Site: mdnexaplaynotes.wordpress.com (Free plan), post id 4:
  https://mdnexaplaynotes.wordpress.com/2026/12/11/play-rejected-my-webview-app-the-four-reasons-and-the-fix/
- Problem: visibility stays "Coming soon" (public URL returns 410). The launch flow and the settings API answer
  "unauthorized: API calls to this endpoint have been disabled", so the site cannot be made public from here yet.
  Retry the launch later from https://wordpress.com/home/mdnexaplaynotes.wordpress.com.

## Hashnode — live
- https://mdnexa.hashnode.dev/play-rejected-my-webview-app-the-four-reasons-and-the-fix
- Canonical set to https://mdnexa.online/articles/google-play-webview-rejection/

## Blocked today
- Blogger (Google): sign-in asks for the Google password, or a code sent to a recovery address we cannot read.
- Medium, Substack: the Continue button does nothing.
- dev.to: Cloudflare Turnstile.
- Gumroad Discover: needs $100 of sales plus a risk review before any product is listed.

## Gumroad listing check — 2026-12-11 (Play Rejection List, `jelbj`)
- Checkout tested as a logged-out buyer in a clean browser: product page -> "I want this!" -> gumroad.com/checkout.
  Total US$3, Stripe card fields render, "Pay US$3" enabled, no console errors. Nothing on our side blocks payment.
- Dashboard -> Sales -> Checkout funnel (11 Nov - 11 Dec): only "Nexa Dodge" (1 opened) and
  "The Launch Audit" (1 opened). The Play Rejection List has **0** opened checkouts, so nobody has
  reached its checkout yet. The free audit at $0 goes through as a "Get" checkout (no card), so it is not blocked either.
- Fixed on the listing: Summary line was empty -> filled; "Additional details" was empty -> three details
  (Inside / Before you resubmit / Format); Cover was empty -> uploaded assets/covers/play-rejections.jpg (1392x752).
- Verified live: summary, attributes and cover all appear at https://nexa1.gumroad.com/l/play-rejections
- The Gumroad account pays out in EUR with a $100 minimum (registered in Italy). No PayPal button at checkout — Gumroad
  shows Card, Cash App Pay and Klarna only. Not changeable from here.

## First-sale push — 2026-12-11 (later)
- Discount code `FIRST10` created in Gumroad: 50% off, product = Play Rejection List only, status Live, uses 0/∞.
  The use limit could not be set in the form (the quantity field would not validate), so deactivate the code by hand
  after the first sale: https://gumroad.com/checkout/discounts -> FIRST10 -> Edit.
- Discount link, verified end to end at checkout ("Pay US$1.50"):
  https://nexa1.gumroad.com/l/play-rejections?code=FIRST10
- **Tumblr account `mdnexabuildnotes` was TERMINATED by Tumblr.** Login shows "Your account has been terminated."
  The live post and the blog are gone. Do not post promo links from a fresh Tumblr account again: that is what
  the spam check reacts to. Support form only, if we ever want it back.
- **X now blocks posting**: the composer redirects to /i/graduated-access ("be sure there is a human behind this
  account"). The two earlier posts stay live. Posting from X may work again later; do not retry in a loop.
- LinkedIn: logged in, but the composer opens a consent/editor dialog that never shows the text field from
  automation. The earlier article post is still live.

## FIRST10 limit + site button — 2026-12-11 (later still)
- `FIRST10` now has a hard cap: Limit quantity = 10 uses AND Limit validity period ends Dec 18, 2026 23:59 PST
  (start Dec 11, 7:06 AM PST). Discounts table shows "Uses 0/10", "Term Dec 11 - Dec 18", Status Live.
  It must not be deactivated by hand any more: it stops by itself after 10 uses or on Dec 18.
  Check it here: https://gumroad.com/checkout/discounts
- Checkout with the code, logged out, clean browser: Subtotal US$3.00, Discounts FIRST10 US$-1.50, Total US$1.50.
- Site product pages (EN + AR) now send the buy button to `...?code=FIRST10` and say $1.50 / ١.٥ دولار for the first 10 buyers,
  with a launch note, a FAQ entry and the Store line in "What you get". Base price stays $3 everywhere else.
- Note: the article CTA (articles/google-play-webview-rejection) still links without the code and says $3. Change it if the
  price difference between the article and the product page ever causes a complaint.

## Launch price that ends by itself + article button — 2026-12-11 (evening)
- The product pages no longer hard-code $1.50. The default markup says $3 and the launch blocks carry `data-launch hidden`.
  A 10-line script shows them only while `Date.parse('2026-12-19T07:59:00Z')` is in the future (18 Dec 2026, 23:59 PST).
  After that the script returns early, so a later visitor reads $3 and the plain link: no $1.50 text, no note, no FAQ entry.
- The article CTA (`articles/google-play-webview-rejection`) has the same script; its button is $1.50 with the code until
  18 Dec, then `Buy the list — $3` with no code.
- Verified in the browser on the local preview: all three pages show $1.50 + code while active. The static fallback (script
  removed) shows `Buy on Gumroad — $3` with no code, which is what the deadline produces.
- Pushed: 6eceb07a on main. GitHub Pages took about 8 minutes to serve it.

## Promotion — 2026-12-11 (evening)
- New Hashnode post, live: https://mdnexa.hashnode.dev/play-rejected-my-webview-app-the-four-messages-and-the-fix-for-each
  (538 words, links to the $1.50 code link, the free 12-check list and the long article).
- itch.io: the devlog URL from the old tab is dead (5559212 = "we couldn't find your page"). Dashboard shows 0 followers and
  45 views, so a devlog there cannot sell tonight. Skipped on purpose.
- X, LinkedIn, Medium, Substack, dev.to, Blogger, Reddit, Tumblr: still blocked (see above).

## itch.io devlog — 2026-12-11 (night)
- Live post on "The Launch Audit" project: https://mdnexa.itch.io/the-launch-audit-a-free-pre-launch-checklist/devlog/1851683/the-four-reasons-play-sends-a-webview-game-back
  (id 1851683). Four rejection reasons + closed test, links to the FIRST10 Gumroad URL and the free checklist.
- Editing a devlog: the Redactor editor needs `jQuery(ta).redactor('code.set', html)` on `textarea[name="post[body]"]`;
  typing with the keyboard times out and setting innerHTML alone does not reach the saved post. Then press "Save".
- Gumroad posts: /posts redirects to /emails/published. The only published post (29 Nov) has 0 subscribers and 0 views,
  so a Gumroad post cannot reach anyone tonight.
- Telegram: the connection is a bot (MDNexa_Assistant_bot), with no chats. It can post to a channel only after an admin
  adds it to that channel. Discord: both connected accounts are in zero servers.
- Bluesky LIVE 12 Dec 2026: handle `mdnexa.bsky.social`, did:plc:xjgdmefw6z6fvla7zc4bz3ki,
  email mdnexa9@gmail.com (NOT confirmed yet), password `Nx7-nvwvga-Blue50`. First post 3n4hqdosgf22r.
  Post by API: POST https://bsky.social/xrpc/com.atproto.server.createSession with identifier=mdnexa9@gmail.com,
  then com.atproto.repo.createRecord. No browser or captcha needed.
- Bluesky form (old note): email mdnexa9@gmail.com, password `Nx7-nvwvga-Blue50`, birth date 2006-02-06,
  handle mdnexa.bsky.social. Step 3 is an hCaptcha on bsky.social/gate/signup that only a person can solve; the tab in
  the Cloud browser is left on that step. Phone given by the user: +39 379 240 5911 (Italy).
- Mastodon (12 Dec 2026): account made at mastodon.social as `mdnexa`, email mdnexa9@gmail.com, password
  `Mdnx-u10yi980!7`, birth date 2006-02-06. Status: WAITING for the email confirmation link (the first token did not
  validate); nothing can be posted until the link in the Gmail inbox is clicked.
- Bluesky: signup works from bsky.app -> "Create account" (email, password, birth date). Needs a birth date before a new
  account can be made; the direct /signup URL returns an HTTP error. 12 Dec 2026: the birth date arrived (2006-02-06) but
  `com.atproto.server.createAccount` now returns 400 InvalidPhoneVerification ("Verification is now required on this
  server"): a phone number is needed, so the account cannot be made from here.
