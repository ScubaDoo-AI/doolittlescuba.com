# Changelog — 30 Nov 2026

## Site follows the shop's deck order (Eric 06:42: "update DoolittleScuba.com to reflect the shop's operations")
The shop deck now opens on **Cap & tee pairs**, then the shirt series, then Caps & beanies, Organic, the gear, and the off-topic lines last. The site matches:

- **Home collections deck** (`#co-grid`, opens on the first tile): Cap & tee pairs · Signature Series · Certified-ish · Surface Interval · Caps & beanies · Organic · Rash guards · Off-World Hunt Club · 1N73LL1G3NC3. Two new tiles:
  - **Cap & tee pairs**: the Black Bart dark pair (square crops `img/pairs/tile-black-bart-dark{,-side,-back}{,-t}.webp` from the 2000×1200 pair mockups), "28 pairs · $69", opens the shop's Pairs collection (password page until launch).
  - **Caps & beanies**: the Black Bart dark cap (Printful mockups), opens `/caps/`.
- **Line stories under the deck**: Surface Interval moved up after Certified-ish; Off-World and 1N73LL1G3NC3 last.
- **Shop menu** (`tools/site_nav.py`, every page): By collection: Signature, Certified-ish, Surface Interval, Organic, then Off-World, 1N73LL1G3NC3. By gear: **Cap & tee pairs first**, Caps, Jackets, Rash guards, Stickers, Towels.
- New `tools/home_collections.py` (idempotent) keeps the deck order; run it after `tools/organic_site.py`, which puts the organic tile first.
- Checked in headless Chrome at 1440 and 390: deck opens on the pairs tile, no script errors.
