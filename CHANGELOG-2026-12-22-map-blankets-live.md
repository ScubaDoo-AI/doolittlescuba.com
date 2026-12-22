# 22 Dec 2026: pirate map woven blankets, on sale

Eric, 22 Dec: "All pirate woven maps should be live" (DS-PMAP-01 Barracuda Cay, DS-PMAP-02 Fogbound Isle).

## Shop
- `hold:coming-soon` and `coming-soon` removed; both published to Headless as well as the Online Store.
- Both were on the General shipping profile ($9.64). Moved to "Gooten: Woven blankets and pillows", as the other woven goods.
- Variant weights were 0 lb; set to 1 lb each, as the 12 house blankets. One blanket now ships at $14.99 (contiguous US).
- Prices unchanged: $64.99 / $84.99 / $119.99.

## Site
- `tools/woven_maps.json`: `"live": true` and a cart `stem` for both. `woven_page.py`: a live map card carries `data-buy`,
  so it gets the size picker. `search_extra.py`: the map entries link to their products.
- Re-run: catalog_map, site_counts, home_collections, search_extra, site_nav, bust. Shop total 1330.

## Six maps
- Eric, 22 Dec: "These are truly 6 different treasure maps one per size per design". The page showed the 50 x 60 in map for
  every size. It now has six cards, one per map, each with its own picture, price and Add to cart locked to that size.
- Still two shop listings with three sizes each; their photos already differ by size. A line saying so was added to both descriptions.

## Open
- No sample has been recorded as passed for either map.
- The 8 maze blankets still have 0 lb weights, so several in one order ship at the one-item rate.
- A later save in Gooten's store tab can overwrite Shopify's tags and weights: re-check after any Gooten edit.
