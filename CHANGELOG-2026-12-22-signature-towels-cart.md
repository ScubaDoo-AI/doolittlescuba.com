# 22 Dec 2026: Signature Series beach towels, on sale everywhere

Eric, 22 Dec: "Signature Series Beach Towels pass proofing and are ready to go on sale every where" (DS-SSC-1, 14 towels, $49).

## Shop
- All 14 were already active with no hold tag, on Online Store, Headless, Facebook & Instagram, TikTok and Google & YouTube.
  Published to the Shop channel as well.

## Site
- `js/cart.js`: links to a shop product opened an empty cart drawer, because the title was read as `cat[st].dsc-t`
  instead of `cat[st].t`. The item and its Add to cart button now show. This covers every page with such links.
- `/towels/`: the 14 Signature cards carry `data-buy`, so each has its own Add to cart. `catalog_map.py` matches them by handle.
