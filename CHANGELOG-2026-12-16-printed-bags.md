# 16 Dec 2026 · Printed gym bags and cylinder duffles on /bags/ as Coming soon

Eric: "Add these to the shop, website as coming soon" (the gym bags and cylinder bags).

- /bags/: two new sets under the backpack.
  - **Gym bags** (32): PrintKK Gym Bag with Shoe Compartment, DS-GB-NN, $48. Each card shows PrintKK's front mockup beside its back mockup; the caption names the back's line.
  - **Cylinder duffles** (39): PrintKK Cylinder Duffle, DS-CD-1NN (the luggage-cover pairs) and DS-CD-01 to 05 (Pirate Rum Barrel, Crab Pot, Bag of Water, Catch of the Day, Aquarium), $44. Card image: PrintKK's studio mockup.
  - Every card says "Coming soon" and has no shop link.
- Data `tools/printed_bags.json` (code, kind, design, blurb, back line, price, live, handle). When a bag goes on sale set `"live": true` and its Shopify handle, then re-run `tools/bags_page.py`, `tools/site_nav.py`, `tools/search_extra.py`, `tools/bust.py`.
- Images `img/bags/ds-gb-NN-front-back(-t).webp`, `img/bags/ds-cd-NN(-t).webp`.
- Home deck Bags tile: "74 bags · backpack, gym, cylinder". Site search picks up all 71 new bags.
