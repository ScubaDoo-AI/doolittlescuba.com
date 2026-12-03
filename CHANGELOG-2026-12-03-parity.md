# 3 Dec 2026 · doolittlescuba.com brought in line with the shop

Eric: "Make sure shop.DoolittleScuba.com and DoolittleScuba.com match in how the site is to operate" → "Maybe bring website into alignment with the shop".
The shop is the reference; the theme was not changed. Commit 1fad1ac.

| What | Shop (live theme) | Website now |
|---|---|---|
| Home collections deck | Pairs · Signature · Certified-ish · Surface Interval · Organic · Jackets · Rash guards · Stickers · Hand towels · Custom · Off topic: 1N73LL1G3NC3, Off-World | Same, plus Caps & beanies after Surface Interval (where the shop's collection-page deck has it) |
| Shop menu, By collection | Signature, Certified-ish, Off-World, 1N73, Surface Interval, Organic, Everything | Same |
| Shop menu, By gear | Rash guards, Caps & beanies, Cap & tee pairs, Jackets, Stickers, Hand towels | Same (labels too) |
| Top menu | Shop · Dive sites · Custom · Our story (About, Logbook, Workshop, Contact) | Same, plus Cart |
| Organic sub-tabs | Signature, Certified-ish, Surface Interval, Caps & beanie, 1N73, Off-World | Same |

New home tiles: Jackets, Stickers, Hand towels, Custom (Shopify CDN mockups). Tools updated: home_collections.py (ORDER), site_nav.py, organic_site.py (LINES).
Note: organic_site.py also rewrites deck.js and drops image versions; this time only its line order and card order were kept.

## 09:24 · shop decks fixed (Eric: "Add them to the shop deck")
Caps & beanies tab added to the shop home deck after Surface Interval; the collection-page deck now opens on Cap & tee pairs.
Both shop decks and the site now read: Pairs · Signature · Certified-ish · Surface Interval · Caps & beanies · Organic · Jackets ·
Rash guards · Stickers · Hand towels · Custom · Off topic (1N73LL1G3NC3, Off-World). Written with tools/theme_push.py using the
new in-place patches (shopify-theme/patches/templates/), so theme-editor settings were kept; old copies are in the run's backup artifact.

Still to do:
- Not on either yet: the Woven Home line (Draft) and the visor.
