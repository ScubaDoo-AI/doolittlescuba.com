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

## 10:39 · Two rows: Apparel / Goods / Off topic, then that group's lines (Eric: "Is there a better way? Maybe apparel with a drop down, next goods with a drop down then off topic") — LIVE
Eric chose **Two rows, no dropdown** over dropdown menus: tapping a heading shows its lines right below, on phones too.

- **Shop decks** (`sections/ds-deck.liquid`):
  - Group blocks no longer draw a divider label. They become buttons in a new top row (`.dsd-groups`, `.dsd-g`, pill buttons with the active one in red).
  - Every tab carries `data-g`, and only the chosen group's tabs show (`.g-off`).
  - Collection pages open on the group of their line, e.g. /collections/towels → GOODS.
  - On the home deck, tapping a group also opens its first line.
  - Order: APPAREL (Pairs … Rash guards, Custom) · GOODS (Towels, Blankets & pillows, Stickers) · OFF TOPIC (1N73LL1G3NC3, Off-World Hunt Club).
  - Template block order is now g_app … t_custom, g_goods, t_wh, t_wv, t_st, g_off, t_n73, t_ow.
  - Sub-chips (e.g. Water Hazard / House Colors) stay as the third row.
- **Product-page tabs** (`sections/ds-series-tabs.liquid`): the same group row above the tabs, opened on the product's own group.
- **Push and preview:**
  - Pushed with Actions → Theme push: ds-deck.liquid 26034 → 28408, ds-series-tabs 7797 → 9505; the templates were unchanged in size.
  - Previewed in theme_bash at desktop and mobile on /collections/towels and the home page. For this preview the preview copy was patched with awk fragments, not by pasting whole files.
- **doolittlescuba.com home collections deck:**
  - Tiles are tagged by group (`data-line` apparel / goods / offtopic), and the deck's own line bar is switched on: Apparel 9 · Goods 3 · Off topic 2.
  - `tools/home_collections.py` now has GROUPS / GROUP_OF and rewrites the DS.deck config; tile order follows Apparel, Goods, Off topic.
  - `css/site.css`: on phones the bar gets 30 px below it, so the card label no longer covers it. Checked at 1280 / 390 / 360.

## 10:49 · Water Hazard and House Colors under Hand Towels (Eric, marked-up screenshot of /collections/towels) — LIVE
- **Towels chip row:** All · Hand Towels · Beach Blanket Towels.
- **Hand Towels, Water Hazard and House Colors pages:** these keep **Hand Towels** lit and add a second chip row below, marked with a red line: All hand towels · Water Hazard · House Colors.
- **How it works:** new `ds_sub_parent` map (water-hazard / house-colors → hand-towels) and a `hand-towels:` entry in `ds_children`. The second row (`.dsd-subs2`) is drawn for the chip's own parts. The same mechanism works for any future line with parts.
- **Preview:** checked in theme_bash on /collections/water-hazard, desktop and mobile.
- **Live write:** Actions → Theme push, `sections/ds-deck.liquid` only.
