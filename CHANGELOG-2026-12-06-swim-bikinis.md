# 6 Dec 2026 · Bikinis on /swim/ and one presentation for every swimsuit (Eric: "All bathing suits should be presented in the same manner for all swimsuits") — LIVE

Done from the Design & Production project. Site only: the shop theme was not touched.

## /swim/
- Each of the 41 pairs now shows six cards: her print as a one-piece, high-waisted bikini, string bikini and bandeau bikini, then his swim trunks and board shorts (246 pieces). Same card for all six: navy mockup, Front / Back flip, opens large, links to its shop product.
- `tools/swim.json`: each pair's `p` gains `hw`, `st`, `bd` (handle, front and back image). The one-piece `right` and `left` image names are removed; the page never used them.
- `tools/swim_page.py`: KINDS has the three bikinis ($59–63, $49–59, $55–65); copy and the specs section ("The six pieces") updated from Printful's own product details.
- Home deck tile and `js/designs.json` (search, +123 bikini pieces) rebuilt. `js/counts.json`: swim 246, shop total 1015.

## Shopify (for reference)
- The 123 bikini products went Active and were published to the same eight sales channels as the rest of the swim line.
- Every swim product now carries exactly two images, front and back, on navy. The one-pieces' right and left views (82 images) were detached from their products; the files are still in Shopify Files.
