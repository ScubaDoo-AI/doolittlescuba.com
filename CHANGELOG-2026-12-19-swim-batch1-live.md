# 19 Dec 2026: swim pattern clean-up, batch 1 live (Printful, Shopify photos, site)

Eric 17:02 "Approved" (batch 1), 17:03 "Update images from printful, printkk, Shopify, the shop and the website".

## Printful (print files)
- 26 products, 262 variants, 0 failures (Actions "Printful swim swap", plan tools/data/swim_swaps.json): Moray, Gator,
  Shark Teeth, Lionfish, Spanish Dancer, Turtle Shell (seven turtle species), Reef Squid (pearlescent squid) trunks and
  board shorts; Cleaner Shrimp, Moon Jelly, The Letter one-piece, high-waisted, string and bandeau bikinis.
- Files: Shopify-hosted PDFs `<name>_clean.pdf` (72 dpi layout). Read back: every placement the clean file, status ok.
- Four bikini bottom fronts had been rescaled in Printful's editor (PNG names); the clean files go back to the package
  scale, matching the other panels of the same bikini. The DS mark sits where it was.

## Shopify (photos)
- 106 photos replaced in place (same media, same position, same alt): 52 flats (front, back) and 54 on-body (front,
  back, side; bandeau front, back). New Printful mockups from the clean art (tools/swim_mockups.py, Actions "Swim
  mockups"; art copies `<name>_mk.jpg`), on-body cropped below the chin with the same box per model as 12 Dec, all on
  the navy DS wallpaper (tools/dark_bg.py look).
- The flats are now Printful's straight-on flat views: the angled 3/4 views the listings were made with are no longer
  offered by the mockup generator.
- Originals backed up: Store\Proofs_\Pattern audit 2026-12-19\Shop image backup before batch 1 (part 1, part 2).zip.

## Site
- tools/swim.json: new image versions (90 URLs); /swim/ rebuilt; js/designs.json; cache bust.
