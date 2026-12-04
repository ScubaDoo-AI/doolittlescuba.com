# 3 Dec 2026 · /towels/: House Colors and the Snot Rag (website handoff "towels-page-house-colors")

Shopify work was already done (collection `house-colors`, 12 products; Snot Rag `snot-rag-hand-towel` in Water Hazard). Website steps:

1. **House Colors section** on /towels/ (`#house-colors`), after the Water Hazard sets. Twelve cards built exactly like the Water Hazard cards:
   - mockup that opens large on tap
   - name, code and one line
   - $28 price
   - "In the shop →" link to `shop.doolittlescuba.com/products/<handle>`
   - Towel / Artwork switch
   Codes: TWL-02 Breton Stripe, TWL-06 Diver Down, TWL-09 Tartan, TWL-11 Life Ring, TWL-12 Compass Rose, TWL-13 Bubbles, TWL-14 Waves, TWL-15 Checker Border, TWL-21 Stamp, TWL-22 Racing Stripes, TWL-24 Argyle, WHF1 Diver Down Classic.
   Section button "Shop the set" → `shop.doolittlescuba.com/collections/house-colors`. Water Hazard got its own "Shop the Water Hazard set" button.
2. **Snot Rag (WHF3)** added to Water Hazard as "The flag towel", after set two (SKU 9420913_44137).
3. **Images:**
   - Mockups: the Shopify product images (image 1, front on navy), sized by Shopify (`&width=1400`; thumbnails `&width=480&height=700&crop=center`).
   - Artwork: `img/towels/<slug>-art.webp` (1008 × 1470) and `-art-t.webp` (480 × 700), downscaled from `DS-TWL_Brand_Golf_Towel_Print_Files.zip`.
   - Image 2 (the white back) is not used, matching the Water Hazard cards.
4. **Data kept for rebuilds:**
   - `tools/towels_page.py`: HOUSE list, MOCK, the WHF3 row, the section and copy. Copy says "sublimated" and "made to order", never "screen printed".
   - `tools/search_extra.py`: House Colors results read "House Colors hand towel" and match the codes. The descriptions snapshot was refreshed (797 products).
   - `js/designs.json`: 25 towel results.
   - `js/catalog.json`: towels 25/25 linked.
   - `js/deck.js` needed no change: search links to `/towels/#d-<slug>` already find the `t-<slug>` cards.
5. **Page copy:**
   - Hero: 25 hand towels, with buttons for Water Hazard and House Colors.
   - Title, description and og tags now name both lines.
6. **Banner** (`tools/status_flag.py`, all 30 pages):
   - New id `2026-12-03-house-colors`, so visitors who dismissed the last one see it again.
   - It adds: "New beside Water Hazard: House Colors, twelve hand towels in navy, white and red." The samples sentence still names only items that passed.
7. **Busting:** `tools/bust.py` ran; home-deck images were unchanged (checked).

Checked headless at 390 and 1280 px:
- 12 House Colors cards and 13 Water Hazard cards
- no page errors or failed requests
- the Artwork switch and the lightbox work

## 20:54 · House Colors added to the decks and menus (Eric: "Add them")
- **doolittlescuba.com:**
  - Home collections deck: a House Colors tile after Hand towels. It is the Breton Stripe mockup and opens `/towels/#house-colors`.
  - Shop menu → By gear: "House Colors" after Hand towels, on all 30 pages.
  - Tools: `tools/home_collections.py` (ORDER, NEW) and `tools/site_nav.py` (GEAR).
- **Shop theme:**
  - Home deck and collection-page deck: a House Colors tab (`t_hc`, collection `house-colors`) after Hand towels.
  - Product-page series tabs (`sections/ds-series-tabs.liquid`): House Colors after Hand towels, and listed first in the priority, so House Colors products light that tab.
  - Repo: `shopify-theme/patches/templates/*.json`, `sections/ds-series-tabs.liquid`.
- **How it was written:**
  - Actions → Theme push wrote `templates/index.json`, `templates/collection.json` and `sections/ds-series-tabs.liquid` to the live theme. That is the live copy.
  - A theme_bash copy was also saved as **theme commit 29f0d11**, but **do not publish it**.
    - Shopify refused to publish it (20:5x) because seven files changed on Shopify since that copy was loaded: `assets/ds-name-rules.json`, `blocks/aquatic-personalize.liquid`, `sections/ds-deck.liquid`, `sections/footer-group.json`, `snippets/ds-deck-cards.liquid`, `snippets/view-transition-opt-in.liquid`, `templates/index.json`.
    - Publishing it would overwrite today's name rules and the other pushed work with older copies.
  - **Correction to the morning's lesson:**
    - theme_screenshot renders the theme_bash copy, which can be older than the theme's files. It is not the storefront.
    - The "storefront kept serving the old deck" reading came from that screenshot.
    - Actions → Theme push writes the theme's real files.
    - Not seen on the storefront itself: it is behind its password, and the editor preview could not be viewed in the browser pane.

## 4 Dec 09:39 · Design thumbnails on the House Colors tabs (Eric: "Add design thumbnails to their tabs to match blankets") — LIVE
- On every deck, each House Colors hand towel card's spine has a square sample of its own towel at the top: the centre of its front mockup, the same crop as the Water Hazard towels. The rest of the spine stays as it was.
- White towels (tag `colour:white`, i.e. Checker Border) get a navy spine under the sample. The name on these spines is light, so on a white spine it disappeared.
- Changes are in `snippets/ds-deck-cards.liquid`:
  - the Water Hazard spine condition now also matches `house-colors`
  - a new `sbg` variable holds the spine colour
- Pushed with Actions → Theme push in two runs (21077 → 21227 → 21459 chars).
- Previewed with theme_bash, uncommitted, at desktop and mobile on /collections/house-colors: all 12 show their sample.

## 4 Dec 09:54 · House Colors moved under Hand towels (Eric: "House Colors hand towels should be under the towels tab") — LIVE
- **New Shopify collection:** **Hand Towels** (`hand-towels`, id 494886715578).
  - Its source is the two sub-collections, Water Hazard + House Colors, so it fills itself: 25 towels.
  - Sorted by date created. It has its own description and SEO.
  - Published to the same two channels as House Colors.
- **Shop decks** (home and collection pages):
  - The Hand towels tab (`t_wh`) now shows the Hand Towels collection.
  - The separate House Colors tab (`t_hc`) is removed.
  - The Hand towels tab has chips: All · Water Hazard · House Colors. Pages: `/collections/hand-towels`, and `/collections/water-hazard` and `/collections/house-colors` each light Hand towels with their own chip.
  - Code: `ds_parent_map` / `ds_children` in `sections/ds-deck.liquid`.
- **Product-page series tabs** (`sections/ds-series-tabs.liquid`):
  - The tab list goes Hand towels (`hand-towels`) and then Beach towels. House Colors is no longer its own tab.
  - A towel lights Hand towels, with a back chip "← Water Hazard" or "← House Colors".
- **Shop main menu:** "Hand towels" (By gear) now links to `/collections/hand-towels`, not `/collections/water-hazard`. No other menu item changed.
- **doolittlescuba.com:**
  - The House Colors tile is off the home deck, and the House Colors link is out of the Shop menu.
  - The Hand towels tile now reads "Water Hazard · House Colors", and its views are Dive Boat Bingo, Breton Stripe and Diver Down.
  - `/towels/` keeps both sections.
  - Code: `tools/home_collections.py` (REPLACE / DROP) and `tools/site_nav.py`.
- **Tooling:** `tools/theme_push.py` patches can now `set_blocks` and `remove_blocks`.
- **How it went live:**
  - Previewed with theme_bash (uncommitted) on `/collections/house-colors` (desktop) and `/collections/hand-towels` (mobile, 25 designs).
  - Then written by Actions → Theme push: index.json 15969 → 15784, collection.json 10688 → 10503, ds-deck.liquid 25897 → 25985, ds-series-tabs.liquid 7835 → 7820.
