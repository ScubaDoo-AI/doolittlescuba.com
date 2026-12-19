# 19 Dec 2026: Coastal map beach towels (DS-CTW) on sale

Eric, 19 Dec 12:42: "Coastal map beach blankets should go live"

## Shop
- Printful checked first: all 112 Shopify variants are synced in Printful (store 18960047), none ignored. 56 on Beach Towel 259 variant 22610 (36 x 72) with `DS-CTW-<CODE>-<LOOK>-final_PF-beach-towel-36x72in_150dpi.jpg`, 56 on variant 8874 (30 x 60) with the `-30x60in` file.
- All 112 were already ACTIVE: `hold:coming-soon` and `coming-soon` removed, published to Online Store, Headless, Facebook & Instagram, TikTok and Google & YouTube. No errors on the 224 writes; re-read: no hold tag left, 5 channels each.
- Descriptions had no "Coming soon" text; unchanged. Prices $49 (30 x 60) / $59 (36 x 72), shipping profile "Printful: Pants, Weekender Bag (#PF-FRG43)", unchanged.
- There is no Coastal map collection in Shopify (none was made on 16 Dec).
- No physical sample of a coastal towel has been checked; Eric's call to go live. The Printful 36 x 72 and 30 x 60 blanks are the ones the Dive & Seek and Signature towels use.

## Site
- `tools/coastal_towels.json`: `"live": true` on all 28. `tools/towels_page.py`: each live card now links both looks in both sizes ("Satellite: 30×60 · 36×72 →", "Night Lights: 30×60 · 36×72 →"; the 30 x 60 product is the 36 x 72 handle + `-30x60`, all 112 handles checked against Shopify). Two CSS lines let those links wrap under the price, in the page's light text colour (first push used a dark grey that was hard to read on navy; fixed in the next commit).
- Intro now reads "28 coasts." with no coming-soon clause. search_extra, site_nav, bust re-run; catalog map job dispatched.
- Checked live: product pages for both sizes show Add to cart and no "coming soon"; /towels/ has 56 size-link rows (28 cards x 2 looks).
