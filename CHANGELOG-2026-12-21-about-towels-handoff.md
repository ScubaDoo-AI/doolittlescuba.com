# Changelog — 21 Dec 2026: About page and beach blanket towels (catalog handoff)

Source: "Website handoff: About page and towels page (21 Dec)" from the Merchandise Catalog chat (Design And Production), dropped into Website Building by Eric.

## About page (`about/index.html`)
- **Job title** (Eric, 07:33: "everywhere should not say engineer it should say Sr. Engineering Meter Specialist"): the bio sentence now reads "By day he is a Sr. Engineering Meter Specialist at a utility…" and the fact list "By day" reads "Sr. Engineering Meter Specialist". "At a utility" kept; employer not named. Repo search: no other page copy, meta or structured data uses "engineer" (the only other hit is "Corps of Engineers" in a dive-site search entry, left alone).
- **Facts label** (Eric, 07:00: "Company was started in 2026"): "Started · 2026" → "Company started · 2026".
- **Allie first** (Eric, 07:31: "Put Allie first in about us", matched to the catalog):
  - Meta and og descriptions, the intro ("Allie and Eric Doolittle, wife and husband, raised in Augusta, Georgia, and now diving out of Newnan") and the "two-person operation" paragraph now lead with Allie.
  - Section order: the stamp card, then Allie, then Eric. Allie's section is the plain layout and Eric's is flipped, so the pictures still alternate sides.
  - Jump links: Allie, Eric, Between dives.
  - All 20 "Eric and Allie" alt, aria and og:image:alt texts now read "Allie and Eric".
- `tools/allie_stamp.py`: the anchor now finds Allie's section with or without the `flip` class; a re-run leaves both pages unchanged (checked).

## Towels page (`towels/index.html`, Beach blanket towels)
- Bait Ball (OI05), Punji Pit (OI07), Jungle Punji Pit (OI13) and Dive-In Mini Golf (OI19): "Coming soon" → shop links; pictures updated to the current listing files.
- Added Port Octo (OI26), Isle of Narcosia (OI28), Octo Cup Reef Raceway (OI30) and Mini Golf Holes 1–3, 4–6, 7–9 (MG1–MG3), with each listing's design line.
- Shopify checked before the change: all ten Active, available, $59, no hold tag.
- Order follows the catalog (23 towels). The intro now says "23 designs, $59 each; all in the shop now" and that the three Holes towels lay out a full nine-hole course.
- Source of truth `tools/beach_blankets.json` updated; `tools/towels_page.py` intro wording handles "all in the shop". Only the Beach blanket section was spliced into the live page, because a full rebuild of `towels/index.html` would drop the cart attributes added to other sections since the generator last ran.
- Search: `tools/search_extra.py` re-run; `js/designs.json` gains the six new towels (1280 → 1286). It also filled the product-description search words on 25 hand-towel entries that the snapshot already held.

Check: `/about/` has "Sr. Engineering Meter Specialist" twice and "engineer at a utility" nowhere; the Beach blanket section has 23 cards, 23 shop links and 0 "Coming soon".

## Not changed (needs Eric's decision, handoff §6)
- About facts "15 dive-site plates" (shop and catalog carry 14 Signature Series sites).
- About "a small print setup at home" (standing rule is "printed to order").
- `/masks/` page: live, 24 × "Coming soon", linked from home and `/towels/`, while the sea characters were pulled from the catalog on 17 Dec.

## Noticed
- The ten towels' current listing pictures sit on white; the other 13 beach blanket cards use the dark DS-background mockups. Mixed backgrounds in one grid until the ten are redone on the dark background.
