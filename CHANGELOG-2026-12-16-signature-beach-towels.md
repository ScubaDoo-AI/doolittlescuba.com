# 16 Dec 2026: Signature Series beach towels, coming soon

Eric, 16 Dec 07:57: "Add these to the shop as coming soon and website" (the 14 painted Signature Series towels, DS-SSC-1, samples ordered 14 Dec).

## Site
- **/towels/#signature-beach-towels** (new section, between House Colors and Beach blanket towels): 14 cards, 30 x 60 in, $49, each "Coming soon", place + site guide link, Flat / Hanging flip (Printful mockups from the Shopify products). Hero button "Signature beach towels".
- `tools/signature_towels.json` (set `"live": true` per towel when its sample passes and the hold tag comes off, then re-run `tools/towels_page.py`, `tools/search_extra.py`, `tools/catalog_map.py`, `tools/bust.py`).
- Site search: 14 entries (`data-line="signature-beach"` in `tools/search_extra.py`).

## Shop
- 14 products published from Printful (Beach Towel 259, 30x60 only, vertical, linked to Printful), then: ACTIVE, `hold:coming-soon` + `coming-soon`, Online Store only, type Beach Towel, tags `beach-towel`, `series:ds-ssc`, `design:SSC-<CODE>`, `site:<site>`, `size:30x60`, `line:signature-series`, `fulfil:printful-259`.
- Price $49 is a placeholder (Printful cost $29.40, est. earnings $19.60), not confirmed by Eric.
- Navy LLCAT is titled "Hovercraft (LLCAT)": Printful's IP filter refuses "Navy" in titles.
- Stock: Printful's location (9999) cannot be edited through the API; the theme's hold tag is what hides the buy button.
