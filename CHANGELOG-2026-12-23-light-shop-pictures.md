# Light copies of the shop pictures (23 Dec 2026)

Eric, 23 Dec: finish the pictures before the light shop look goes live. These are for the light shop theme (a draft); no page of this site uses them.

- `img/light/cdn/` gains the shop pictures that still sat on navy: swimwear, cover-ups, cap and tee pairs, body pillows, woven pillows and blankets, luggage covers, hand towels, sticker packs, design cards. They are listed in `tools/data/light_shop_images.json`, apart from `light_images.json`, so `tools/light_site.py` leaves the pages alone.
- Pictures taken from one mockup share one outline, worked out from the whole set: a point is backdrop where nearly every picture of the set is navy.
- Left as they are: pictures already on cream, white or a real scene, 10 range cards, the navy visor and the Make it yours card.
- `js/light-index.js` (made by `tools/light_index.py`; run it after adding pictures) tells the shop theme which pictures have a light copy.
- `tools/light_cut/light.py`: a model who runs off the foot of a picture no longer leaves a grey strip along the top.
