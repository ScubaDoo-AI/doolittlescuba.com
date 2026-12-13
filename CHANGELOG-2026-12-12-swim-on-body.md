# 12 Dec 2026: on-body photos on the Printful swim pieces (shop + /swim/)

Eric, 11 Dec: on-body mockups for every swimsuit that lacked them, from the providers' own mockups, with a new rule:
people may be shown, faces may not. 12 Dec: "All approved add to all standard stock and site products applicable."

## Shop (Shopify)
- 205 listings got Printful's own model photos, cropped below the chin, set on the store navy wallpaper
  (tools/dark_bg.py look), 2000 x 2000 JPG. 41 each of one-piece, high-waisted bikini, string bikini, swim trunks
  (front, back, side) and bandeau bikini (front, back: Printful has no side view). 612 images.
- Order on each listing: worn front first, then the flat front and back mockups as before, then the worn back and side.
  Alt text: "<title>, worn (on body), <view>".
- Board shorts (41): Printful has no model photo for this product, so they keep the flat mockups.
- Job: tools/onbody_add.py + .github/workflows/onbody-add.yml on the onbody-assets branch (images in onbody/ there; the job
  runs when onbody/MODE changes; report in onbody-report/). Safe to re-run: a listing that already has an "on body"
  image is skipped.
- Printful styles used: one-piece Women's 2, high-waisted Women's, string Women's, bandeau Women's, trunks Men's.

## Site
- /swim/: tools/swim.json img now has wf / wb (worn front / back) for those five pieces; tools/swim_page.py shows the
  worn pair on the card when there is one (Front / Back toggle unchanged), alt text "worn, front". Board shorts stay flat.
  Same treatment as the PrintKK Coming soon pieces, so every swimsuit is presented the same way.

## 13 Dec 2026: flat mockups back on the site cards
Eric: "These images should be added in addition to the other product images." The shop listings already kept their flat
front and back (on-body photos were added around them). On /swim/ the cards for the five pieces had swapped the flats
for the worn photos; they now carry all four: Worn (default, matches the shop's first image), Worn back, Front, Back.
js/deck.js: the lightbox caption names the view picked (from the button label).
