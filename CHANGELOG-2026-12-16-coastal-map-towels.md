# 16 Dec 2026: Coastal map beach towels (DS-CTW), coming soon

Eric, 16 Dec 13:05: "Create these in printful for the 60" towels" / "Add to shopify and shop and website" / "Not printify: printful and yes I want you to replace the print files in all 56 Printful towel templates with these final versions and refresh the Shopify mockups".

## Site
- **/towels/#coastal-map-towels** (new section, between Dive & Seek and Beach blanket towels): 28 coasts (NC, SC, GA, FL, AL), each card flips Satellite / Night Lights, prices $49 (30 x 60 in) · $59 (36 x 72 in), "Coming soon". Hero button "Coastal map towels".
- Images: `img/towels/coastal/<code>-sat.webp`, `<code>-night.webp` (whole towel, 822 x 1600, from the final print files), `-t.webp` thumbnails.
- `tools/coastal_towels.json` (code, place, state, img, handle_sat, handle_night, live). Set `"live": true` when the samples pass and the hold tag comes off, then re-run `tools/towels_page.py`, `tools/search_extra.py`, `tools/catalog_map.py`, `tools/bust.py`.
- Site search: 28 entries (`data-line="coastal-map"` in `tools/search_extra.py`).
- Credits on the page: map made, compiled and edited by Eric; Copernicus Sentinel; NASA Black Marble; Census TIGER/Line.

## Shop
- 112 products: 56 at 36 x 72 in ($59, Printful-published 14 Dec) + 56 new at 30 x 60 in ($49, title "<place> <look> Beach Towel (30 x 60 in)", handle `<36x72 handle>-30x60`, SKU `DS-CTW-<CODE>-<LOOK>-BT30`, created through the Admin API and linked in Printful to Beach Towel 259 / 8874).
- All ACTIVE with `hold:coming-soon` + `coming-soon`, Online Store only, tags `size:36x72` / `size:30x60`, `line:coastal-maps`, `series:ds-ctw`.
- Print files: the final v6 files (water blended, natural land colour, night assist light) on all 56 36x72 towels; 30x60 files are the same art scaled to 4800 x 9300.
- Work branch `ctw-final` (tools/ctw_final.py Printful, tools/ctw_shop.py Shopify, plan + logs in ctw-final/).
