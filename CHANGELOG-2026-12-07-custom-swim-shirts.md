# 7 Dec 2026 · Custom swim shirts page (branch `custom-swim-shirts`, HELD for Eric's review)

Eric: "Let's create a custom page for the swim shirts under custom. Choose a color set, colorways are set, you choose your design and cut."
His answers the same evening: add to cart with the order held; catalog price + $5; the 14 site plates only; hold for review.

## The page: /custom/swim-shirts/
- **Colour set**: the 28 the rash guard line already uses (14 colours, Light or Dark). Fixed pairs of body and sleeve colour.
- **Design**: one of the 14 Signature Series site plates on the chest.
- **Cut**: men's long sleeve, women's long sleeve, men's short sleeve, youth, kids. Sizes and quantities per cut.
- **Preview**: a drawn illustration in the set's two colours with the plate on the chest (front) and the mark on the back. Under it,
  two shop photos in the chosen cut: the colour set as sold, and the design as sold.
- **A pairing we already sell** (a site on its own colour) is pointed to the catalog rash guard at the regular price; Add to cart is off for it.
- **Price**: catalog + $5. $74 long sleeves ($77 2XL, $80 3XL), $67 short sleeve ($69 to $77 above XL), $50 youth, $44 kids.
- The custom shirts and custom hats pages get a third card, "Custom swim shirts".

## Files
- `tools/custom_swim.py` builds the page (shell copied from `custom/hats/index.html`, data from `tools/rashguards.json` and the
  shirt page's `custom-data`), updates the three-card row on the other two pages, then runs `tools/bust.py`.
- `js/ds-custom-swim.js` is the page's script. Link format: `#set=bali&tone=light&design=black-bart&cut=mls`.
- `tools/custom_order.py`: SKU `DS-MYR-<CUT>-<size>` lines are always **held** (reason kind `swim`); `tools/custom_order_issues.py` words the issue.
- `sitemap.xml`, `tools/status_flag.py`, `tools/wide_screen.py` include the new page.

## Shopify
- Product **Make it yours — custom swim shirt** (`make-it-yours-swim-shirt`, 10515086016698), **Draft**, no sales channels, 39 variants
  (Cut x Size), SKUs `DS-MYR-MLS|WLS|MSS|YTH|KID-<size>`, not tracked, sells when out of stock.

## Before it can go live
1. Eric's go on the page; merge the branch to `main`.
2. Product to Active and published to the Online Store (a Draft variant cannot be added to the cart).
3. Shipping: the product sits at Shop location, so it falls in the General profile. Add its 39 variants to a profile with Printful's
   rash guard rates (`tools/ship_profiles.py`).
4. The order path after the hold: who lays out the print file (Design), and how the Printful order is placed so tracking returns to Shopify.
5. Policies: the made-to-order wording covers it; the "3 to 8 business days" for custom items may need a longer line for swim shirts.

## Not done
- No test order. The cart post was checked in a browser against the form it builds, not against Shopify.
- The illustration is a drawing. It does not show the shark signature, and on the short sleeve it shows only the flag.
