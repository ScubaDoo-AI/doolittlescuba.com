# 11 Dec 2026: three more swim pieces for her, coming soon

Eric, 11 Dec 07:53: "Add these items to the shop and website as coming soon." Prices from Eric the same morning:
ruffle one-piece $49, long sleeve two-piece $59, coverup $39.

The pieces (PrintKK, made to order, no sample seen yet): off-shoulder ruffle one-piece (19CGMB; one listing per ruffle
style Eric picked on the pick sheets, 74), long sleeve two-piece (WJMRN, 41), coverup (VCKPQ1, 42: pair 29 has a
second one in his print). 157 in all, each belonging to one of the 41 His & Hers swim pairs.

## Shop
- 157 products, ACTIVE with `hold:coming-soon` (the theme shows "Coming soon" in place of the buy buttons), on the
  Online Store channel only. Size is the only option; stock is not tracked. `tools/kk_swim_shopify.py`
  (job "PrintKK swim listings (Shopify)", dispatch only; the job cannot publish, so the products were put on the
  Online Store through the Shopify connector). List: `tools/kk_swim.json` (key, set, PrintKK design, Shopify id).
- Tags: `swim`, `his-and-hers`, `series:swim-kk`, `set:NN`, `style:ruffle-one-piece | long-sleeve-two-piece | coverup`,
  `ruffle:<style>`, `aop`, `fulfil:printkk`, `hold:coming-soon`. Metafields `doolittle.printkk_design` and
  `doolittle.printkk_product`.
- NOT `series:swim-pairs`: the pair block on the product page (`sections/ds-swim-pair.liquid`, live theme) reads the
  His & Hers Swim collection 250 products at a time and 246 are in it. Until that block is changed, the description
  carries the pairing: it opens "Part of the <pair> his-and-hers swim pair", links his trunks and board shorts, the
  other ruffle styles of the same suit, and her other pieces.
- Collections (smart, by style tag + `series:swim-kk`, Online Store): Ruffle one-pieces `swim-ruffle-one-pieces` (74),
  Long sleeve two-pieces `swim-long-sleeve-two-pieces` (41), Coverups `swim-coverups` (42). Main menu > Swim has the
  three, after One-piece swimsuits and Bikinis.
- Images: PrintKK's mockups, every model view cut just under the chin (Eric, 10 Dec: "Add all models that have no
  face showing"), white background moved to brand navy with one matte per view (`tools/kk_swim_img.py`,
  `tools/data/kk_swim_matte/`). Ruffle one-piece: flat front, flat back, then worn front, back, side, beach. Two-piece
  and coverup: worn front, worn back, two more fronts. PrintKK's size-chart picture is not used; the one-piece and the
  coverup carry the measurements in the description (PrintKK publishes none for the two-piece).

## Site
- /swim/: every pair has a "Coming soon for her" row under its six pieces (1 to 3 ruffle one-pieces, the two-piece,
  1 or 2 coverups; 157 cards). Each says "Coming soon", shows the planned price and links to the shop listing.
  Style row: Ruffle one-pieces, Long sleeve two-pieces, Coverups (`/swim/?style=rop | ls2 | cov`). Specs: a Coming
  soon block. `tools/swim_page.py`, images in `tools/kk_swim_images.json`.
- Menu: Shop > Swim gets the three styles (`tools/site_nav.py`). Search index: the 157 cards (`tools/search_extra.py`).
- Counts (Shop (N), deck tiles) are unchanged: they count the His & Hers Swim collection on the headless channel.

## Before these go on sale
- Samples of the three products (Eric orders).
- Link each Shopify product to its PrintKK design (the design code is in the metafield), or republish from PrintKK.
- Shipping profile and weights; add the other sales channels; take `hold:coming-soon` off.
- Pair block: change `ds-swim-pair.liquid` to read a pair by its own tag or collection, then these can carry
  `series:swim-pairs` and show in the block.
