#!/usr/bin/env python3
"""The home page collections deck and the Shop menu, in the shop's order (30 Nov 2026).

3 Dec 2026: matched tab for tab to the shop's home deck (see ORDER).
The shop (shop.doolittlescuba.com) deck opens on Cap & tee pairs, then the shirt series, then Caps,
Organic, the gear, the off-topic lines, and The brand last (22 Dec 2026). The site follows it:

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
ORDER = ['pairs', 'signature', 'certified-ish', 'aquatic', 'caps', 'organic', 'rash-guards', 'swim', 'custom', 'towels',
         'woven', 'body-pillows', 'bags', 'luggage', 'stickers', 'n73', 'off-world',
         'brand-caps', 'brand-layers', 'brand-towels', 'brand-woven', 'brand-stickers']  # 22 Dec 2026: The brand, last (tools/brand_page.py)  # 4 Dec 2026 21:20: swim after rash guards, body pillows after blankets & pillows
# 4 Dec 2026 (Eric 10:39 "apparel with a drop down, next goods ... then off topic"; two rows, no dropdown): each tile
# belongs to a group, and the deck's line bar (Apparel / Goods / Off topic) shows one group at a time, as on the shop.
GROUPS = [('apparel', 'Apparel'), ('goods', 'Goods'), ('offtopic', 'Off topic'), ('brand', 'The brand')]
GROUP_OF = {'towels': 'goods', 'woven': 'goods', 'body-pillows': 'goods', 'bags': 'goods', 'luggage': 'goods', 'stickers': 'goods', 'n73': 'offtopic', 'off-world': 'offtopic',
            'brand-caps': 'brand', 'brand-layers': 'brand', 'brand-towels': 'brand', 'brand-woven': 'brand', 'brand-stickers': 'brand'}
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
    'caps': tile('caps', '14 sites · Home Port', '#7A7C7E', '/caps/',
                 'A cap for every site: the site across the front, the DS mark on the side, the tagline on the back.',
                 '/img/hats/pf/cap-dark-black-bart-front'.replace('-front', ''), 'Caps &amp; beanies · the collection', 'Open the caps',
                 'The Black Bart cap, navy Flexfit 6277: the site front embroidered across the front panels (Printful mockup)',
                 'Caps &amp; beanies', 'every site, embroidered', '<a href="/caps/">the page</a>'),
}
CDN = 'https://cdn.shopify.com/s/files/1/0787/3350/8794/files/'


def site_tile(slug, colour, hexc, guide, text, img, cap, label, alt, title, sub, side='', back=''):
    """A tile whose pictures are on the site: img is the path without .webp (its thumb ends in -t.webp)."""
    return (f'<figure class="sh" data-line="coll" data-slug="{slug}" data-colour="{colour}" data-hex="{hexc}" data-guide="{guide}" '
            f'data-text="{text}" hidden><button type="button" class="sh-img" data-front="{img}.webp" data-sleeve="{side or img}.webp" '
            f'data-back="{back or img}.webp" data-cap="{cap}" aria-label="{label}"><img src="{img}-t.webp" width="600" height="600" '
            f'loading="lazy" decoding="async" alt="{alt}"></button><figcaption><span class="dz-row"><span class="dz-t">{title}</span></span>'
            f'<span class="dz-s">{sub} · <a href="{guide}">the page</a></span></figcaption></figure>')


def cdn_tile(slug, colour, hexc, guide, text, front, sleeve, back, cap, label, alt, title, sub):
    """A tile whose pictures are in the shop's files; a name that starts with / is on the site instead."""
    front, sleeve, back = (u if u[0] == '/' else CDN + u for u in (front, sleeve, back))
    thumb = front if front[0] == '/' else front + '&width=600'
    return (f'<figure class="sh" data-line="coll" data-slug="{slug}" data-colour="{colour}" data-hex="{hexc}" data-guide="{guide}" '
            f'data-text="{text}" hidden><button type="button" class="sh-img" data-front="{front}" data-sleeve="{sleeve}" '
            f'data-back="{back}" data-cap="{cap}" aria-label="{label}"><img src="{thumb}" width="600" height="600" '
            f'loading="lazy" decoding="async" alt="{alt}"></button><figcaption><span class="dz-row"><span class="dz-t">{title}</span></span>'
            f'<span class="dz-s">{sub} · <a href="{guide}">the page</a></span></figcaption></figure>')


NEW.update({
    'jackets': cdn_tile('jackets', 'windbreaker · Black or Navy', '#212327', '/jackets/',
                        'The DS mark on a light windbreaker, for the boat ride home.',
                        'unisex-basic-windbreaker-black-front-6b03be372393d.jpg?v=1795753324',
                        'unisex-basic-windbreaker-navy-front-6b03be3723dac.jpg?v=1795753099',
                        'unisex-basic-windbreaker-black-front-6b03be372393d.jpg?v=1795753324',
                        'Jackets · the collection', 'Open the jackets',
                        'The Mark windbreaker in black, the DS mark on the chest (Printful mockup)', 'Jackets', 'windbreaker, $45'),
    'stickers': cdn_tile('stickers', 'UV achievement stickers', '#C8202A', '/stickers/',
                         'Achievement Unlocked: UV stickers for the things every diver earns, three to a sheet or one at a time.',
                         'achievement-freshly-certified.jpg?v=1794624492', 'achievement-not-on-my-watch.jpg?v=1794624492',
                         'achievement-freshly-certified.jpg?v=1794624492',
                         'Stickers · the collection', 'Open the stickers',
                         'The Freshly Certified achievement sticker', 'Stickers', 'in stock, three to a sheet'),
    'towels': site_tile('towels', 'hand · beach', '#1F2A43', '/towels/',
                        'Hanging hand towels for the dive boat (Water Hazard) and soft 36 × 72 in beach blanket towels.',
                        '/img/towels/dive-boat-bingo', 'Towels · the collection', 'Open the towels',
                        'The Dive Boat Bingo hanging hand towel', 'Towels', 'hand towels · beach blanket towels',
                        '/img/towels/mood-gauge', '/img/towels/todays-departures'),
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
    'woven': site_tile('woven', 'mazes · treasure maps', '#0E1B33', '/blankets-pillows/',
                       'Woven cotton blankets you can get lost in: eight mazes with one way to the octopus, and two treasure maps.',
                       '/img/woven/mazes/ds-maze-01-woven', 'Blankets · the collection', 'Open the blankets',
                       'The Classic maze woven blanket (woven preview)', 'Blankets', 'woven, not printed'),
})
# 4 Dec 2026 21:20 (Eric: "Add these and beach blankets and body pillows to DoolittleScuba.com"): the swim pairs and the body pillows
NEW.update({
    'swim': cdn_tile('swim', '53 sets · one-piece · bikinis · trunks · board shorts', '#122A55', '/swim/',
                     'His and hers swim: a one-piece or a bikini for her, swim trunks or board shorts for him, in patterns that belong together without matching.',
                     'all-over-print-one-piece-swimsuit-white-front-6b1316db15554.jpg?v=1796429052', 'all-over-print-recycled-swim-trunks-white-front-6b13177b978fd.jpg?v=1796428021', 'all-over-print-mens-board-shorts-black-front-6b13192bc3901.jpg?v=1796428021',
                     'His &amp; hers swim · the collection', 'Open the swim pairs',
                     'The Mermaid Treasury one-piece swimsuit, half of A Tale of Plunder &amp; Pearl (Printful mockup)', 'His &amp; hers swim', '53 sets, from $49'),
    'body-pillows': cdn_tile('body-pillows', '22 designs · 20 × 54 in', '#122A55', '/body-pillows/',
                             'Body pillows printed on both sides: a manatee, a whale shark, an octopus, a scuba tank and a mermaid tail, 54 inches long.',
                             '/img/body-pillows/ds-bp-01-front-back.webp', '/img/body-pillows/ds-bp-09-front-back.webp', '/img/body-pillows/ds-bp-22-front-back.webp',
                             'Body pillows · the collection', 'Open the body pillows',
                             'The West Indian Manatee body pillow, front above back (preview)', 'Body pillows', '20 × 54 in, two-sided'),
})
# 8 Dec 2026 (Eric: the backpack "should be Storage ... maybe just a bags tab"): Bags, after the body pillows
NEW['bags'] = site_tile('bags', '71 bags · gym, cylinder', '#122A55', '/bags/',
                        'Printed gym bags and cylinder duffles, coming soon: each one printed as the thing it is pretending to be.',
                        '/img/bags/ds-cd-101', 'Bags · the collection', 'Open the bags',
                        'The Live Specimen cylinder duffle (mockup)', 'Bags', 'gym bags and duffles, coming soon', back='/img/bags/ds-cd-01')
# 22 Dec 2026 (Eric: "Combine all brand only products into a separate set at the end", "in all locations"): The brand, last
NEW.update({
    'brand-caps': site_tile('brand-caps', 'caps · beanies · visor', '#212327', '/brand/#caps',
                            'The marks instead of a site: four brand caps in regular and organic, a plain-front cap, a dad hat, a visor and three beanies.',
                            '/img/hats/pf/cap-dark-the-mark-front', 'The brand · caps and beanies', 'Open the brand caps',
                            'The Mark cap, black Flexfit 6277: the DS mark embroidered on the front (Printful mockup)', 'Brand caps', 'caps, beanies, visor',
                            '/img/hats/pf/cap-dark-the-mark-left', '/img/hats/pf/cap-dark-the-mark-back'),
    'brand-layers': cdn_tile('brand-layers', 'polo · windbreaker · backpack', '#122A55', '/brand/#layers',
                             'One mark, stitched on: an Under Armour polo, a light windbreaker and an Under Armour backpack.',
                             'under-armour-backpack-black-front-6b07a133544ab.jpg?v=1795753854', 'womens-under-armour-tech-polo-black-front-6b117c6057b01.jpg?v=1796308706',
                             'unisex-basic-windbreaker-black-front-6b03be372393d.jpg?v=1795753324',
                             'The brand · polo, windbreaker and backpack', 'Open the polo, windbreaker and backpack',
                             'The Doolittle Scuba Under Armour backpack in Black, front (mockup)', 'Polo, windbreaker &amp; backpack', 'embroidered, from $45'),
    'brand-towels': cdn_tile('brand-towels', 'House Colors · 12 designs', '#1F2A43', '/brand/#house-colors',
                             'House Colors hanging hand towels in navy, white and red: stripes, tartan, argyle and the diver-down flag.',
                             'golf-towel-16x24-front-6b10624629d26.jpg?v=1796306939', 'golf-towel-16x24-front-6b105eb78fd7f.jpg?v=1796306938',
                             'golf-towel-16x24-front-6b105e3e950c2.jpg?v=1796306938',
                             'The brand · hand towels', 'Open the House Colors hand towels',
                             'The Argyle House Colors hanging hand towel (Printful mockup)', 'Brand hand towels', 'House Colors, $28'),
    'brand-woven': cdn_tile('brand-woven', 'woven · 12 designs', '#0E1B33', '/brand/#woven',
                            'Woven blankets and pillows in twelve house designs, from Argyle to Diver Down, or the set of all three.',
                            'ds-woven-24-blanket-50x60.jpg', 'ds-woven-24-pillow-a-woven.jpg', 'ds-woven-24-set.jpg',
                            'The brand · blankets and pillows', 'Open the brand blankets and pillows',
                            'The Argyle woven blanket with the DS octopus mark (woven preview)', 'Brand blankets &amp; pillows', 'woven, not printed'),
    'brand-stickers': site_tile('brand-stickers', '6 packs · 6 marks', '#C8202A', '/brand/#stickers',
                                'The marks as stickers: six packs of three and six singles, coming soon.',
                                '/img/packs/classic-trio', 'The brand · stickers', 'Open the brand stickers',
                                'The Classic Trio sticker pack: three DS marks on one sheet', 'Brand stickers', 'coming soon'),
})
# 8 Dec 2026 (Eric: the DS-LC handoff, "Own page under Goods"): Luggage covers, after Bags; images on the site, not the CDN
NEW['luggage'] = ('<figure class="sh" data-line="coll" data-slug="luggage" data-colour="50 designs · S to XL" data-hex="#122A55" data-guide="/luggage-covers/" '
                  'data-text="Stretch luggage covers for the dive bag that always comes out last: a live specimen crate, a 49.9 lb heavy tag, a security scan with one undeclared octopus." hidden>'
                  '<button type="button" class="sh-img" data-front="/img/lc/ds-lc-01-cover.webp" data-sleeve="/img/lc/ds-lc-07-front-back.webp" data-back="/img/lc/ds-lc-33-front-back.webp" '
                  'data-cap="Luggage covers · the collection" aria-label="Open the luggage covers"><img src="/img/lc/ds-lc-01-cover-t.webp" width="600" height="600" '
                  'loading="lazy" decoding="async" alt="The Live Specimen luggage cover on a suitcase (mockup)"></button><figcaption><span class="dz-row"><span class="dz-t">Luggage covers</span></span>'
                  '<span class="dz-s">50 designs, S to XL · <a href="/luggage-covers/">the page</a></span></figcaption></figure>')
for _k in ('beach-towels', 'brand-woven'):  # their image files carry no ?v=, so the width is the first query part
    NEW[_k] = NEW[_k].replace('.jpg&width=600', '.jpg?width=600')
NEW['beach-towels'] = NEW['beach-towels'].replace('">the page</a>', '">the shop</a>')  # still on the shop only 
# House Colors had its own tile 3 Dec; 4 Dec ("House Colors hand towels should be under the towels tab") it is part of
# the Hand towels tile.
# the cap images are named -front / -left / -back, not the tile's '' / -side / -back
NEW['caps'] = (NEW['caps'].replace('cap-dark-black-bart.webp', 'cap-dark-black-bart-front.webp')
               .replace('cap-dark-black-bart-side.webp', 'cap-dark-black-bart-left.webp')
               .replace('cap-dark-black-bart-t.webp', 'cap-dark-black-bart-front-t.webp'))


# tiles rebuilt from NEW even when the page already has them, and tiles taken off the deck
REPLACE = {'caps', 'bags', 'woven', 'towels', 'brand-caps', 'brand-layers', 'brand-towels', 'brand-woven', 'brand-stickers', 'beach-towels', 'swim', 'body-pillows', 'luggage'}  # beach-towels: 4 Dec, renamed beach blanket towels  # 4 Dec 2026: Hand towels tile now covers Water Hazard and House Colors
DROP = {'house-colors', 'beach-towels', 'jackets'}  # jackets: 22 Dec 2026, under The brand  # jackets back 13 Dec 2026: the windbreaker passed (the anorak stays off)  # beach-towels: 4 Dec 10:24, under the one Towels tile  # 4 Dec 2026: under the Hand towels tile


def main():
    p = os.path.join(ROOT, 'index.html'); s = open(p, encoding='utf-8').read()
    m = re.search(r'(<div class="sh-grid" id="co-grid">)(.*?)(</div>\s*<div class="lines">)', s, re.S)
    tiles = {re.search(r'data-slug="([^"]+)"', f).group(1): f
             for f in re.findall(r'<figure class="sh" data-line="(?:coll|apparel|goods|offtopic|brand)".*?</figure>', m.group(2), re.S)}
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

    # Start here draws no brand-only cap or sticker (22 Dec 2026)
    s = s.replace('{&quot;c&quot;:&quot;hats&quot;,', "{&quot;q&quot;:&quot;tag:&#x27;hat&#x27; AND NOT tag:&#x27;line:brand&#x27; AND NOT tag:&#x27;pair&#x27;&quot;,")
    s = s.replace('{&quot;c&quot;:&quot;stickers&quot;,', "{&quot;q&quot;:&quot;tag:&#x27;sticker&#x27; AND NOT tag:&#x27;line:brand&#x27;&quot;,")

    m = re.search(r'(<div class="lines">\s*)(.*?)(\s*</div>\s*<form class="find")', s, re.S)
    arts = re.findall(r'<article class="line" aria-labelledby="([^"]+)">.*?</article>', m.group(2), re.S)
    bodies = dict(zip(arts, re.findall(r'<article class="line".*?</article>', m.group(2), re.S)))
    order = [a for a in STORIES if a in bodies] + [a for a in arts if a not in STORIES]
    s = s[:m.start(2)] + '\n        '.join(bodies[a] for a in order) + s[m.end(2):]
    open(p, 'w', encoding='utf-8').write(s)
    print('index.html: collections deck', ' · '.join(k for k in ORDER + rest if k in tiles))


if __name__ == '__main__':
    main()
