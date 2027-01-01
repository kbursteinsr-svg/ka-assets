# Pinterest auto-posting: state and tools

Rebuilt Dec 3 2026, after the Higgsfield sandbox lost `~/pins` (sandbox workspaces expire, so state can't live only in the sandbox).

**Source of truth: GitHub `kbursteinsr-svg/ka-assets`, folder `pinterest/`** (public repo, so the sandbox can `curl` these files from raw.githubusercontent.com, and commits here never trigger a Netlify or Cloudflare deploy).

| File | What |
|---|---|
| `queue.json` | Every pin: id, account (`qj` / `fhf` / `bir`), kind (image/video), status (queued/posted), posted_at, pin_id, board_id, title, description, alt_text, link, image_url (hosted), plus design/source fields |
| `render.js` | One renderer for both accounts (Playwright, 1000x1500). Templates: `qj-photo`, `qj-list`, `qj-chart`, `qj-vs`, `fhf-product` |
| `qj/q_batch*.json`, `fhf/fhf_batch*.json` | Design inputs for each batch (copy, photo path, layout) |
| `README.md` | This file |

The Higgsfield sandbox `~/pins` is scratch space only. If it is missing, restore it (below). Never treat a missing sandbox folder as a lost queue.

## Accounts (Zapier app PinterestCLIAPI, Pinterest API v5)

**The Q Journal** @theqjournal, connection_id `02f35e70-c947-869b-b392-cdd9d2cd03f4`, site https://www.theqsalonsrq.com
- Men's Haircuts 2026 `226235649970704481`
- Fade vs Taper Haircuts `226235649970704483`
- Haircuts for Receding Hairline & Thinning Hair `226235649970704484`
- Men's Hair Products: Pomade, Clay, Gel `226235649970704485`
- Beard Care for Men `226235649970704487`
- Men's Grooming Gift Ideas `226235649970704488`
- Men's Grooming Charts & Guides `226235649970704489`
- Brand: navy #14202e, brass #b08d57 / #d6b984, stone #e8e3db; Marcellus headlines, Hanken Grotesk body, DM Mono labels.
- Photos: `https://q-journal-media.pages.dev/editorial/<name>.jpg` (the old q-journal-media.netlify.app host is dead and 404s; rewrite any queued URL on it to pages.dev). Never use `assets/susy.jpg` (an AI portrait, not Susy) and never publish the salon's street address.
- Salon page (booking is back, Dec 10): `https://www.theqsalonsrq.com/mens-haircut-sarasota`, Squire booking `https://getsqr.co/susy-r-6`. A Q Salon reel with Susy or a "Book your cut" card may be pinned, linked to the salon page with the utm tags, at most one pin a week. Known names: beard-combing-closeup, grooming-shelf-morning, soft-wolf-cut-street, curly-hair-low-taper, barbershop-interior, grooming-gifts-wrapped, textured-crop-rooftop, styling-products-counter, hair-system-workbench, low-taper-barber-chair, choosing-a-haircut-mirror, beard-oil-and-balm, clipper-guards-flat-lay, humid-morning-clay, receding-hairline-textured-crop, high-skin-fade-profile, pomade-hands-combed-back.

**Florida Home Finds** @floridahomefinds, connection_id `02a28ade-9698-8e28-bbd2-e18a321491ca`
- Florida Humidity & Mold Prevention `517773357099381388`
- Hurricane Season Home Prep `517773357099381389`
- Kitchen Upgrades on a Budget `517773357099381390`
- Bathroom Upgrade Ideas `517773357099381391`
- Florida Outdoor Living & Lighting `517773357099381392`
- Guest Room & Home Office Finds `517773357099381393`
- Brand: green #1E3A2F, cream #F5EFE4, amber #D9922E; Gelasio + DM Sans.

**Build It Right FL**: not connected yet (onboarding steps are in the scheduled task prompt). When onboarded, add its connection_id and board ids here.

## Restore the sandbox (when `~/pins` is missing)

```bash
mkdir -p ~/pins/qj ~/pins/fhf && cd ~/pins
R=https://raw.githubusercontent.com/kbursteinsr-svg/ka-assets/main/pinterest
for f in render.js queue.json README.md; do curl -sf -o $f $R/$f; done
npm i --silent @fontsource/marcellus @fontsource/hanken-grotesk @fontsource/dm-mono @fontsource/gelasio @fontsource/dm-sans
```
Then fetch whichever batch file you need (`$R/qj/q_batch2.json` etc.). Photos are re-downloaded from their source URLs.

Sandbox Playwright gotcha: run `export NODE_PATH=$(npm root -g)` first, or render.js can't find playwright (Dec 10).

Also: `require('playwright')` in ~/node_modules is newer than the installed browser. `render.js` already points `executablePath` at `/ms-playwright/chromium_headless_shell-1243/...`; if that folder changes, run `ls /ms-playwright` and update it.

## Make new pins

1. Add items to a new batch file (`qj/q_batchN.json` or `fhf/fhf_batchN.json`) with `photo` paths relative to the batch file (put photos in `qj/img/` or `fhf/img/`).
2. `node render.js qj/q_batchN.json out/qj [id1,id2]` renders PNGs. Convert to JPG (`convert x.png -quality 88 x.jpg`).
3. Look at a contact sheet before using any pin (`montage ... -geometry 300x450+6+6`, keep it under 512 KB for image_paths).
4. Host: `media_upload` (files[] up to 20), then in ONE sandbox command PUT each file with
   `-H 'Content-Type: image/jpeg' -H 'If-None-Match: *' --data-binary @file '<upload_url>'` (the URL signs if-none-match), then `media_confirm`. Use the cloudfront `url` as image_url.
5. Add rows to `queue.json` as `queued` and commit the batch file + queue.json to ka-assets.

## Post a pin

POST `https://api.pinterest.com/v5/pins` with execute_zapier_write_action, action `_zap_raw_request`, params `{fail_on_errors:"false", method:"POST", url, headers:{"Content-Type":"application/json"}, body:<JSON string>}` and the account's connection_id. Body: board_id, title (<100 chars), description, alt_text, link, media_source `{source_type:"image_url", url}`. 201 = posted; save `id` as pin_id in queue.json right away.

Reads (GET) go through execute_zapier_read_action with the same action. `GET /v5/pins?page_size=100` lists an account's pins (useful to rebuild history).

## Video pins

Videos must be under 1 MB (ffmpeg: scale to 720 wide, `-crf 30 -preset veryfast`, trim if needed).
1. Upload with `code_action_pinterestcliapi__upload_video_media` (account's connection_id); it returns a media_id.
2. GET `https://api.pinterest.com/v5/media/<media_id>` until `status` is `succeeded`.
3. POST /v5/pins with `media_source {source_type:"video_id", media_id:"<id>", cover_image_url:"<hosted jpg>"}`.
At most one video pin per account per day. Q Journal reels only (`ka-assets/qsalon/reels/*qj-*`), never ones with a stylist, booking card or prices.

## Links

- Q Journal: `https://www.theqsalonsrq.com/<slug>?utm_source=pinterest&utm_medium=social&utm_campaign=pins`
- Florida Home Finds (Awin): `https://www.awin1.com/cread.php?awinmid=<mid>&awinaffid=3035783&ued=<urlencoded product url>&clickref=fhf-pin-<slug>`
  - mids: Argendon 126513, AlorAir 104549, King Koil 115216, Sunaofe 122512, Lumary 98239 (Awin, joined Nov 29; preferred over the CJ link `https://www.jdoqocy.com/click-101212166-15882302`), Rara RTA 115106, Cozeware 123618.
  - Check from the sandbox that each link lands on the product (`curl -sL -o /dev/null -w '%{url_effective}'`). Use `www.lumarysmart.com` in ued.
- Shopify stores expose `https://<store>/products/<handle>.json` (price, images, availability): works for lumarysmart.com, argendon.com, kingkoilairbeds.com. sunaofe.com .json returned non-JSON on Dec 3; rarartacabinets.com is not Shopify (WordPress) and cozeware.com redirects; open their product pages instead.

## Season calendar (pin 6 to 10 weeks ahead)

| Window to start pinning | Topic | Accounts |
|---|---|---|
| Mid Oct to mid Dec | Holiday gifts, guest rooms, holiday lighting | QJ gift guide; FHF guest room, outdoor lighting |
| Early Jan to Feb 10 | Valentine's gifts, date-night haircuts | QJ |
| Late Jan to Mar | New-year refresh, kitchen and bath upgrades | FHF kitchen, bathroom |
| Mid Mar to May | Summer haircuts, humidity-proof styling | QJ |
| Early Apr to Jun 1 | Hurricane season prep (season starts Jun 1) | FHF hurricane, humidity |
| Mid Apr to mid Jun | Father's Day gifts (3rd Sunday of June) | QJ gift guide; FHF home office |
| Jun to Sep | Mold and humidity, lanai and outdoor living | FHF |
| Late Jul to Sep | Back to school/work haircuts | QJ |
| Mid Oct onward | Holiday gifts again | both |

## Rules

No health claims; hair-loss topics say to talk to a dermatologist. FHF descriptions start with "#ad", say "I may earn a commission if you buy through this link.", show only a price seen on the merchant page that day with the date, and never claim the product was tested or owned. Never post to Facebook, Instagram or TikTok from this workflow; never delete pins or boards.

## Log

- 2026-12-03: rebuilt. History recovered from the API (QJ 5 pins Nov 28 to 30, FHF 4 pins Nov 29 to 30). Batch q_batch2 (12 QJ designs) and fhf_batch3 (7 Lumary/Argendon products) rendered and hosted; posted 3 QJ + 2 FHF.
- 2026-12-03 (evening run): today's 5 pins were already posted by the rebuild run, so nothing posted. FHF queue was at 5; queued 1 Rara RTA kitchen cabinet pin (fhf_batch4). No Build It Right connection yet.
- 2026-12-04: posted 3 QJ + 2 FHF. FHF refill: fhf_batch5 (3 AlorAir dehumidifiers, product data from the WooCommerce Store API `https://www.alorair.com/wp-json/wc/store/v1/products?search=dehumidifier`, mid 104549, Awin links checked). The Shopify stores (lumarysmart, argendon, kingkoilairbeds, sunaofe) answered the sandbox with a "Verifying your connection" 403 today, so their .json endpoints did not work.
- 2026-12-05: posted 3 QJ + 2 FHF. Refill: q_batch3 (5 designs: perm photo + perm types list, pomade by hair type, what women notice, hair system bases) and first video pin queued (qj-video-gift-guide, from reel 2026-11-28_qj-gift-guide, hosted mp4 + cover; not yet uploaded to Pinterest). fhf_batch6: King Koil Luxury Air Mattress (guest room, from $99.95) and Argendon Sandidry Pro 35C ($399.99); Shopify .json worked again for kingkoilairbeds and argendon today, both Awin links land on the product. Other qj reels: 12-01 best-pomade, 12-05 fade-upkeep (12-08, 12-12 are future-dated, wait).
- 2026-12-06: posted 3 QJ (321-a, humid-a, receding-list) + 2 FHF (Lumary caged fan, Rara Brixton sage). FHF refill: fhf_batch7 (Sunaofe Atlas ergonomic chair, from $349.99, Guest Room & Home Office board); sunaofe.com `/products.json` worked from the sandbox today with a browser User-Agent; Awin mid 122512 lands on the product. QJ at 6 queued (incl. the gift-guide video), no refill needed. No Build It Right connection yet.
- 2026-12-07 (Monday): posted 3 QJ (perm-a, pomade-list, gift-guide VIDEO, the first video pin: upload_video_media then GET /v5/media until succeeded, about a minute) + 2 FHF (King Koil Luxury, Argendon Pro 35C). **AlorAir held:** the Awin deep link (mid 104549) now 302s to krisanthonybuilds.com (the publisher default) instead of alorair.com, so the AlorAir programme looks inactive; its 3 queued pins are `status: held`. Re-check the link before un-holding. Weekly analytics: `GET /v5/user_account/analytics/top_pins?start_date&end_date&sort_by=OUTBOUND_CLICK&metric_types=...` works (one call per account); Nov 30 to Dec 6 had 0 outbound clicks and only single-digit impressions, so nothing to favor yet. Refill: q_batch4 (3 designs for the new article curly-haircuts-for-men, published Dec 7), fhf_batch8 (Sunaofe CTS300 monitor arm, Lumary canless recessed lights, Lumary wall sconces, Rara 18 in. trash cabinet). Lumary, Sunaofe and Argendon started blocking the sandbox mid-run (non-JSON / bot check), so FHF ended at 5 queued. The Rara product image only downloads from www.rarartacabinets.com/wp-content (the exactdn CDN returns HTML).
- 2026-12-10: the scheduled run found `~/pins` missing and wrongly reported the queue as lost (the task prompt predates this README). Kris said to carry on, so it was restored from here. Pinterest showed nothing was posted Dec 8 or Dec 9 (live pins matched queue.json exactly). Posted 3 QJ (perm-list, girls-list, toupee-list) + 2 FHF (Sunaofe Atlas, Lumary canless; swapped the Sunaofe CTS300 for Lumary so one board did not get two Sunaofe pins and Kitchen got a pin). **AlorAir un-held:** the Awin link (mid 104549) lands on alorair.com product pages again and prices are unchanged ($359.75, $454.47, $1,199), so the 3 pins are queued with descriptions dated Dec 10. Refill q_batch5: 6 designs for the articles with only 2 pins (fade-a, fade-list, pomade-a, beard-a, receding-a, faceshape-a). Queue: QJ 9, FHF 6. Videos not refilled today: qj reels 12-01 best-pomade, 12-05 fade-upkeep and 12-08 attractive-haircuts are still unpinned.
- 2026-12-11: posted 3 QJ (curly-a, fade-a, pomade-a) + 2 FHF (AlorAir MP35, HD35PS; Awin link now lands on alorair.com). Refill fhf_batch9: Lumary 4 in. gimbal light (kitchen), Lumary low profile ceiling fan (guest room). No Build It Right connection yet.
- 2026-12-12: posted 3 QJ (curly-list, fade-list, beard-a) + 2 FHF (AlorAir WHD 100, Sunaofe CTS300). Refill: 3 QJ video pins queued (reels 12-01 best-pomade, 12-05 fade-upkeep, 12-08 attractive-haircuts; shrunk files + covers in `qj/video/`, hosted mp4 + cover; post at most one a day). fhf_batch10: AlorAir GF600A air mover (Hurricane board, $66.50) and CleanShield HEPA 550 air scrubber ($347.90), from the WooCommerce Store API, Awin links checked. Lumary .json blocked the sandbox again and King Koil/Sunaofe were rate limited. Skipped the Rara honey wheat vanities: their only images are line drawings or a white vanity. Queue: QJ 6 (3 video), FHF 6. No Build It Right connection yet.
- 2026-12-21 (Monday): **no pins went out Dec 13 to 20** (live pins match queue.json; no run committed anything). Posted 3 QJ (curly-ask, receding-a, faceshape-a) + 2 FHF (Lumary sconces, Rara trash cabinet). Analytics Dec 7 to 20 (top_pins): only clicks were QJ legacy fade-vs-taper (2 clicks, 442 impr.) and legacy receding hairline (1 click, 109 impr.); FHF 0 clicks, single-digit impressions. Refill: q_batch6 (3 designs for the new article how-to-trim-beard), 3 QJ video pins from reels 12-12 321-rule, 12-15 mens-perm, 12-19 hair-systems (no prices; shrunk + covers in `qj/video/`), fhf_batch11 (Lumary USB-C outlet for Kitchen, 6-pack landscape spotlights for Outdoor, night-ring can light for Bathroom; Lumary products.json and Awin links worked from the sandbox). **fhf-lumary-gimbal4 held:** products.json shows that variant unavailable. Queue: QJ 9 (6 video, max 1/day, so image designs run out first), FHF 6. No Build It Right connection yet.
- 2026-12-22: posted 2 QJ (trim-a, best-pomade VIDEO) + 2 FHF (Lumary low profile fan, AlorAir GF600A). Only 2 QJ today: the 3 queued QJ images were all how-to-trim-beard (one article per day) and videos are capped at one a day. FHF refill fhf_batch12: AlorAir Storm LGR Extreme (Hurricane board, $674.29) and VentirMax 300S crawl space fan (Humidity board, $65.24), WooCommerce Store API, Awin links land on the product. Lumary .json blocked the sandbox again (gimbal4 stays held). Queue: QJ 7 (2 image, 5 video; next run should refill QJ image designs for other articles), FHF 6. No Build It Right connection yet.
- 2026-12-23: posted 3 QJ (trim-list, fade-upkeep VIDEO, girls-date from today's refill). Florida Home Finds is now Kris Anthony Builds (AI skills), so FHF pins are no longer posted or refilled; its queued rows are left as they are. Refill q_batch7: 7 QJ designs for articles with fewer pins (girls-date, girls-trend chart, pomade vs clay, styling how-to, perm aftercare, toupee tape vs adhesive, how to ask for a 3-2-1). Sitemap had no new articles. Queue: QJ 11 (7 image, 4 video). No Build It Right connection yet.
- 2026-12-24: posted 3 QJ (trim-lines, styling-vs, attractive-haircuts VIDEO; video took about 2.5 min to process). QJ queue at 8 (5 image, 3 video), so no refill. No Build It Right connection yet.
- 2026-12-25: posted 3 QJ (video 321-rule, girls-trend, styling-howto). Refill: q_batch8 (beard-howto checklist, gift-valentine photo pin for the Valentine's window, receding-vs), rendered and hosted from the Higgsfield sandbox because this workspace can't reach theqsalonsrq.com or the editorial host (article text read from ka-assets qsalon-live dist). No new articles or Q Journal reels since Dec 21. Queue: QJ 8 (2 video). No Build It Right connection yet.
- 2026-12-26: posted 3 QJ (toupee-vs, 321-ask, mens-perm VIDEO; video processed in about a minute). Skipped perm-care today because the perm video used the same article. Refill q_batch9: 3 "vs" designs for the articles with the fewest pins (curly do/don't, beard trim do/don't, round vs long face), rendered and hosted from the Higgsfield sandbox. No new articles or Q Journal reels. Queue: QJ 8 (1 video). No Build It Right connection yet.
- 2026-12-27: posted 3 QJ (perm-care, beard-howto, hair-systems VIDEO; video took about 5 min to process). Refill q_batch10: pomade water vs oil, Valentine's gifts by type (list), how to apply pomade. No new articles or Q Journal reels (qs-the-shampoo is a Q Salon reel, not pinned). Queue: QJ 8 (0 video). No Build It Right connection yet.
- 2026-12-31: posted 3 QJ (gift-valentine, receding-vs, curly-vs). **No run committed anything Dec 28 to 30**, so no pins went out those days. Refill q_batch11: perm readiness checklist, hair system look-real list, who the 3-2-1 suits (rendered and hosted from the Higgsfield sandbox), plus one video pin qs-video-low-mid-high (the salon's low/mid/high fade explainer added to qsalon-live Dec 28; ends on a Show Susy / Book card, no prices, so it links to the salon page and counts as this week's salon pin). No new Journal articles (the Dec 28-29 site changes added service pages only). Queue: QJ 9 (1 video). No Build It Right connection yet.
