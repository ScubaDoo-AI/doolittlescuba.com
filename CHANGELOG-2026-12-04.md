# 4 Dec 2026: custom shirts and custom hats are separate pages

Eric: "Fix the custom page, the current rolling tabs and repeating labels are bad. Separate custom shirts and hats."

## What changed
- **Two pages.** `/custom/` is now **Custom shirts** only. `/custom/hats/` is new: **Custom hats**. Each has a two-card
  link at the top to reach the other; the Shirt | Cap switch is gone.
- **Old cap links still work.** Any `/custom/#product=cap…` link (the store's cap descriptions use them) moves on to
  `/custom/hats/` with the same design. The 22 links on `/caps/` now point there directly.
- **No more wrapping pill rows.** Choices sit in fixed grids of equal buttons; the front/back view switch is one bar.
- **No more scrolling box.** The back designs show two rows, with "Show all N" for the rest. The collection picker is
  a fixed four-way bar (Signature Series, Certified-ish, Off-World, No back print), and the heading names the design picked.
- **No more repeated labels.** The "Print" label on every step is gone, "Certified-ish" is no longer printed under all
  20 Certified-ish tiles, and the remaining labels each say something different (Print size, Placement, Which sleeve,
  Which side, Lettering, Where it goes).
- **Choices you can't use are hidden,** not greyed out: "Your logo" appears once a logo is added, the shark mark only
  with a Signature Series back.
- **Fixed:** the "Open Make it yours" links on the Certified-ish page (`#tab=certifiedish`) opened an empty design
  list; they now open the Certified-ish designs. Design thumbnails were stretched tall; they are 4:3 again.

Prices, rules, the cart, the request email and the order job are unchanged.

## For whoever edits this next
- The builder script is shared: `js/ds-custom.js`. The page says which product with `<body data-product="shirt|cap">`.
- `custom/index.html` still owns the full `custom-data` block; tools read and edit it there, as before.
- `custom/hats/index.html` carries a trimmed copy (cap colours, dive sites, marks), refreshed by `tools/custom_hats.py`,
  which `tools/bust.py` runs every time. The `cap-preview` block now lives on the hats page (`tools/cap_preview.py`).
- `tools/status_flag.py` and `tools/wide_screen.py` include the hats page.
