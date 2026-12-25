# 24 Dec 2026: the Coming soon page

Eric: "Show all across all platforms - not open for orders"

- `/coming-soon/`: 73 designs still in design or at proof stage (30 shoes, 22 scarves and small gear, 21 wrapping papers), the same ones as
  pages W23 to W30 of the Light catalog. No prices (none is approved), no order buttons, no shop listings.
- In the Shop menu under "Coming soon" (Shoes, Scarves & small gear, Wrapping paper), in the site search and in the sitemap.
- Made by `tools/coming_soon_page.py` from `tools/coming_soon.json`; pictures in `img/coming-soon/`.
- `tools/coming_soon_page.py --shop` prints the same list for the shop's own Coming soon page, which loads its pictures from this site.
- When a product goes on sale: give it its listing and page, take it out of the list, run the generator again, and update the shop page.
- Also: `/bags/` still carried the 9 December status strip, which said the swimwear was coming soon. It now has the current one.
