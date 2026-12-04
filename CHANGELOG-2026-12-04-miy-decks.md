# 4 Dec 2026: Make it yours decks (live)

Built from the Design & Production handoff "Make it yours: colour-and-design decks" (4 Dec 2026) and the approved test
"Make It Yours Decks". Built on the branch `miy-decks`, previewed, then **merged to `main` on 4 Dec 2026 on Eric's go-ahead**:
it is live on doolittlescuba.com/custom/. The cart limits below stay until Design delivers.

## What changed
- **Decks on `/custom/`** (custom shirts), above the builder, as in the approved test: line tabs, the Surface Interval
  set row, the 16 colour dots, live names, compact cards that pile up as you scroll, a design counter, "Next set" and
  "Top". Tabs, sets and colours scroll sideways, as approved. Line order follows the site rule: Signature Series,
  Certified-ish, Surface Interval, then Off-World Hunt Club and 1N73LL1G3NC3.
- **"Customize this shirt"** on every card opens the builder on that design and colour (names carried over).
- **16 shirt colours everywhere** (Eric, 4 Dec): the builder's 35 shirt colours became the 16, under their Comfort
  Colors names, with Printful's swatches. A link to a retired colour opens on the nearest of the 16. Cap colours are untouched.
- **Inks follow the shirt colour** in the mockup: scheme A navy + red, B white + red, C (Red) white + navy; Signature
  Series and Certified-ish black on scheme A, white on B and C; the DS mark on Red is white with a navy S;
  Off-World text in the main ink with the punch word in the accent; 1N73LL1G3NC3 keeps its light / dark art.
- **Surface Interval and 1N73LL1G3NC3 are selectable in the builder** (six collections). Surface Interval shows the DS
  mark over the slogan on the left chest and the story plus tagline on the back, with name boxes on the sets that take
  names (12 characters for one name, 10 each for two; same word check as "Your line"). 1N73LL1G3NC3 prints on the front.
- **Bubble Watcher** (18 designs, three sets) is in the decks and the builder.
- The line pages' "Open Make it yours" links (`#tab=aquatic`, `#tab=n73`) now open the right line.

## Cart rule
Add to cart works only where today's order job prints what the mockup shows: **Signature Series, Certified-ish and
no-back shirts, in every colour except Red**. Request-only ("Coming soon to the cart") until Design delivers:
Surface Interval, 1N73LL1G3NC3, Off-World in the new inks, and anything on the Red shirt.

## Files
- `js/ds-decks.js` (the decks), `js/ds-custom.js` (the builder), `custom/index.html`, `custom/deck/` (172 art files
  from the test's packs), `tools/miy_decks.py` + `tools/miy_decks_designs.json` (colours, schemes, designs → page data).
- `tools/custom_tee.py`: Neon Lemon, White and Red added to the colour names (Red as a white-ink colour).
- `tools/bust.py`: versions `custom/deck/` too.

## Not done, on purpose
- `tools/aquatic_designs.json` does not have Bubble Watcher yet: that file drives product and print-file jobs, and the
  print masters do not exist. Add it when Design delivers them.
- `tools/series_custom.py --data` (the Shopify product-page colour picker) was not re-run: it reads the shirt colours
  from `/custom/`, so its list will drop to the 16 the next time it runs after this merges.
- Shopify, Printful: no change.

## Still to do
1. Design: print masters in the three schemes, the order scripts picking the scheme from the shirt colour, Shopify and
   Printful colour options, one sample per scheme. Then open the cart for the request-only cases (`requestOnly()` in
   `js/ds-custom.js`).

## Later the same day: no centre-chest prints
Eric: "Nothing I have created should go center chest other than intelligence series", "or rash guards".
- The custom shirt builder no longer offers **Centre chest**: every chest print (site block, seal, DS mark, shark mark, logo) is left chest.
- **Certified-ish on the front** (full front) is no longer offered there either; Certified-ish prints on the back. This
  replaces the 13 Nov rule that allowed it full front.
- 1N73LL1G3NC3 still prints full front. Rash guards are not built on this page, so nothing changed for them.
- An old link that asks for a centre print or a Certified-ish front opens on the left-chest site block.
- **Opens on White** (Eric, same day): the custom shirts page, deck and builder, now starts on the White shirt with the
  black print (Signature Series first). It used to start on Chambray (the old "Light blue").
- **Catalog shirt for reference** (Eric, same day): under the builder mockup, the chosen design's catalog shirt (the
  shop's HD mockups) turns over front, back, sleeve every 3 seconds; tap for the next view. It shows the light edition on
  bright shirts and the dark one on dark shirts. Bubble Watcher and "No back print" have no catalog shirt, so nothing shows.
  Data: `ref` in `decks-data`, from `tools/mockups_hd_manifest.json` (`tools/miy_decks.py`).
