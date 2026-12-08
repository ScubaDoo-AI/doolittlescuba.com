# 7 Dec 2026 — organic cap & tee pairs

Eric: "Shirt and cap organic pairs should also be included on tabs on opening page."

- The shop now has 28 organic pairs beside the 28 regular ones (56 in the Pairs collection).
- Home page pairs tile: "56 pairs · from $72"; text and caption now say regular or organic, $72 the pair, $77 in organic cotton. Same change in `tools/home_collections.py` so a rebuild keeps it.
- Not done here: the Light / Dark / Organic porthole markers on this site's decks (they are on the shop's deck cards).

## 8 Dec 2026 — porthole series markers on the decks

Eric approved the markers and asked for them on this site too.

- `js/deck.js`: `ser(it)` adds the markers at the top of each card's tab. Sun = Light, moon = Dark, leaf = Organic.
  - Named lines: `plates`, `certifiedish`, `offworld`, `rg-light` = sun; `dark`, `certifiedish-dark`, `offworld-dark`, `rg-dark` = moon.
  - Surface Interval, 1N73LL1G3NC3 and the organic tees: moon when the shirt colour is dark, otherwise sun.
  - Organic lines (`org-*`) also get the leaf; organic caps and beanie get the leaf only.
  - Caps, jackets, stickers, towels, swim, body pillows and the home collections deck get no marker.
- `css/site.css`: marker styles appended (same artwork as the shop's `snippets/ds-deck-cards.liquid`).
- Checked locally: organic deck 28 cards = 14 sun + 14 moon + 28 leaf; Signature Light tab 14 suns; caps none.
