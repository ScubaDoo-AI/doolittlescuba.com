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

Still different on the shop itself:
- Home deck has no Caps & beanies tab; collection pages put Cap & tee pairs 5th. (Shopify refused the 30 Nov template publish.)
- Not on either yet: the Woven Home line (Draft) and the visor.
