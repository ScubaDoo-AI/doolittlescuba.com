# 20 Dec 2026: maze woven blankets on the site (live)

Eric, 19 Dec: "Then move all to active for sale" (the 8 maze woven blankets, Gooten). 20 Dec: "Next 5" (add them to
the site).

## Site
- /blankets-pillows/: new **Maze blankets** block after the twelve house designs, before the map blankets (jump row
  entry "Maze blankets"). Eight cards, DS-MAZE-01 to 08: Classic, Honeycomb, Delta, Diamond, Orbit, Deep Dive,
  Brickwork, Rooms. Each card has the Woven / Artwork switch, "In the shop" link and the size picker (Add to cart).
- `tools/woven_mazes.json` (code, name, handle, cart stem `H-<handle>`, prices, blurb, image stem, `live`).
  `tools/woven_page.py` gains `maze_card()` / `mazes_block()`; the page description mentions the mazes.
- Images `img/woven/mazes/ds-maze-NN-woven|-art(.webp, -t.webp)`: the 50 x 60 in print file on the navy card; the
  woven one at 12 threads per inch, snapped to the file's own yarn colours (2 colours, 4 for Honeycomb).
- `tools/search_extra.py`: maze cards indexed as "Woven · Maze blanket" with their product (8 entries).
- `js/catalog.json`: the 8 products added by `tools/catalog_map.py` (stems `H-<handle>`, 3 sizes each).
- Daily-refresh tools run as the workflow does (`site_counts.py`, `home_collections.py`, `site_nav.py`, `bust.py`):
  shop total now 1257. Side fix from `site_nav.py`: the swim page's menu marked Stickers as the current page.

## Shop (done 19 Dec, for reference)
- All 8 ACTIVE on Online Store, Headless and Shopify Catalog; $64.99 / $84.99 / $119.99; delivery profile
  "Gooten: Woven blankets and pillows"; tags `design:ds-maze-01` to `08` (renumbered 19 Dec: Deep Dive 06,
  Brickwork 07, Rooms 08). They sit in the woven-home collection through the `woven-home` tag.
