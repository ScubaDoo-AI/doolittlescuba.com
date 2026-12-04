#!/usr/bin/env python3
"""The home page collections deck and the Shop menu, in the shop's order (30 Nov 2026).

3 Dec 2026: matched tab for tab to the shop's home deck (see ORDER).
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
# 3 Dec 2026 (Eric: "bring website into alignment with the shop"): the shop's deck, tab for tab — the gear after Organic
# (Jackets, Rash guards, Stickers, Hand towels, Custom), then off topic with 1N73LL1G3NC3 before Off-World. Caps stays
# after Surface Interval, where the shop's collection-page deck has it.
ORDER = ['pairs', 'signature', 'certified-ish', 'aquatic', 'caps', 'organic', 'jackets', 'rash-guards', 'towels',
         'house-colors', 'beach-towels', 'woven', 'stickers', 'custom', 'n73', 'off-world']
# 3 Dec 2026 (Eric 11:50/11:52): Hand towels, Beach towels, Blankets & pillows, then Stickers, then Custom, as on the shop.
STORIES = ['line-plates-h', 'line-cert-h', 'line-aquatic-h', 'line-n73-h', 'line-offworld-h']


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
CDN = 'https://cdn.shopify.com/s/files/1/0787/3350/8794/files/'


def cdn_tile(slug, colour, hexc, guide, text, front, sleeve, back, cap, label, alt, title, sub):
    return (f'<figure class="sh" data-line="coll" data-slug="{slug}" data-colour="{colour}" data-hex="{hexc}" data-guide="{guide}" '
            f'data-text="{text}" hidden><button type="button" class="sh-img" data-front="{CDN}{front}" data-sleeve="{CDN}{sleeve}" '
            f'data-back="{CDN}{back}" data-cap="{cap}" aria-label="{label}"><img src="{CDN}{front}&width=600" width="600" height="600" '
            f'loading="lazy" decoding="async" alt="{alt}"></button><figcaption><span class="dz-row"><span class="dz-t">{title}</span></span>'
            f'<span class="dz-s">{sub} · <a href="{guide}">the page</a></span></figcaption></figure>')


NEW.update({
    'jackets': cdn_tile('jackets', 'windbreaker · anorak', '#212327', '/jackets/',
                        'The DS mark on a windbreaker and a packable anorak, for the boat ride home.',
                        'unisex-basic-windbreaker-black-front-6b03be372393d.jpg?v=1795753324',
                        'unisex-basic-windbreaker-navy-front-6b03be3723dac.jpg?v=1795753099',
                        'unisex-champion-packable-anorak-black-front-6b03bd5508355.jpg?v=1795753298',
                        'Jackets · the collection', 'Open the jackets',
                        'The Mark windbreaker in black, the DS mark on the chest (Printful mockup)', 'Jackets', 'the DS mark, embroidered'),
    'stickers': cdn_tile('stickers', 'UV achievement stickers', '#C8202A', '/stickers/',
                         'Achievement Unlocked: UV stickers for the things every diver earns, three to a sheet or one at a time.',
                         'achievement-freshly-certified.jpg?v=1794624492', 'achievement-not-on-my-watch.jpg?v=1794624492',
                         'achievement-freshly-certified.jpg?v=1794624492',
                         'Stickers · the collection', 'Open the stickers',
                         'The Freshly Certified achievement sticker', 'Stickers', 'in stock, three to a sheet'),
    'towels': cdn_tile('towels', 'Water Hazard · 16 × 24 in', '#1F2A43', '/towels/',
                       'Water Hazard hanging hand towels, grommet and ring included: hang one on the boat rail or the golf bag.',
                       'golf-towel-16x24-front-6b031feb9da8d.jpg?v=1795751833', 'golf-towel-16x24-front-6b032052e4070.jpg?v=1795753298',
                       'golf-towel-16x24-back-6b03a16108714_ef435a2a-3c06-4040-a8b0-e67a68baa5b7.jpg?v=1795751833',
                       'Hand towels · the collection', 'Open the hand towels',
                       'The Dive Boat Bingo hanging hand towel (Printful mockup)', 'Hand towels', 'Water Hazard, with ring'),
    'custom': cdn_tile('custom', 'your port · your name', '#1F2A43', '/custom/',
                       'Make it yours: your home port on a cap, your name and dive site on a tee.',
                       'hp-cap-your-port-front.jpg?v=1795752456', 'cap-dark-home-port-front.jpg?v=1795752411',
                       'hd-black-bart-plates-front_5fee6a7c-5485-46fd-b6be-9349046d3f23.webp?v=1795752423',
                       'Custom · make it yours', 'Open the custom pieces',
                       'The Home Port cap: dive flag, your port name and coordinates (mockup)', 'Custom', 'made to order'),
})
NEW.update({
    'beach-towels': cdn_tile('beach-towels', 'illusions · 36 × 72 in', '#2A6F8F', f'{SHOP}/collections/beach-towels',
                             'Full-size beach towels printed edge to edge: lay one down and the sand turns into a maze.',
                             'beach-towel-white-36x72-front-6b074bb077467.jpg?v=1795753764',
                             'beach-towel-white-36x72-flat-6b074bb076b21.jpg?v=1795753503',
                             'beach-towel-white-36x72-product-details-6b074bb07718f.jpg?v=1795753370',
                             'Beach towels · the collection', 'Open the beach towels',
                             'The Hyper Maze beach towel (Printful mockup)', 'Beach towels', '36 × 72 in, $59'),
    'woven': cdn_tile('woven', 'woven · 12 designs', '#0E1B33', f'{SHOP}/collections/woven-home',
                      'Woven blankets and pillows in twelve house designs, from Argyle to Diver Down, or the set of all three.',
                      'ds-woven-24-blanket-50x60.jpg', 'ds-woven-24-pillow-a-woven.jpg', 'ds-woven-24-set.jpg',
                      'Blankets &amp; pillows · the collection', 'Open the blankets and pillows',
                      'The Argyle woven blanket with the DS octopus mark (woven preview)', 'Blankets &amp; pillows', 'woven, not printed'),
})
for _k in ('beach-towels', 'woven'):  # these two live on the shop, not on a site page
    NEW[_k] = NEW[_k].replace('">the page</a>', '">the shop</a>').replace('.jpg&width=600', '.jpg?width=600')
# House Colors (Eric 3 Dec 20:54 "Add them"): after Hand towels, opens its section on /towels/
NEW['house-colors'] = cdn_tile('house-colors', '12 designs · $28', '#1F2A43', '/towels/#house-colors',
                               'The brand hand towels: Doolittle Scuba in navy, white and red, from Breton Stripe to the diver-down flag.',
                               'golf-towel-16x24-front-6b105e3e950c2.jpg?v=1796306938', 'golf-towel-16x24-front-6b105eb78fd7f.jpg?v=1796306938',
                               'golf-towel-16x24-front-6b10624629d26.jpg?v=1796306939',
                               'House Colors · the collection', 'Open the House Colors towels',
                               'The Breton Stripe hand towel: navy stripes, the seal and a rope border (Printful mockup)', 'House Colors', 'navy, white and red')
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
