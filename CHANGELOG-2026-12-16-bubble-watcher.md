# 16 Dec 2026: Bubble Watcher, any colour and any design (shop and site)

Eric: "Bubble watcher Series; make them any color and design in the shop and website", then "On Bubble watcher shirt
instead of the logo (moved to back) Use the Tagline" and, from the proof, the real tagline (no joke version).

## The design change
- **Chest:** the 4B "Do A Little Scuba" tagline (3 in wide) over the slogan, in place of the DS mark.
- **Back:** the joke, then the DS mark (2 in tall) at the foot, 0.5 in above the bottom of the print area.
- Inks by shirt colour, as approved on 4 Dec: A navy + red (12 bright colours), B white + red (Black, True Navy,
  Graphite), C white + navy (Red). The tagline's navy parts take the main ink, its red parts the accent.

## Files
- `tools/bubble_watcher.json`: the 18 designs (N01–N18), the 16 colours with their schemes and SKU codes, price $45 / $48 (matches the other Surface Interval name shirts).
  Kept apart from `tools/aquatic_designs.json` so the twelve tools that read that file are untouched.
- `tools/aquatic_print.py`: ink schemes, the tagline head on the chest, the mark at the foot of the back;
  `bw <dir>` renders all 54 sample-name masters; `order N17 <dir> --name Sam --name2 Alex --colour red`.
- `tools/aquatic_order.py`, `tools/custom_order.py`: SKU `DS-ACBW-<colour code>-<size>` (the same on all 18 listings) plus
  the product handle → the design, the colour's Comfort Colors 1717 variant and its ink scheme; names from
  "Name on the shirt", or "Non-diver" + "Diver" (N17, N18).
- `tools/bubble_watcher.py`: mockups (`img/aquatic/bw/`, on the store wallpaper), the Shopify product inputs, the 18
  cards on `/surface-interval/`, and `custom/bw-variants.json` (design → colour → size → variant id).
- `shopify-theme/blocks/aquatic-personalize.liquid`: mode `personalize:watcher` (Non-diver / Diver). Not yet on the live theme.

## Shop (done 16 Dec through the Admin API)
- 18 products, ACTIVE with `coming-soon` + `hold:coming-soon` (no Add to cart), template `personalized`,
  Colour (16) x Size (6) = 96 variants each, $45 S-XL / $48 2XL-3XL, category T-Shirts, published to Online Store
  and the headless channel. Six pictures each: Chalky Mint, True Navy and Red, back and front.
- Product ids: N01 10548331184314 (the others were duplicated from it; `tag:'ac:bubble-watcher'` finds all 18).
- N17 and N18 carry `personalize:watcher`; their name fields appear once the block below is on the live theme.

## Site
- `/surface-interval/`: a Bubble Watcher tab with the 18 shirts (Chalky Mint shown, "any of 16 colours"), Coming soon.
- `/custom/`: the deck cards and the builder mockup show the tagline on the chest and the mark on the back.
  The builder can add Bubble Watcher to the cart through its own listings (`bwOn()` in `js/ds-custom.js`), held behind
  `BW_LIVE=false` until the samples pass; until then it stays "send the request".
- `js/deck.js`: the line, its price ($45) and its specs.

## Still to do
- ~~The print-quality tagline~~ done 16 Dec: `tools/assets/DS_tagline_4B_flat_navy-red.png`, 3000 px, rendered from `Store\Branding\DS Mark\Tagline 4B Vector\DS_tagline_4B_flat_navy-red.svg`.
  The 54 sample masters were re-rendered from it; the shop and site mockups still use the screen copy (no visible difference at that size).
- Live theme: the `personalize:watcher` labels.
- `custom/bw-variants.json` (`tools/bubble_watcher.py variants`) before `BW_LIVE=true`.
- Samples, one per scheme; then remove `hold:coming-soon` / `coming-soon` and set `BW_LIVE=true`.

## Matched to the existing series (later the same day)
- Price lowered to $45 S-XL / $48 2XL-3XL on all 18 listings (1,728 variants), the site copy, `js/deck.js` and `tools/bubble_watcher.json`, to match the other Surface Interval name shirts.
- All 18 descriptions rewritten to the series format: the front line, "On the back", "From Surface Interval · Bubble Watcher", Personalized, the Front/Back/Shirt list, and the mockup note.
- `custom/bw-variants.json`: design → colour → size → Shopify variant id, used by the site builder's cart route.
- Still to do: Printful-style front/back/side mockups on the navy wallpaper plus the watermarked preview sheet, to replace the flat-lay pictures.

## Shop pictures matched to the series (16 Dec, later)
- `tools/bw_mockups.py`: one Printful mockup task per design and colour (1717, size M, sample-name masters at the full print area), front / back / right-sleeve side at 2000 px. Run on the `bw-mockups` branch (workflow `bw-mockups.yml`, push-triggered there only); 54 tasks, 0 failed.
- The mockups are put on the store navy DS wallpaper with `tools/dark_bg.place`, plus a watermarked preview sheet per design (chest lockup + back on Chalky Mint, `aquatic_render.preview` layout).
- Each of the 18 listings now has 10 photos: Chalky Mint front, back, side, the preview, then True Navy and Red front, back, side. The six flat-lays were unlinked. Alt text follows the series ("Surface Interval · Bubble Watcher — <design> in <colour>, front: …").
- `/surface-interval/` cards use the same CDN images (front, sleeve, back, art preview), as the other Surface Interval cards do.
- Images and the raw Printful renders are kept on the `bw-mockups` branch (`bw-mockups/hd/`, `bw-mockups/raw/`).
