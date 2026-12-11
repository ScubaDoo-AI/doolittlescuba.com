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
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOP = 'https://shop.doolittlescuba.com'
# 3 Dec 2026 (Eric: "bring website into alignment with the shop"): the shop's deck, tab for tab — the gear after Organic
# (Jackets, Rash guards, Stickers, Hand towels, Custom), then off topic with 1N73LL1G3NC3 before Off-World. Caps stays
# after Surface Interval, where the shop's collection-page deck has it.
# 4 Dec 2026 (Eric 10:25 "bigger yet apparel and goods"): apparel first (lines, gear, custom, off topic), then goods.
ORDER = ['pairs', 'signature', 'certified-ish', 'aquatic', 'caps', 'masks', 'organic', 'rash-guards', 'swim', 'custom', 'towels',
         'woven', 'body-pillows', 'bags', 'luggage', 'stickers', 'n73', 'off-world']  # 4 Dec 2026 21:20: swim after rash guards, body pillows after blankets & pillows
# 4 Dec 2026 (Eric 10:39 "apparel with a drop down, next goods ... then off topic"; two rows, no dropdown): each tile
# belongs to a group, and the deck's line bar (Apparel / Goods / Off topic) shows one group at a time, as on the shop.
GROUPS = [('apparel', 'Apparel'), ('goods', 'Goods'), ('offtopic', 'Off topic')]
GROUP_OF = {'towels': 'goods', 'woven': 'goods', 'body-pillows': 'goods', 'bags': 'goods', 'luggage': 'goods', 'stickers': 'goods', 'n73': 'offtopic', 'off-world': 'offtopic'}
# 3 Dec 2026 (Eric 11:50/11:52): Hand towels, Beach towels, Blankets & pillows, then Stickers, then Custom, as on the shop.
STORIES = ['line-plates-h', 'line-cert-h', 'line-aquatic-h', 'line-n73-h', 'line-offworld-h']


def tile(slug, colour, hexc, guide, text, img, cap, label, alt, title, sub, link):
    return (f'<figure class="sh" data-line="coll" data-slug="{slug}" data-colour="{colour}" data-hex="{hexc}" data-guide="{guide}" '
            f'data-text="{text}" hidden><button type="button" class="sh-img" data-front="{img}.webp" data-sleeve="{img}-side.webp" '
            f'data-back="{img}-back.webp" data-cap="{cap}" aria-label="{label}"><img src="{img}-t.webp" width="600" height="600" '
            f'loading="lazy" decoding="async" alt="{alt}"></button><figcaption><span class="dz-row"><span class="dz-t">{title}</span></span>'
            f'<span class="dz-s">{sub} · {link}</span></figcaption></figure>')


NEW = {
    'pairs': tile('pairs', '56 pairs · from $72', '#122A55', f'{SHOP}/collections/pairs',
                  'A site cap with the Signature Series tee of the same site, light or dark, regular or organic: $72 the pair, $77 in organic cotton.',
                  '/img/pairs/tile-black-bart-dark', 'Cap &amp; tee pairs · the collection', 'Open the cap and tee pairs',
                  'The Black Bart pair: the dark tee with the site flag on the chest beside the navy Black Bart cap (Printful mockups)',
                  'Cap &amp; tee pairs', '14 sites, light or dark tee, regular or organic, from $72', f'<a href="{SHOP}/collections/pairs">the shop</a>'),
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
    'towels': cdn_tile('towels', 'hand · beach blanket', '#1F2A43', '/towels/',
                       'Hanging hand towels for the dive boat (Water Hazard, House Colors) and soft 36 × 72 in beach blanket towels.',
                       'golf-towel-16x24-front-6b031feb9da8d.jpg?v=1795751833', 'golf-towel-16x24-front-6b105e3e950c2.jpg?v=1796306938',
                       'golf-towel-16x24-front-6b105eb78fd7f.jpg?v=1796306938',
                       'Towels · the collection', 'Open the towels',
                       'The Dive Boat Bingo hanging hand towel (Printful mockup)', 'Towels', 'hand towels · beach blanket towels'),
    'custom': cdn_tile('custom', 'your port · your name', '#1F2A43', '/custom/',
                       'Make it yours: your home port on a cap, your name and dive site on a tee.',
                       'hp-cap-your-port-front.jpg?v=1795752456', 'cap-dark-home-port-front.jpg?v=1795752411',
                       'hd-black-bart-plates-front_5fee6a7c-5485-46fd-b6be-9349046d3f23.webp?v=1795752423',
                       'Custom · make it yours', 'Open the custom pieces',
                       'The Home Port cap: dive flag, your port name and coordinates (mockup)', 'Custom', 'made to order'),
})
NEW.update({
    'beach-towels': cdn_tile('beach-towels', 'illusions · 36 × 72 in', '#2A6F8F', f'{SHOP}/collections/beach-towels',
                             'Beach blanket towels, soft enough to stretch out on and printed edge to edge: lay one down and the sand turns into a maze.',
                             'beach-towel-white-36x72-front-6b074bb077467.jpg?v=1795753764',
                             'beach-towel-white-36x72-flat-6b074bb076b21.jpg?v=1795753503',
                             'beach-towel-white-36x72-product-details-6b074bb07718f.jpg?v=1795753370',
                             'Beach blanket towels · the collection', 'Open the beach blanket towels',
                             'The Hyper Maze beach blanket towel (Printful mockup)', 'Beach blanket towels', '36 × 72 in, soft, $59'),
    'woven': cdn_tile('woven', 'woven · 12 designs', '#0E1B33', '/blankets-pillows/',
                      'Woven blankets and pillows in twelve house designs, from Argyle to Diver Down, or the set of all three.',
                      'ds-woven-24-blanket-50x60.jpg', 'ds-woven-24-pillow-a-woven.jpg', 'ds-woven-24-set.jpg',
                      'Blankets &amp; pillows · the collection', 'Open the blankets and pillows',
                      'The Argyle woven blanket with the DS octopus mark (woven preview)', 'Blankets &amp; pillows', 'woven, not printed'),
})
# 4 Dec 2026 21:20 (Eric: "Add these and beach blankets and body pillows to DoolittleScuba.com"): the swim pairs and the body pillows
NEW.update({
    'swim': cdn_tile('swim', '41 pairs · one-piece · bikinis · trunks · board shorts', '#122A55', '/swim/',
                     'His and hers swim: a one-piece or a bikini for her, swim trunks or board shorts for him, in patterns that belong together without matching.',
                     'all-over-print-one-piece-swimsuit-white-front-6b1316db15554.jpg?v=1796429052', 'all-over-print-recycled-swim-trunks-white-front-6b13177b978fd.jpg?v=1796428021', 'all-over-print-mens-board-shorts-black-front-6b13192bc3901.jpg?v=1796428021',
                     'His &amp; hers swim · the collection', 'Open the swim pairs',
                     'The Mermaid Treasury one-piece swimsuit, half of the Plunder &amp; Pearl pair (Printful mockup)', 'His &amp; hers swim', '41 pairs, from $49'),
    'body-pillows': cdn_tile('body-pillows', '22 designs · 20 × 54 in', '#122A55', '/body-pillows/',
                             'Body pillows printed on both sides: a manatee, a whale shark, an octopus, a scuba tank and a mermaid tail, 54 inches long.',
                             'ds-bp-01-front-back.jpg?v=1796436058', 'ds-bp-09-front-back.jpg?v=1796436058', 'ds-bp-22-front-back.jpg?v=1796408734',
                             'Body pillows · the collection', 'Open the body pillows',
                             'The West Indian Manatee body pillow, front above back (preview)', 'Body pillows', '20 × 54 in, two-sided'),
})
# 8 Dec 2026 (Eric: the backpack "should be Storage ... maybe just a bags tab"): Bags, after the body pillows
NEW['bags'] = cdn_tile('bags', 'backpack · 3 colours', '#122A55', '/bags/',
                       'Bags, embroidered to order. First in: an Under Armour backpack with the DS mark, name and tagline stitched on the front.',
                       'under-armour-backpack-black-front-6b07a133544ab.jpg?v=1795753854', 'under-armour-backpack-black-right-front-6b07a13354522.jpg?v=1795753795',
                       'under-armour-backpack-black-back-6b07a13352822.jpg?v=1795753514',
                       'Bags · the collection', 'Open the bags',
                       'The Doolittle Scuba Under Armour backpack in Black, front (mockup)', 'Bags', 'backpack, $98')
# 8 Dec 2026 (Eric: the DS-LC handoff, "Own page under Goods"): Luggage covers, after Bags; images on the site, not the CDN
NEW['luggage'] = ('<figure class="sh" data-line="coll" data-slug="luggage" data-colour="50 designs · S to XL" data-hex="#122A55" data-guide="/luggage-covers/" '
                  'data-text="Stretch luggage covers for the dive bag that always comes out last: a live specimen crate, a 49.9 lb heavy tag, a security scan with one undeclared octopus." hidden>'
                  '<button type="button" class="sh-img" data-front="/img/lc/ds-lc-01-cover.webp" data-sleeve="/img/lc/ds-lc-07-front-back.webp" data-back="/img/lc/ds-lc-33-front-back.webp" '
                  'data-cap="Luggage covers · the collection" aria-label="Open the luggage covers"><img src="/img/lc/ds-lc-01-cover-t.webp" width="600" height="600" '
                  'loading="lazy" decoding="async" alt="The Live Specimen luggage cover on a suitcase (mockup)"></button><figcaption><span class="dz-row"><span class="dz-t">Luggage covers</span></span>'
                  '<span class="dz-s">50 designs, S to XL · <a href="/luggage-covers/">the page</a></span></figcaption></figure>')
# 11 Dec 2026 (Eric: "Add these masks and balaclavas to the shop and website as coming soon"): Masks, after Caps
NEW['masks'] = ('<figure class="sh" data-line="coll" data-slug="masks" data-colour="13 mesh masks · 6 balaclavas" data-hex="#122A55" data-guide="/masks/" '
                'data-text="Sea characters to pull over your head: a merman king, a siren, an admiral, pirates and the keeper of the locker, on mesh face masks and balaclavas. Coming soon." hidden>'
                '<button type="button" class="sh-img" data-front="/img/masks/ds-mask-01-front-back.webp" data-sleeve="/img/masks/ds-mask-15-front-back.webp" data-back="/img/masks/ds-bal-11-front-back.webp" '
                'data-cap="Masks · the collection" aria-label="Open the masks"><img src="/img/masks/ds-mask-01-front-back-t.webp" width="800" height="600" '
                'loading="lazy" decoding="async" alt="The Merman King mesh face mask: the front beside the back"></button><figcaption><span class="dz-row"><span class="dz-t">Masks</span></span>'
                '<span class="dz-s">coming soon · <a href="/masks/">the page</a></span></figcaption></figure>')
for _k in ('beach-towels', 'woven'):  # their image files carry no ?v=, so the width is the first query part
    NEW[_k] = NEW[_k].replace('.jpg&width=600', '.jpg?width=600')
NEW['beach-towels'] = NEW['beach-towels'].replace('">the page</a>', '">the shop</a>')  # still on the shop only (woven has /blankets-pillows/ since 8 Dec 2026)
# House Colors had its own tile 3 Dec; 4 Dec ("House Colors hand towels should be under the towels tab") it is part of
# the Hand towels tile.
# the cap images are named -front / -left / -back, not the tile's '' / -side / -back
NEW['caps'] = (NEW['caps'].replace('cap-dark-black-bart.webp', 'cap-dark-black-bart-front.webp')
               .replace('cap-dark-black-bart-side.webp', 'cap-dark-black-bart-left.webp')
               .replace('cap-dark-black-bart-t.webp', 'cap-dark-black-bart-front-t.webp'))


# tiles rebuilt from NEW even when the page already has them, and tiles taken off the deck
REPLACE = {'towels', 'beach-towels', 'swim', 'body-pillows', 'luggage'}  # beach-towels: 4 Dec, renamed beach blanket towels  # 4 Dec 2026: Hand towels tile now covers Water Hazard and House Colors
DROP = {'house-colors', 'beach-towels', 'jackets'}  # jackets: 9 Dec 2026, both retired (anorak sample failed), off the site until one passes  # beach-towels: 4 Dec 10:24, under the one Towels tile  # 4 Dec 2026: under the Hand towels tile


def main():
    p = os.path.join(ROOT, 'index.html'); s = open(p, encoding='utf-8').read()
    m = re.search(r'(<div class="sh-grid" id="co-grid">)(.*?)(</div>\s*<div class="lines">)', s, re.S)
    tiles = {re.search(r'data-slug="([^"]+)"', f).group(1): f
             for f in re.findall(r'<figure class="sh" data-line="(?:coll|apparel|goods|offtopic)".*?</figure>', m.group(2), re.S)}
    for k, v in NEW.items():
        if k in REPLACE:
            tiles[k] = v
        else:
            tiles.setdefault(k, v)
    for k in DROP:
        tiles.pop(k, None)
    rest = [k for k in tiles if k not in ORDER]
    def grouped(k):
        return re.sub(r'data-line="[^"]*"', f'data-line="{GROUP_OF.get(k, "apparel")}"', tiles[k], count=1)
    grid = ''.join(grouped(k) for k in ORDER + rest if k in tiles)
    s = s[:m.start(2)] + grid + s[m.end(2):]
    lines = ', '.join(f"['{k}','{v}']" for k, v in GROUPS)
    steps = ', '.join(f'{k}:64' for k, _ in GROUPS)
    # item counts on the bar (js/counts.json from tools/site_counts.py; bundles excluded), else the number of tiles
    cp = os.path.join(ROOT, 'js', 'counts.json')
    cnt = json.load(open(cp)) if os.path.exists(cp) else {}
    counts = ', '.join(f'{k}:{cnt[k]}' for k, _ in GROUPS if cnt.get(k) is not None)
    s = re.sub(r"lines:\[\[.*?\]\], step:\{[^}]*\}, noun:'collection', bar:(?:false|true),(?: counts:\{[^}]*\},)?",
               f"lines:[{lines}], step:{{{steps}}}, noun:'collection', bar:true, counts:{{{counts}}},", s, count=1)

    m = re.search(r'(<div class="lines">\s*)(.*?)(\s*</div>\s*<form class="find")', s, re.S)
    arts = re.findall(r'<article class="line" aria-labelledby="([^"]+)">.*?</article>', m.group(2), re.S)
    bodies = dict(zip(arts, re.findall(r'<article class="line".*?</article>', m.group(2), re.S)))
    order = [a for a in STORIES if a in bodies] + [a for a in arts if a not in STORIES]
    s = s[:m.start(2)] + '\n        '.join(bodies[a] for a in order) + s[m.end(2):]
    open(p, 'w', encoding='utf-8').write(s)
    print('index.html: collections deck', ' · '.join(k for k in ORDER + rest if k in tiles))


if __name__ == '__main__':
    main()
