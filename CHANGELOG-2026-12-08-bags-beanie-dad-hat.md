# 8 Dec 2026 · Bags page; cuffed beanie and dad hat on Caps (Eric: "add beanie and dad hat and backpack should be Storage as I plan to add more bags later maaybe just a bags tab")

## New page: /bags/
- The Doolittle Scuba embroidered Under Armour backpack, one card per colour (Black, Midnight Navy, Castlerock), $98, front / side / back photos from the shop, copy and details from the product description.
- Each card carries `data-buy` + `data-buy-opt="Color=<colour>"`, so the cart adds that colour once the cart is live.
- Built by `tools/bags_page.py` from `tools/bags.json`. To add a bag later: add its entry to the json and re-run.
- In the Shop menu under Boat & home, on the home deck as a Bags tile in the Goods group, and in site search.

## Caps page
- Two brand cards after the visor: **The Mark cuffed beanie** ($32, six colours, Otto Cap 12 in cuffed knit) and **The Mark dad hat** ($42, six colours, Under Armour Team Chino Cap).
- The deck's settings on the page give each its own eyebrow, description, details and photo caption (they are not Flexfit 6277 caps), and the count line now reads "caps, two beanies, a visor and a dad hat".
- The cards were added to `caps/index.html` directly; no caps generator knows them yet.

## Shop (Shopify admin)
- New collection `bags` (tag `bags`), on the Online Store and Headless channels; "Bags" added to the Main menu under Boat & home; the Goods group collection now includes the `bags` tag.
- The cuffed beanie was in no collection; added to Hats and Brand Caps.

## Audit after this
- 1,071 of 1,084 live shop products are on a site page. The other 13 are the builder items (Make it yours tees, personalized cap, custom swim shirt, digitization fee).
