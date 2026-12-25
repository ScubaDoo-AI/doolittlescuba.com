#!/usr/bin/env python3
"""The site menu, in one place (26 Nov 2026: 13 links cut to five: Shop, Dive sites, Make it yours (was Custom until 8 Dec), Our story, Cart).

Shop and Our story open a drop-down (<details>, so it works without JavaScript):
  Shop       the shop's Main menu, group for group (8 Dec 2026: by product type, five columns; on the shop the same
             groups are top-level items, here they stay under Shop so the header keeps its five links and the count):
             Tees:          All tees, Signature Series, Certified-ish, Surface Interval; Off topic: 1N73LL1G3NC3, Off-World Hunt Club
             Caps & layers: Caps & beanies, Cap & tee pairs (Masks removed 21 Dec; Polos and Jackets under The brand since 22 Dec)
             Swim:          His & hers sets, by style (11 Dec: ruffle one-pieces, long sleeve two-pieces, coverups; 23 Dec: swim dresses; coming soon), Rash guards
             Boat & home:   Towels, Blankets, Body pillows, Bags (8 Dec), Stickers
             The brand:     last (22 Dec): everything that carries only the marks, /brand/ (tools/brand_page.py)
             Organic and Everything left the menu (8 Dec 2026); /organic/ stays reachable from the home deck.
  Our story  About us, Logbook, Workshop, Puzzle answers (20 Dec), Contact

The inner links keep their old Umami event names (nav-collections, nav-hats, ...) so the numbers carry on.
Styles: css/nav.css. Behaviour (one open at a time, close on outside click / Escape / link): js/nav.js.

Usage: tools/site_nav.py   rewrites the header menu on every page that has one, marks the current page, adds the
       nav.css / nav.js references where missing, then run tools/bust.py. Re-run it after any page generator
       (line_pages.py, stickers_page.py, towels_page.py, rashguards_page.py, ...), since they copy shells from other pages.
       tools/line_pages.py's nav() calls html() here, so new pages start with the right menu.
"""
import glob, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 8 Dec 2026: the shop's Main menu by product type (Shopify admin > Navigation > Main menu). A (None, label, '') entry
# is a sub-heading inside a column.
SHOP = 'https://shop.doolittlescuba.com/collections/'
TEES = [(SHOP + 'tees', 'All tees', 'nav-tees'),
        ('/signature/', 'Signature Series', 'nav-signature'),
        ('/certified-ish/', 'Certified-ish', 'nav-certified-ish'),
        ('/surface-interval/', 'Surface Interval', 'nav-surface-interval'),
        (None, 'Off topic', ''),
        ('/1n73ll1g3nc3/', '1N73LL1G3NC3', 'nav-n73'),
        ('/off-world/', 'Off-World Hunt Club', 'nav-off-world')]
CAPS = [('/caps/', 'Caps &amp; beanies', 'nav-hats'),
        (SHOP + 'pairs', 'Cap &amp; tee pairs', 'nav-pairs'),
        (None, 'Coming soon', ''),   # 24 Dec 2026: shown, not open for orders (tools/coming_soon_page.py)
        ('/coming-soon/#shoes', 'Shoes', 'nav-soon-shoes'),
        ('/coming-soon/#scarves-gear', 'Scarves &amp; small gear', 'nav-soon-scarves'),
        ('/coming-soon/#wrapping-paper', 'Wrapping paper', 'nav-soon-paper')]
SWIM = [('/swim/', 'His &amp; hers sets', 'nav-swim'),
        ('/swim/?style=op', 'One-piece swimsuits', 'nav-swim-one-piece'),   # 8 Dec 2026: swim by style
        ('/swim/?style=rop', 'Ruffle one-pieces', 'nav-swim-ruffle'),   # 11 Dec 2026: the three PrintKK pieces, coming soon
        ('/swim/?style=bikini', 'Bikinis', 'nav-bikinis'),
        ('/swim/?style=ls2', 'Long sleeve two-pieces', 'nav-swim-two-piece'),
        ('/swim/?style=sdr', 'Swim dresses', 'nav-swim-dresses'),   # 23 Dec 2026
        ('/swim/?style=cov', 'Coverups', 'nav-swim-coverups'),
        ('/swim/?style=tr', 'Swim trunks', 'nav-swim-trunks'),
        ('/swim/?style=bs', 'Board shorts', 'nav-swim-board-shorts'),
        ('/rash-guards/', 'Rash guards', 'nav-rashguards')]
HOME = [('/towels/', 'Towels', 'nav-towels'),
        ('/blankets-pillows/', 'Blankets', 'nav-woven'),   # 22 Dec 2026: the mazes and maps; the house designs and pillows are in The brand
        ('/body-pillows/', 'Body pillows', 'nav-body-pillows'),
        ('/bags/', 'Bags', 'nav-bags'),   # 8 Dec 2026: the backpack, more bags to come
        ('/luggage-covers/', 'Luggage covers', 'nav-luggage'),   # 8 Dec 2026: the DS-LC luggage covers
        ('/stickers/', 'Stickers', 'nav-stickers')]
# 22 Dec 2026 (Eric: "Combine all brand only products into a separate set at the end", "in all locations"): tools/brand_page.py
BRAND = [('/brand/', 'Everything', 'nav-brand'),
         ('/brand/#caps', 'Caps &amp; beanies', 'nav-brand-caps'),
         ('/brand/#layers', 'Layers &amp; backpack', 'nav-brand-layers'),
         ('/brand/#house-colors', 'Hand towels', 'nav-brand-towels'),
         ('/brand/#woven', 'Blankets &amp; pillows', 'nav-brand-woven'),
         ('/brand/#stickers', 'Stickers', 'nav-brand-stickers')]
STORY = [('/about/', 'About us', 'nav-about'),
         ('/#logbook', 'Logbook', 'nav-logbook'),
         ('/workshop/', 'Workshop', 'nav-workshop'),
         ('/answers/', 'Puzzle answers', 'nav-answers'),   # 20 Dec 2026: Dive & Seek and maze spoilers
         ('/#contact', 'Contact', 'nav-contact')]
CART = 'https://shop.doolittlescuba.com/cart'
# Shop (N): items the shop carries, bundles excluded (js/counts.json, tools/site_counts.py; Eric 4 Dec 2026)
try:
    _N = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'js', 'counts.json')))['total']
    SHOP_LABEL = f'Shop <span class="nav-n">({_N})</span>'
except Exception:
    SHOP_LABEL = 'Shop'

NAV_RE = re.compile(r'<nav aria-label="(?:Site|Sections)"[^>]*>.*?</nav>', re.S)
CSS_TAG = '<link rel="stylesheet" href="/css/nav.css">'
JS_TAG = '<script defer src="/js/nav.js"></script>'


def _a(href, label, ev, cur):
    c = ' aria-current="page"' if href == cur else ''
    return f'<a href="{href}"{c} data-umami-event="{ev}">{label}</a>'


def _dd(name, ev, cols, cur, cls=''):
    hit = any(h == cur for _, links in cols for h, _, _ in links if h)
    body = ''.join((f'<div class="dd-col"><p class="dd-h">{head}</p>' if head else '<div class="dd-col">')
                   + ''.join(_a(*l, cur) if l[0] else f'<p class="dd-h dd-h2">{l[1]}</p>' for l in links)
                   + '</div>' for head, links in cols)
    two = {2: ' dd-two', 3: ' dd-three', 4: ' dd-four', 5: ' dd-four dd-five'}.get(len(cols), '')
    return (f'<details class="dd{cls}"><summary{" class=\"cur\"" if hit else ""} data-umami-event="{ev}">{name}</summary>'
            f'<div class="dd-panel{two}">{body}</div></details>')


def html(cur=''):
    """The menu for the page at path `cur` (e.g. '/signature/'; site guides pass '/#map')."""
    return ('<nav aria-label="Site">'
            + _dd(SHOP_LABEL, 'nav-shop', [('Tees', TEES), ('Caps &amp; layers', CAPS), ('Swim', SWIM), ('Boat &amp; home', HOME), ('The brand', BRAND)], cur)
            + _a('/#map', 'Dive sites', 'nav-map', cur)
            + _a('/custom/', 'Make it yours', 'nav-custom', cur)
            + _dd('Our story', 'nav-story', [('', STORY)], cur, ' dd-r')
            + f'<a href="{CART}" data-umami-event="nav-cart">Cart</a></nav>')


def current(rel):
    """The menu entry a page belongs to, from its path relative to the site root."""
    d = os.path.dirname(rel).replace(os.sep, '/')
    if d == '':
        return ''                      # home: no current entry (its sections are anchors)
    if d.startswith('sites/'):
        return '/#map'                 # site guides sit under Dive sites
    return f'/{d.split("/")[0]}/'


def patch(path):
    rel = os.path.relpath(path, ROOT)
    s = open(path, encoding='utf-8').read()
    if not NAV_RE.search(s) or '<header class="top"' not in s:
        return False
    out = NAV_RE.sub(lambda m: html(current(rel)), s, count=1)
    if '/css/nav.css' not in out:
        out = out.replace('</head>', CSS_TAG + '\n</head>', 1)
    if '/js/nav.js' not in out:
        out = out.replace('</body>', JS_TAG + '\n</body>', 1)
    if out != s:
        open(path, 'w', encoding='utf-8').write(out)
    return out != s


def main():
    skip = ('renders/', 'shopify-theme/', 'tools/', 'policies/')
    n = 0
    for p in sorted(glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)):
        if os.path.relpath(p, ROOT).replace(os.sep, '/').startswith(skip):
            continue
        if patch(p):
            n += 1; print('menu:', os.path.relpath(p, ROOT))
    print(n, 'pages updated; now run tools/bust.py')


if __name__ == '__main__':
    main()
