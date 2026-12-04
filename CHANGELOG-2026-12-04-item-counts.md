# 4 Dec 2026 · Item counts on every button, total next to Shop (Eric 11:56–11:59) — LIVE

Eric: "Can we list the number of items (x) next to each button and a total number of items carried next to shop?" … "Bundles excluded" … "Bundles are just combined items already inventoried by sub buttons".

## Counting rule
- **Bundles add nothing.** The 28 cap & tee pairs (tag `pair`) and the 12 Blanket + 2 Pillows sets (tag `woven-set`) are left out, because their items are already counted in their lines.
  - The pairs also sit in Caps & beanies, so Caps is counted without them.
  - The sets sit in Blankets & pillows, so it is counted without them.
  - Bundle-only tabs and chips (Cap & tee pairs, Blanket & Pillow Sets) show no number.
- **Group numbers count each product once.** Adding up the lines would double-count, because organic and the series overlap: the lines sum to well over the store total. So the groups are now real Shopify collections, published to Online Store and Headless:
  - **Apparel** (`apparel`, 494890188986): smart, any of the tags signature-series, certified-ish, aquatic-comic, cap, organic-line, jacket, series:rg-sig, series-custom, personalized, home-port; tags pair and woven-set excluded.
  - **Goods** (`goods`, 494890221754): smart, any of the tags towel, beach-towel, woven-home, sticker; tags pair and woven-set excluded.
  - **Off topic** (`off-topic`, 494890254522): made of the 1N73LL1G3NC3 and Off-World Hunt Club collections.
- **Totals on 4 Dec:**
  - Shop 765: all published products, less bundles.
  - Apparel 545 · Goods 120 · Off topic 96. The groups overlap a little (e.g. Off-World organic is in Apparel's Organic tab and in Off topic), so they don't sum to 765.
  - Some products are in no group yet, e.g. the visor.

## Shop (theme, Actions → Theme push)
- **`snippets/ds-count.liquid`:** draws "(N)" for a collection, using the storefront's own count with the bundle rule above.
- **Where it shows:**
  - `sections/ds-deck.liquid`: the group buttons, the line tabs, the chips and the second chip row.
  - `sections/ds-series-tabs.liquid`: the group buttons and line tabs on product pages.
- **Phones:** under 480 px the group buttons tighten so Apparel / Goods / Off topic stay on one line.
- **`snippets/ds-shop-count.liquid`:** rendered from `view-transition-opt-in.liquid`. It adds "(765)" after "Shop" in the desktop menu and the phone drawer, from collections.all less pairs and sets. The theme's own header files are untouched.
- **Previewed** with theme_bash (uncommitted) on /collections/water-hazard and /collections/towels, desktop and mobile.

## doolittlescuba.com
- **`tools/site_counts.py`:**
  - Reads the Headless storefront with the public token, as catalog_map does, and writes `js/counts.json`: total, apparel, goods, offtopic, plus per-line counts. Bundles are left out.
  - The daily catalog-map workflow now runs it, then home_collections, site_nav and bust. `js/counts.json` is committed with the catalog.
- **Shop menu:** "Shop (765)" on all 31 pages (`tools/site_nav.py`, `.nav-n` in css/nav.css).
  - Phone spacing is tightened so the menu stays on one line from 360 to 480 px.
- **Home deck bar:** Apparel 545 · Goods 120 · Off topic 96.
  - `js/deck.js` takes `cfg.counts` when given; otherwise it still counts tiles.
