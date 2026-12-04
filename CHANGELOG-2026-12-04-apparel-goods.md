# 4 Dec 2026 · Apparel and goods (Eric 10:25: "Maybe bigger yet apparel and goods") — LIVE

Eric chose **Two groups in one bar**: the same tab bar, with headed groups.

## Shop (theme, Actions → Theme push)
- **Home and collection-page decks:**
  - Order: **APPAREL** · Cap & tee pairs · Signature Series · Certified-ish · Surface Interval · Caps & beanies · Organic · Jackets · Rash guards · Custom · OFF TOPIC · 1N73LL1G3NC3 · Off-World Hunt Club · **GOODS** · Towels · Blankets & pillows · Stickers.
  - New group blocks `g_app` and `g_goods`, written in the patches under `set_blocks`. Custom moved up into Apparel.
- **Product-page series tabs** (`sections/ds-series-tabs.liquid`): same order and the same three headings (`*` entries).
- **Push sizes:** index.json 15590 → 15874, collection.json 10309 → 10593, ds-series-tabs 7779 → 7797.
- **Preview:** checked with theme_bash (uncommitted) on /collections/towels and /collections/signature-series.
- **Shop main menu → Shop:**
  - Three columns: **By collection** (unchanged), **Apparel gear** (renamed from "By gear": Rash guards, Caps & beanies, Cap & tee pairs, Jackets) and **Goods** (new: Towels, Blankets & pillows, Stickers).
  - The Goods heading links to /collections/towels.

## doolittlescuba.com
- **Home collections deck:** the same order, apparel first (… Rash guards, Custom, 1N73, Off-World), then Towels, Blankets & pillows, Stickers.
  - The site deck has no group labels; it only follows the order.
- **Shop menu:** three columns, By collection · Apparel gear · Goods, on all 31 pages.
  - `tools/site_nav.py` now has a GOODS list.
  - `css/nav.css` has new `.dd-three` rules: on desktop the panel is anchored right of Shop so it stays on screen (checked at 1280 / 1024 / 390). On phones it uses two columns, with Goods below.
- **bust.py:** ran it. nav.css now has a version hash.
