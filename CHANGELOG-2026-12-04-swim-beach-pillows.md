# 4 Dec 2026 · His & hers swim, beach blanket towels and body pillows on the site (Eric 21:20: "Add these and beach blankets and body pillows to DoolittleScuba.com") — LIVE

Done from the Design & Production project. Site only: the shop theme (deck tabs, shop Main menu) was not touched.

## New page: /swim/ (His & Hers Swim)
- 41 pairs, three cards each: her one-piece, his swim trunks, his board shorts (123 pieces). Each card flips Front / Back, opens large, and links to its shop product.
- A row of pair chips at the top jumps to a pair (`#pair-NN`).
- Built by `tools/swim_page.py` from `tools/swim.json` (pair names, handles, Shopify image file names, trim). Images are the Shopify mockups on the navy background.
- Shopify: all 123 went Active at 21:12 (collection `his-and-hers-swim`, tag `series:swim-pairs`, pairs share `set:NN`). Prices $49–53 / $68–78 / $72–82.
- Copy: "printed to order". **5 Dec, Eric's rule for all site copy:** credit these as "made, compiled and edited by Eric"; always avoid or sidestep any AI or computer-generated imagery reference. Still never "drawn by hand" for this line. The /swim/ and /body-pillows/ notes were reworded to match.

## New page: /body-pillows/
- 22 pillows in two groups: The animals (17) and Scenes and gear (5). One picture each, the front above the back; tap to open large.
- All 22 are Shopify drafts, so every card says "Coming soon" and has no shop link; the "Shop the body pillows" button appears once any is live.
- Built by `tools/body_pillows_page.py` from `tools/body_pillows.json`. To put one on sale: set its `"live": true` and re-run. $79, insert included (from the product copy).

## /towels/: Beach blanket towels section
- New section `#beach-blanket-towels` with 17 cards (13 Active with shop links, 4 drafts marked "Coming soon"; the 3 archived designs are left out). Cards flip Flat / Hanging.
- A third hero button jumps to it. The old "Want something bigger?" note is replaced by the section.
- `tools/towels_page.py` reads `tools/beach_blankets.json`.
- These cards have no `data-sku`, so `tools/catalog_map.py` lists them as "without a product": they link to the shop instead of the site cart.

## Menus, home deck, search
- Shop menu: **His & hers swim** under Apparel gear (after Rash guards), **Body pillows** under Goods (after Blankets & pillows). `tools/site_nav.py`.
- Home collections deck: new tiles **His & hers swim** (Apparel, after Rash guards) and **Body pillows** (Goods). `tools/home_collections.py` (ORDER, GROUP_OF, NEW, REPLACE).
- Search (`js/designs.json`): +123 swim pieces, +22 body pillows, +17 beach blanket towels. `tools/search_extra.py`.
- `tools/status_flag.py`, `tools/wide_screen.py`: the two new pages are in PAGES. `sitemap.xml`: /swim/, /body-pillows/.
- `tools/site_counts.py`: LINES now has `his-and-hers-swim` and `body-pillows`. Shop total is 892.

## Not done / to follow
- The shop's **Apparel** group collection does not include the swim collection, so the home deck bar still says Apparel 545 while the total is 892. Add `his-and-hers-swim` to Apparel (and `body-pillows` to Goods when they go live) in Shopify, then the daily count picks it up.
- Shop theme: no deck tab or Main menu item for swim or body pillows yet (Actions → Theme push, on Eric's go).
- Body pillow search results carry status "available" like every other extra item, though the pillows are still Coming soon.
- Checked in headless Chromium at 1280 and iPhone 13: no console errors, no sideways scroll.
