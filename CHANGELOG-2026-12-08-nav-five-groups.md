# 8 Dec 2026 · Shop menu by product type (Eric: "Yes to both", then "yes" to mirroring it here)

Source: the Design & Production handoff "store navigation and grouping" (8 Dec), steps 1 and 2.

## doolittlescuba.com
- **Shop menu, every page with a header (34 pages):** four columns in place of By collection · Apparel gear · Goods.
  - **Tees:** All tees (shop), Signature Series, Certified-ish, Surface Interval, then an **Off topic** sub-heading with 1N73LL1G3NC3 and Off-World Hunt Club.
  - **Caps & layers:** Caps & beanies, Jackets, Cap & tee pairs (shop).
  - **Swim:** His & hers sets, Bikinis (shop), Rash guards.
  - **Boat & home:** Towels, Blankets & pillows (shop), Body pillows, Stickers.
  - Organic and Everything left the menu. `/organic/` is still on the home deck.
- **Top link "Custom" is now "Make it yours"** (same page, `/custom/`). The phone header was already two lines; it still is.
- On the shop the four groups are top-level items. Here they stay under **Shop (N)** so the header keeps five links and the item count.
- `tools/site_nav.py`: TEES / CAPS / SWIM / HOME lists replace COLLECTIONS / GEAR / GOODS; a `(None, label, '')` entry draws a sub-heading.
- `css/nav.css`: `.dd-four` (four columns, panel anchored to the menu's right edge so it stays on screen; two columns on phones) and `.dd-h2` (sub-heading).
- Checked at 1280, 1024, 390 and 360: panel inside the viewport at each; page width unchanged from before.
- `tools/bust.py` run.

## Shop (Shopify admin, no theme file changed)
- Main menu rebuilt to Tees · Caps & layers · Swim · Boat & home · Make it yours · Dive sites · Our story.
- New collections `tees`, `bikinis`, `calendars` (calendars unpublished: its 4 products are Draft).
- `tees` holds the 184 regular tees: product type T-shirt, with organic editions and custom tees left out (tags `organic-line`, `series-custom`, `personalized`, `home-port`). With all 457 in it the deck showed 3 cards, because the deck hides those editions and only reads the first 250 products.
- `eco` collection retired (same 242 products as `organic`); `/collections/eco` redirects to `/collections/organic`.
- Not in any menu yet: Body pillows (shop collection unpublished, products Draft), Calendars, Luggage covers.

## Left open
- The shop header no longer shows the item count: `snippets/ds-shop-count.liquid` looks for a menu item titled "Shop".
- `sections/ds-discover.liquid` and `snippets/ds-deck-cards.liquid` still mention the `eco` handle (harmless).
