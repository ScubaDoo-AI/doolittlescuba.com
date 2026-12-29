# 29 Dec 2026: rash guard sleeve GPS 1.5 in higher

Eric: "move all GPS on the rash guard long sleeves up 1.5" on long sleeve rash guards runs a little long down the arm", then "Yes, swap all long sleeves".

- Flag, site name and GPS on the left sleeve moved 1.5 in toward the shoulder, as one piece. 14 sites, light and dark, men's, women's, youth and kids' (112 products). Short sleeve untouched.
- Printful: the left sleeve file on every size of the 112 products (`tools/rg_sleeve_swap.py`, Actions "Rash guard sleeve swap"). Way back: mode `revert`. File ids: `tools/data/rg_sleeve_ids.json`, `tools/data/rg_index.json`.
- Custom swim shirts: 1,456 new left sleeves, ids in `tools/data/rg_custom_files.json`. Orders use them once this file is on `main`.
- Pictures: 392 shop photos and their website copies in `img/light/cdn/`, the /rash-guards/ opener and its share card. Only the sleeve was redrawn (`tools/rg_sleeve_photos.py`, System audit mode `rgsleeve`).
- The drawing on the custom swim shirt page (`js/ds-custom-swim.js`) shows the new spot too.
- After replacing a picture in place, renew `?v=` in `custom/swim-shirts/index.html`, `js/designs.json` and the `media` list in `rash-guards/index.html` too: `tools/bust.py` does not reach those.
