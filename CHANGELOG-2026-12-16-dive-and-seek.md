# 16 Dec 2026: Dive & Seek seek-and-find beach towels, coming soon

Eric, 16 Dec 08:39: "These pass put them on the shop and website as coming soon." (the 19 Dive & Seek editions OI32-OI50, after the find-list audit, Proof 2).

## Site
- **/towels/#dive-and-seek** (new section, between Signature Series beach towels and Beach blanket towels): 20 cards in three rows (Lengthwise OI31-OI41; OI31, the original, uses its Printful mockups, Sideways OI42-OI46, Photo editions OI47-OI50), 36 x 72 in, $59, each "Coming soon", Towel / Close-up flip. Hero button "Dive & Seek".
- Images: `img/towels/seek/<code>.webp` (whole towel), `<code>-detail.webp` (close-up), `-t.webp` thumbnails; `.jpg` copies are the Shopify product images.
- `tools/seek_towels.json` (set `"live": true` per towel when its sample passes and the hold tag comes off, then re-run `tools/towels_page.py`, `tools/search_extra.py`, `tools/catalog_map.py`, `tools/bust.py`).
- Site search: 19 entries (`data-line="dive-seek"` in `tools/search_extra.py`).
- The answer keys are not published anywhere.

## Shop
- 19 products created through the Admin API: ACTIVE, `hold:coming-soon` + `coming-soon`, Online Store only, type Beach Towel, category Beach Towels, tags `beach-towel`, `seek-and-find`, `series:ds-oi`, `design:OI<nn>`, `size:36x72`, `orient:portrait|landscape`, `cat:boat-home`, `type:beach-towel`, `line:dive-and-seek`, `fulfil:printful-259`. Smart collection "Dive & Seek" (tag `seek-and-find`).
- Not linked to Printful yet: the print files are in Print Packages; publish from Printful (Beach Towel 259, 36x72, variant 22610) when samples are ordered.
- $59 matches OI31 Dive & Seek; not confirmed by Eric.

## Update 09:11: OI31 brought into line
Eric: "All Dive and Seek towels should be in the same statuses." The original Dive & Seek towel (OI31, Shopify 10527144575162, Printful-linked) went from DRAFT to ACTIVE with `hold:coming-soon` + `coming-soon`, Online Store only, tags `line:dive-and-seek`, `size:36x72`, `orient:portrait` added and `line:illusion-towels` removed. It is now the first card ("The Original") in the Lengthwise row.

## 16 Dec, v3 uniform branding (Eric: "Add DS Mark, move word banks at the bottom to the tops, Add Identical Footer to all"; footer revised "Remove Dive and Seek from Footer Add tag-line design enlarge footer slightly don't over lap dive flags"; "Yes this passes")
- All 20 towel images (oi31–oi50: main, close-up, thumbnails, Shopify .jpg) replaced with the v3 art: word bank across the top,
  uniform 1.65 in footer inside the dive-flag border (DS mark + DOOLITTLE SCUBA wordmark · 4B "Do A Little Scuba" tagline · DOOLITTLESCUBA.COM), corner roundel removed.
- OI31 now shows its art like the other 19 instead of the Printful mockups.
