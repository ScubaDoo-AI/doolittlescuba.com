# 22 Dec 2026: The brand, a set of its own at the end

Eric: "Combine all brand only products into a separate set at the end ... in all locations."

- New page `/brand/`: caps and beanies, organic caps, polo, windbreaker and backpack, House Colors hand towels, House Colors woven blankets and pillows, brand sticker packs and singles. The cards were moved, not copied, so nothing is listed twice.
- `/caps/`, `/organic/`, `/towels/`, `/blankets-pillows/`, `/bags/` and `/stickers/` keep only designs with their own artwork, and link to The brand.
- `/polos/` and `/jackets/` redirect to `/brand/#layers`.
- Shop menu: The brand is the last column. Home page: The brand is the last group in the collections deck. Start-here picks skip brand items.
- Counts, search, sitemap and designs.json follow. The move itself changes no total; it reads 1,330 instead of 1,328 because the recount picked up the two pirate map blankets, now public in the shop.
- The sticker page banner shows Wreck Divers in place of the Navy Trio.

`tools/brand_page.py` does the move and can be run again safely. After any generator that rebuilds one of the pages above, run:
`site_counts.py`, `home_collections.py`, `brand_page.py`, `search_extra.py`, `site_nav.py`, `bust.py`.
