# 31 Dec 2026: Surface Interval tees on any of sixteen shirt colors
- Eric, 31 Dec: "Yes, open all sixteen". Prices stay the same. Inks follow the shirt: navy and red on the bright shirts, white and red on Black, True Navy and Graphite, white and navy on Red.
- SKUs: the design's own dark shirt keeps its SKU (DS-ACS02-TD-S). A chosen color adds its code (DS-ACS02-TD-CMT-S).
- tools/aquatic_order.py, custom_order.py, sample_order.py: the order job reads the color code and prints the right inks on the right shirt.
- tools/si_any.py (shop listings) and tools/si_any_mockups.py (pictures), run from "Rash guard fit note" and "Mockups HD".
- /surface-interval/: cards, wording and swatches for sixteen colors; the "$5 over" line is gone.
- Organic editions are unchanged: one garment color each.
- Fix, same day: the first push put navy-background shop pictures back on /organic/. tools/light_site.py was run again; it must always be the last step after catalog_map.py or bust.py.
