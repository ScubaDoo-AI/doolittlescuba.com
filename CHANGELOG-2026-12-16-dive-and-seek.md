# 16 Dec 2026: Dive & Seek seek-and-find beach towels, coming soon

Eric, 16 Dec 08:39: "These pass put them on the shop and website as coming soon." (the 19 Dive & Seek editions OI32-OI50, after the find-list audit, Proof 2).

## Site
- **/towels/#dive-and-seek** (new section, between Signature Series beach towels and Beach blanket towels): 19 cards in three rows (Lengthwise OI32-OI41, Sideways OI42-OI46, Photo editions OI47-OI50), 36 x 72 in, $59, each "Coming soon", Towel / Close-up flip. Hero button "Dive & Seek".
- Images: `img/towels/seek/<code>.webp` (whole towel), `<code>-detail.webp` (close-up), `-t.webp` thumbnails; `.jpg` copies are the Shopify product images.
- `tools/seek_towels.json` (set `"live": true` per towel when its sample passes and the hold tag comes off, then re-run `tools/towels_page.py`, `tools/search_extra.py`, `tools/catalog_map.py`, `tools/bust.py`).
- Site search: 19 entries (`data-line="dive-seek"` in `tools/search_extra.py`).
- The answer keys are not published anywhere.

## Shop
- 19 products created through the Admin API: ACTIVE, `hold:coming-soon` + `coming-soon`, Online Store only, type Beach Towel, category Beach Towels, tags `beach-towel`, `seek-and-find`, `series:ds-oi`, `design:OI<nn>`, `size:36x72`, `orient:portrait|landscape`, `cat:boat-home`, `type:beach-towel`, `line:dive-and-seek`, `fulfil:printful-259`. Smart collection "Dive & Seek" (tag `seek-and-find`).
- Not linked to Printful yet: the print files are in Print Packages; publish from Printful (Beach Towel 259, 36x72, variant 22610) when samples are ordered.
- $59 matches OI31 Dive & Seek; not confirmed by Eric.
