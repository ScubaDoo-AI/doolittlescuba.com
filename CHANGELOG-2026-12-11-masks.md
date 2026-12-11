# 11 Dec 2026: masks and balaclavas, coming soon

Eric, 11 Dec 08:00: "Add these masks and balaclavas to the shop and website as coming soon."

## Site
- **/masks/** (new): the sea characters. 13 mesh face masks (DS-MASK-01, 02, 04 to 11, 13 to 15) and 6 balaclavas
  (DS-BAL-01, 02, 04, 06, 07, 11; no eye-joke characters, Eric 10 Dec). Every card says "Coming soon".
  `tools/masks_page.py` + `tools/masks.json` (set `"live": true` and the handle per piece when its sample passes, re-run).
- Images: `img/masks/ds-mask-NN-front-back(.webp, -t.webp)` and `ds-bal-NN-...`: the front panel beside the back
  panel, cut from the print files on a navy card. The balaclava preview shows the open eye slot.
- Menu: Shop > Caps & layers > Masks (`tools/site_nav.py`). Home deck: Masks tile after Caps
  (`tools/home_collections.py`). Search index: 19 entries (`tools/search_extra.py`). Sitemap: /masks/.
- Planned prices on the page: mesh mask $29, balaclava $18. Not confirmed by Eric.

## Shop
- 19 products created active with `hold:coming-soon`, so the theme shows "Coming soon" in place of the buy buttons.
  See SHOPIFY notes in the Design & Production project doc for IDs.

## Open
- Samples: order #2131133400076255234 (6 mesh masks, 3 balaclavas) placed 10 Dec.
- Balaclavas 10 and 14 are not built (art failed). Balaclava drafts 05, 08, 15 exist in PrintKK but are left out.
- The shop products are not linked to PrintKK yet; link or republish from PrintKK before release.

## 11 Dec, later: repaired art for five masks
Eric 08:58: "yes plus blind pirate, remove older versions." The listing previews for DS-MASK-09, 10, 13, 14 and 15
(`img/masks/ds-mask-NN-front-back.webp` and `-t.webp`) are rebuilt from the repaired print boards: side smears and
studio backdrop gone, Cyclops mark now navy, Old Man mark moved onto the shirt. Same file names, so the old images are
replaced; `tools/bust.py` restamped the references.
