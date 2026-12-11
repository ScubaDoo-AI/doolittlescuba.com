# 11 Dec 2026: pirate map woven blankets, Coming soon

Eric, 11 Dec 11:01: "Add to shop and site as coming soon" (the two pirate map woven blankets, DS-PMAP-01 and 02).

## Site
- /blankets-pillows/: new **Map blankets** block after the twelve house designs (jump row entry "Map blankets"):
  Barracuda Cay (tropical) and Fogbound Isle (cold water). Blanket only, three sizes, from $64.99. Each card has the
  Woven / Artwork switch, says "Coming soon", and has no cart picker and no shop link.
- `tools/woven_maps.json` (code, name, handle, prices, blurb, image stem, `live`). Set `"live": true` per blanket when
  its sample passes, then run `tools/woven_page.py`, `tools/site_nav.py`, `tools/search_extra.py`, `tools/bust.py`.
- Images `img/woven/maps/ds-pmap-NN-woven(.webp, -t.webp)` and `-art`: the 50 x 60 in print file on a navy card; the
  woven one is the 12-threads-per-inch weave simulation of the same file.
- Search index: 2 new entries.
- Side effect of the rebuild: the page's shop-status strip now matches the other pages (the 9 Dec "open-woven" text).
  The old copy on this page still listed the woven line as being sampled.

## Shop
- Both products (made in Gooten the same morning, hidden) are now on the Online Store channel with `coming-soon` and
  `hold:coming-soon`. Product pages show the Coming soon button; the product feed reports them not available.
- IDs 10529202176186 (barracuda-cay-pirate-map-woven-blanket) and 10529221345466 (fogbound-isle-pirate-map-woven-blanket).
- Not on Headless, so the site's item counts do not include them yet.

## Open
- The two tags were added in Shopify. Gooten's store tab has its own Tags field and a later save there can overwrite
  Shopify's tags, which would drop the hold. Add the two tags in Gooten as well, or re-check after any Gooten edit.
- No sample ordered yet.
- The 8 maze woven blankets are still hidden in the shop and not on the site.
