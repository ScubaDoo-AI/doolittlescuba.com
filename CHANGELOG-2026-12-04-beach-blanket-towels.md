# 4 Dec 2026 · Beach towels → beach blanket towels (Eric 10:03: "Change beach towels to more reflect the softness this is more like a beach blanket towel") — LIVE

Eric chose **Rename + rewrite** (titles, collection, tabs, menus and copy). Handles and web addresses are unchanged (`/collections/beach-towels`, `/products/<name>-beach-towel`).

## Shopify
- **20 products:** each title is now "<Design> Beach Blanket Towel", e.g. "Blue Hole Beach Blanket Towel". The SEO title is "<title> | Doolittle Scuba".
- **New description:** the design line stays the same. The rest now reads:
  - "Part of the Doolittle Scuba illusion/beach towel series: a beach blanket towel, big and soft enough to stretch out on, with the art printed edge to edge."
  - "Size: 36″ × 72″ (91.4 × 182.9 cm): blanket-size, for the sand, the lawn or the boat deck"
  - "Soft, smooth polyester face over a cotton terry back (US: 52% cotton, 48% polyester; 10.6 oz/yd²)": the same material facts as before, with nothing added.
  - "Spread it out print side up like a blanket; the terry back adds absorbency"
  - "Made to order just for you"
- **Summer Lawn:** the design line no longer mentions a ball. The 4 Dec file has none, so it now reads: "sprinkler, hose and flip-flops, and a four-leaf clover hiding in it".
- **Collection:** renamed **Beach Blanket Towels**, with a new description and SEO that lead with softness and blanket size.
- **Main menu → By gear:** the item is now labelled "Beach blanket towels". No other menu item changed.
- **Status unchanged:** 19 of the 20 are still Draft, and only Hyper Maze (OI10) is Active.

## Theme (Actions → Theme push)
- **Deck tab** `t_bt`, on the home and collection decks: the label is now "Beach blanket towels". In the patches it is listed under `set_blocks`.
- **Product-page series tabs:** the label is now "Beach blanket towels".
- **`snippets/ds-deck-cards.liquid`:** on a beach blanket towel card, the spine and title show just the design name (e.g. "Hyper Maze"), and the tag line reads "Beach blanket towel".
- **Push sizes:** index.json 15784 → 15792, collection.json 10503 → 10511, ds-series-tabs 7820 → 7828, ds-deck-cards 21459 → 21753.
- **Previewed** with theme_bash (uncommitted) on `/collections/beach-towels`.

## doolittlescuba.com
- **Home deck tile:** the text is now "Beach blanket towels · 36 × 72 in, soft, $59": "Beach blanket towels, soft enough to stretch out on and printed edge to edge". It is now in `REPLACE` in `tools/home_collections.py`.
- **Shop menu:** the link now reads "Beach blanket towels", on all pages.
- **Banner:** now says "the Hyper Maze beach blanket towel".
- **/towels/:** the old note "Beach towels are in the works" is replaced, because the line now exists. The new note reads "Want something bigger? The beach blanket towels are 36 × 72 in, soft enough to stretch out on …", and links to the shop collection.
- **Rebuild:** I refreshed the search index and catalog map, and ran bust.py.

## 10:22 · Summer Lawn and Satellite City live (Eric: "Grass and city to be live")
- **OI20 Summer Lawn** (10478649999546, SKU 7853467_22610) and **OI12 Satellite City** (10478602289338, SKU 2224523_22610) were changed from Draft to **Active**.
- Both are published to the same 2 channels as Hyper Maze, at $59.
- Their Printful files are the new masters from this morning (CHANGELOG-2026-12-04-towel-files).
- **Beach blanket towels deck:** now 3 designs (Summer Lawn, Satellite City, Hyper Maze). The other 17 are still Draft.
- **Not yet done:** their photos' alt text still reads "Product mockup". Hyper Maze's photos use the same Printful views.

## 10:24 · One Towels tab (Eric: "Put these towels and the hand towels under the over arching Towels tab") — LIVE
- **New Shopify collection:** **Towels** (`towels`, id 494887469242).
  - It is built from three sub-collections: Water Hazard, House Colors and Beach Blanket Towels. It holds 28 active towels: 25 hand towels and 3 beach blanket towels.
  - Published to the same 2 channels as the other towel collections.
- **Shop decks:**
  - The tab `t_wh` is now "Towels" (collection `towels`). The separate Beach blanket towels tab (`t_bt`) is removed.
  - The Towels tab has chips: All · Hand Towels · Water Hazard · House Colors · Beach Blanket Towels.
  - The pages for Hand Towels, Water Hazard, House Colors and Beach Blanket Towels each highlight Towels, with their own chip selected.
  - Product-page series tabs now show one "Towels" tab. Back links go to the towel's own line.
  - Previewed in theme_bash at desktop and mobile. Actions → Theme push: index.json 15792 → 15590, collection.json 10511 → 10309, ds-deck.liquid 25985 → 26034, ds-series-tabs 7828 → 7779.
- **Shop main menu → By gear:** one "Towels" item (`/collections/towels`) replaces "Hand towels" and "Beach blanket towels".
- **doolittlescuba.com:**
  - Home deck: one "Towels" tile ("hand · beach blanket"). The beach-towels tile has been dropped.
  - Shop menu: one "Towels" link, to /towels/.
  - /towels/ still links to the beach blanket towels in the shop.
- **Not done:** beach blanket towel spines have no design thumbnail, unlike the hand towels.
