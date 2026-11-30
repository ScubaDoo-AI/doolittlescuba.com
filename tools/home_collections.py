#!/usr/bin/env python3
"""The home page collections deck and the Shop menu, in the shop's order (30 Nov 2026).

The shop (shop.doolittlescuba.com) deck opens on Cap & tee pairs, then the shirt series, then Caps,
Organic, the gear, and the off-topic lines last. The site follows it:

  Home collections deck (#co-grid), opens on the first tile:
      Cap & tee pairs · Signature Series · Certified-ish · Surface Interval · Caps · Organic · Rash guards
      · Off-World Hunt Club · 1N73LL1G3NC3
  The line stories under it: Signature, Certified-ish, Surface Interval, then Off-World and 1N73LL1G3NC3.

Adds the Pairs tile (Black Bart dark pair, square crops in img/pairs/tile-*) and the Caps tile
(Black Bart dark cap) when missing; the other tiles are moved, not rebuilt. Idempotent.
tools/organic_site.py puts the organic tile first when it runs: run this after it.
The Shop menu order is in tools/site_nav.py (COLLECTIONS, GEAR).

Usage: tools/home_collections.py, then tools/bust.py
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOP = 'https://shop.doolittlescuba.com'
ORDER = ['pairs', 'signature', 'certified-ish', 'aquatic', 'caps', 'organic', 'rash-guards', 'off-world', 'n73']
STORIES = ['line-plates-h', 'line-cert-h', 'line-aquatic-h', 'line-offworld-h', 'line-n73-h']


def tile(slug, colour, hexc, guide, text, img, cap, label, alt, title, sub, link):
    return (f'<figure class="sh" data-line="coll" data-slug="{slug}" data-colour="{colour}" data-hex="{hexc}" data-guide="{guide}" '
            f'data-text="{text}" hidden><button type="button" class="sh-img" data-front="{img}.webp" data-sleeve="{img}-side.webp" '
            f'data-back="{img}-back.webp" data-cap="{cap}" aria-label="{label}"><img src="{img}-t.webp" width="600" height="600" '
            f'loading="lazy" decoding="async" alt="{alt}"></button><figcaption><span class="dz-row"><span class="dz-t">{title}</span></span>'
            f'<span class="dz-s">{sub} · {link}</span></figcaption></figure>')


NEW = {
    'pairs': tile('pairs', '28 pairs · $69', '#122A55', f'{SHOP}/collections/pairs',
                  'A site cap with the Signature Series tee of the same site, light or dark, for $69 the pair.',
                  '/img/pairs/tile-black-bart-dark', 'Cap &amp; tee pairs · the collection', 'Open the cap and tee pairs',
                  'The Black Bart pair: the dark tee with the site flag on the chest beside the navy Black Bart cap (Printful mockups)',
                  'Cap &amp; tee pairs', '14 sites, light or dark tee, $69', f'<a href="{SHOP}/collections/pairs">the shop</a>'),
    'caps': tile('caps', '14 sites · brand caps · beanie', '#7A7C7E', '/caps/',
                 'A cap for every site: the site across the front, the DS mark on the side, the tagline on the back.',
                 '/img/hats/pf/cap-dark-black-bart-front'.replace('-front', ''), 'Caps &amp; beanies · the collection', 'Open the caps',
                 'The Black Bart cap, navy Flexfit 6277: the site front embroidered across the front panels (Printful mockup)',
                 'Caps &amp; beanies', 'every site, embroidered', '<a href="/caps/">the page</a>'),
}
# the cap images are named -front / -left / -back, not the tile's '' / -side / -back
NEW['caps'] = (NEW['caps'].replace('cap-dark-black-bart.webp', 'cap-dark-black-bart-front.webp')
               .replace('cap-dark-black-bart-side.webp', 'cap-dark-black-bart-left.webp')
               .replace('cap-dark-black-bart-t.webp', 'cap-dark-black-bart-front-t.webp'))


def main():
    p = os.path.join(ROOT, 'index.html'); s = open(p, encoding='utf-8').read()
    m = re.search(r'(<div class="sh-grid" id="co-grid">)(.*?)(</div>\s*<div class="lines">)', s, re.S)
    tiles = {re.search(r'data-slug="([^"]+)"', f).group(1): f
             for f in re.findall(r'<figure class="sh" data-line="coll".*?</figure>', m.group(2), re.S)}
    for k, v in NEW.items():
        tiles.setdefault(k, v)
    rest = [k for k in tiles if k not in ORDER]
    grid = ''.join(tiles[k] for k in ORDER + rest if k in tiles)
    s = s[:m.start(2)] + grid + s[m.end(2):]

    m = re.search(r'(<div class="lines">\s*)(.*?)(\s*</div>\s*<form class="find")', s, re.S)
    arts = re.findall(r'<article class="line" aria-labelledby="([^"]+)">.*?</article>', m.group(2), re.S)
    bodies = dict(zip(arts, re.findall(r'<article class="line".*?</article>', m.group(2), re.S)))
    order = [a for a in STORIES if a in bodies] + [a for a in arts if a not in STORIES]
    s = s[:m.start(2)] + '\n        '.join(bodies[a] for a in order) + s[m.end(2):]
    open(p, 'w', encoding='utf-8').write(s)
    print('index.html: collections deck', ' · '.join(k for k in ORDER + rest if k in tiles))


if __name__ == '__main__':
    main()
