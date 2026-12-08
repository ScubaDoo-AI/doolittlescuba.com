# 8 Dec 2026 · Custom swim shirts: print files built ahead (branch `custom-swim-shirts`, still HELD for Eric's review)

Eric: "Instead of holding the order can you build the print files ahead of time for this currently fixed number of designs?" Then: "Built ahead."

## What changed
- Every new pairing now has its print files made and stored in Printful's library before anyone orders:
  13 other colours x 14 designs x Light/Dark x 5 cuts = **1,820 pairings**, two files each (front, left sleeve) = **3,640 files**.
  Back and right sleeve are the colour set's own rash guard files, reused by library id. A site on its own colour is the catalog shirt.
- Each new file is an exact palette swap of the design's own print master (front: 2 colours, left sleeve: 4). Nothing is redrawn.
- `tools/data/rg_custom_files.json` lists the Printful file ids: `"<SET>x<DESIGN>|<LT|DK>|<CUT>": [front, left sleeve]`.
- `tools/custom_order.py` `swim_item()` turns a custom swim shirt line into a Printful **draft** order from those ids (four cut-sew
  placements, white stitching). The order is held only when the choices cannot be read, the cut or size does not match, or a pairing
  is missing from the list. Checked: all 1,960 choices the page offers resolve to four file ids.
- The "we lay out the print by hand, allow a few extra days" wording is gone from the page, the Shopify draft product and the hold
  notice. The page now says each one is printed and sewn to order, with no time promise.

## How the files were built
- Workflow `.github/workflows/rg-custom-build.yml` (on `main`): reads the masters from the private **draft** release
  `rg-custom-sources`, builds 260 files per design, puts them in a temporary public release for a few minutes so Printful can
  copy them, checks each copy's md5 against the file built, then deletes the release and confirms it is gone.
- Run 48070034821 failed at upload for every design (GitHub throttled the burst of uploads; nothing reached Printful). Fixed with
  uploads in batches of 20, retries, a file-count check and two designs at a time. Runs 48093682658 (13 designs) and 48118497084
  (Vuna Reef) then succeeded: 3,640 of 3,640 stored and md5-matched.
- After the runs the only release on the repo is the draft `rg-custom-sources`. The masters were never public; the recoloured
  print files were, for a few minutes per design.

## Still before it can go live (all need Eric's go)
1. Merge the branch to `main`.
2. Shopify product to Active and published.
3. Shipping profile with Printful's rash guard rates for its 39 variants.
4. One real test order, start to finish. No custom pairing has been printed yet; a sample is the only proof of colour on fabric.

## Left over
- `rg_custom_sources.zip` in `_printful_upload` on Eric's PC (needs his delete permission to remove).
- A few hidden duplicate test files in Printful's library from the trial runs.
