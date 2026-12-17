# 17 Dec 2026: Certified-ish, any design on any of the 16 colours (shop, Printful, site)

Eric: "Certified-ish varied colors in sales and catalog however when purchasing allow for any of the 16 colors". Asked how
the listings should work, he chose **20 listings, all 16**: one listing per design with every colour, the 20 Certified-ish
Dark listings archived and their links redirected (this replaces the 23 Oct separate-dark-listings approach).

## Colours and inks (`tools/certifiedish_any.json`)
- The 16 Make it yours colours (4 Dec), same names, hexes and SKU codes as Bubble Watcher.
- Inks set by the colour: **light** (12 brights) black back, black + red chest logo, navy + red DS sleeve mark;
  **dark** (Black, True Navy, Graphite) white + white/red; **red** (Red) white back with the chest logo and sleeve mark in
  white + navy, so the red parts do not vanish. New files in Shopify Files:
  `CI-front-leftchest_Certified-ish_12x16in_WHITENAVY_top2in.png`, `DS_mark_PF-sleeve-right_1.00in_WHITENAVY.png`
  (the WHITE files with the red swapped for navy #102A54, pixel for pixel).
- **Lead colour** per design (the first colour on the listing, its first pictures, the site card and the catalog tile),
  chosen so the line reads varied: OWD Blossom, AOW Red, ALT Ivory, BOA Lagoon Blue, BUO Chalky Mint, CAV Graphite,
  DEE True Navy, DPV Butter, DRI Island Reef, FSH Orchid, ICE Chambray, NGT Black, NTX Neon Lemon, REB Bay,
  SAR True Navy, SRD Butter, SID Lagoon Blue, SMB Ivory, TEC Black, UWP White. A contrasting **second** colour is pictured
  too. Mustard is sold but not used as a lead or second (Eric called it dirty for this line on 25 Oct).

## Shop (done)
- The 20 "Certified-ish — <design> tee" listings keep their ids, handles and titles: Colour (16, lead first) x Size (6) =
  96 variants each, 1,920 in all, $40 S-XL / $43 2XL-3XL (unchanged), SKU `DS-<code>-T-<colour code>-<size>`.
  Tags: `colour:<lead>`, `tone:light` + `tone:dark`, `any-colour`; `coming-soon` kept.
- Copy: the colour sentence now says the shirt colour you pick; Front line corrected to the Certified Diver ~ish chest
  logo (what Printful prints; it said "plain"); Shirt line lists the 16 colours and the inks; SEO description likewise.
- Pictures: seven each, Printful mockups (`tools/ci_any_mockups.py`, 42 tasks) on the store wallpaper: lead colour back,
  front, side, the watermarked preview, then the second colour back, front, side. The old pictures were taken off the
  listings but kept in Shopify Files (the Make it yours builder still uses the hd-cert-* files).
- The 20 "Certified-ish Dark — <design> tee" listings: ARCHIVED; 20 URL redirects `/products/certified-ish-dark-*` →
  the matching listing (made through the Shopify connector; the repo app has no navigation scope).
- Not touched: the 40 organic Certified-ish tees (Stanley/Stella, own colours), the two Make it yours listings, the calendars.

## Printful
- `tools/printful_certifiedish.py any` / `any_plan()`: 20 x 16 colours x 6 sizes with the files for each ink.
  `printful_link.py --only certifiedish` now links that plan (plan() stays for custom_tee, organic and series_custom).
- Run on the `ci-any-colour` branch (push-triggered workflows; the token is a repo secret): dry run 1,920 / 1,920 matched.

## Site
- `tools/ci_any_site.py`: the 20 cards on /certified-ish/ show the lead colour and the new mockups, "any of 16 colours";
  the Certified-ish Dark cards and tab are gone; hero swatches show the 16; copy updated. Home: the line copy and the
  "dark line" link. `js/deck.js`: Certified-ish specs (chest logo, any of 16, inks by colour).
- `tools/catalog_map.py` re-run: the site cart now offers Colour and Size for these cards.

## Catalog
- Certified-ish pages rebuilt for both editions (navy and light), each design on its lead colour with the 16-colour strip:
  delivered as `Certified-ish catalog pages - Navy.pdf` / `- Light.pdf` (4 pages each) to replace that section.
