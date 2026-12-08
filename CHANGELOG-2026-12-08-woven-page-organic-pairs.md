# 8 Dec 2026 · Blankets & pillows page, organic pair buttons (Eric: "Can everything that is live on the shop be updated to doolittlescuba.com?")

From the shop-vs-site audit run the same day: of 1,084 live shop products, 76 were not on the site (45 woven, 28 organic pairs, 3 single items).

## New page: /blankets-pillows/
- **All 48 woven products**, grouped by the 12 designs: blanket, pillow A, pillow B and the set, in design-code order (Breton Stripe … Argyle), with a jump row at the top.
- **Each card:** the shop's woven preview, a Woven / Artwork switch where the product has its art image, the product copy's own lines, the price ("from $64.99" on blankets), a link to the product, and `data-buy` so the cart picker shows the blanket's three sizes once the cart is live.
- **Sizes and fabric** section taken from the product descriptions; the set's shipping line is the shop's wording.
- **Built by** `tools/woven_page.py` from `tools/woven.json` (read from the Storefront feed with the public token). Shell copied from /stickers/, like Towels and Body pillows.
- **Pointed at the new page:** the Shop menu (Boat & home → Blankets & pillows), the home deck's Blankets & pillows tile, the Body pillows page's "More from the shop" card, and the site search (`tools/search_extra.py`, 48 new results).
- Checked at 1280 and 390: no sideways scroll; with `?cart=preview` all 48 cards get their picker.

## Organic cap & tee pairs
- The 28 organic Signature Series tee cards on /organic/ now carry `data-pair` (their site's organic pair, light or dark) and `data-buy-pair`, so the open card shows **Add the pair · shirt + cap · $77**, as the regular tees do at $72.
- `tools/organic_site.py`: `pair_attr()` writes the link on rebuild. `js/deck.js`: the pair button reads $77 for an organic pair.

## Still on the shop only
- The Mark — Cuffed Beanie, The Mark — Under Armour Dad Hat, the Embroidered Under Armour Backpack.
- Pages for All tees, Bikinis and Cap & tee pairs as groupings.
