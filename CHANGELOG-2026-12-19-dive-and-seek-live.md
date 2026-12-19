# 19 Dec 2026: Dive & Seek beach towels pass proofing, on sale

Eric, 19 Dec 11:44: "Dive and seek Beach blanket passes proofing add to active"

## Shop
- Printful checked first: all 20 Shopify variants are synced in Printful (store 18960047), Beach Towel 259 variant 22610 (36 x 72), each with its v3 print file (`DS-OI_OI<nn>_v3_PF-259-22610_5700x11100.pdf`), none ignored.
- All 20 Dive & Seek towels (OI31-OI50): `hold:coming-soon` and `coming-soon` removed (they were already ACTIVE), published to Online Store, Headless, Facebook & Instagram, TikTok and Google & YouTube. No errors on any of the 40 writes; each now shows 5 channels.
- Descriptions: the closing line "Coming soon: samples are being checked before this towel goes on sale." removed from 19 product descriptions (OI32-OI50; OI31 never had it), and " Coming soon." from the end of their search descriptions. Re-read after the write: all 19 match the intended text; no "coming soon" left on any of the 20.
- Collection "Dive & Seek" (`dive-and-seek`, 495775056058) published to Online Store and Headless.
- $59, shipping profile "Printful: Pants, Weekender Bag (#PF-FRG43)", unchanged.

## Site
- `tools/seek_towels.json`: `"live": true` on all 20; `towels_page.py`, `search_extra.py`, `site_nav.py`, `bust.py` re-run.
- /towels/#dive-and-seek: the 20 cards say "In the shop →" instead of "Coming soon"; the intro reads "20 scenes, $59 each". The catalog map job was dispatched to refresh the site cart (run on 1bbd72db, success). Checked live: the product and collection pages return 200, and the 20 towel cards on /towels/ link "In the shop".
