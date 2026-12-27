"""Widen the site search (js/designs.json) to every item on the site, and give every result its product description.

1. Adds the items that are not art designs: the caps, beanie and visor (/caps/), the sticker packs and singles
   (/stickers/), the hand towels (/towels/), the brand page (/brand/) and the organic editions (/organic/).
   Each is read from the cards on its page; results link to <page>#d-<slug>, which opens or marks that card
   (js/deck.js: deck pages open the card; other pages scroll to it and outline it).
2. Appends each result's Shopify product description (tools/search_descriptors.json, a snapshot of the store's
   descriptions keyed by handle) to its search words, so a word anywhere in the copy finds the item.

Idempotent: entries it added carry "x":1 and are rebuilt; descriptor text sits after a "‖" marker and is replaced.
Run after tools/line_pages.py and tools/rashguards_page.py (both rewrite js/designs.json); line_pages.py calls it.
Refresh the snapshot when descriptions change:  python3 tools/search_extra.py --snapshot  (needs network; Storefront API).
"""
import html, json, os, re, sys

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDX = f'{SITE}/js/designs.json'
DESC = f'{SITE}/tools/search_descriptors.json'
MARK = ' ‖ '
MAXTXT = 900


def clean(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()


def snapshot():
    import urllib.request
    url = 'https://shop.doolittlescuba.com/api/2026-10/graphql.json'
    tok = 'b048eedb23178c86ccff32db1f44d1f8'  # public Storefront token (it is in the site's own cart code)
    q = ('query($c:String){ products(first:100, after:$c){ pageInfo{hasNextPage endCursor} nodes{ handle title productType '
         'descriptionHtml variants(first:100){ nodes{ sku } } } } }')
    out, c = {}, None
    while True:
        req = urllib.request.Request(url, data=json.dumps({'query': q, 'variables': {'c': c}}).encode(),
                                     headers={'Content-Type': 'application/json', 'X-Shopify-Storefront-Access-Token': tok})
        d = json.load(urllib.request.urlopen(req))['data']['products']
        for p in d['nodes']:
            h = re.sub(r'<a [^>]*>(.*?)</a>', r'\1', p['descriptionHtml'])
            lines = [clean(x) for x in re.split(r'</(?:p|li)>', h)]
            lines = [x for x in lines if x and not re.match(r'^(Site guide|Stuck\?|Make it yours|Photos are mockups)', x)]
            out[p['handle']] = dict(title=p['title'], type=p['productType'],
                                    skus=sorted({v['sku'] for v in p['variants']['nodes'] if v['sku']}), text=' '.join(lines))
        if not d['pageInfo']['hasNextPage']:
            break
        c = d['pageInfo']['endCursor']
    json.dump(out, open(DESC, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('snapshot', len(out), 'products')


def figures(page, pattern=r'<figure class="sh[^"]*"[^>]*data-slug="[^"]+"[^>]*>.*?</figure>'):
    s = open(f'{SITE}/{page}/index.html', encoding='utf-8').read()
    return re.findall(pattern, s, re.S)


def attr(f, name):
    m = re.search(name + r'="([^"]*)"', f)
    return html.unescape(m.group(1)) if m else ''


def inner(f, cls):
    m = re.search(r'<span class="' + cls + r'">(.*?)</span>', f, re.S)
    return clean(m.group(1)) if m else ''


def main():
    D = json.load(open(DESC, encoding='utf-8')) if os.path.exists(DESC) else {}
    by_title = {v['title'].lower(): k for k, v in D.items()}

    def find_product(buy):
        """A card's data-buy: 'H-<handle>' or a SKU stem such as DS-THI-TO / DS-STK-A-OWD."""
        if not buy:
            return None
        if buy.startswith('H-') and buy[2:] in D:
            return buy[2:]
        for h, v in D.items():
            if any(s == buy or s.startswith(buy + '-') for s in v['skus']):
                return h
        return None

    idx = [x for x in json.load(open(IDX, encoding='utf-8')) if not x.get('x')]
    extra = []

    def add(slug, name, sub, line, page, thumb, words, handle):
        extra.append(dict(slug=slug, name=name, sub=sub, line=line, page=page, thumb=thumb, status='available',
                          q=clean(' '.join([name, sub, words])).lower(), x=1, h=handle or ''))

    # caps, beanie, visor
    for f in figures('caps'):
        name, sub = inner(f, 'dz-t'), inner(f, 'dz-s')
        add(attr(f, 'data-slug'), name, sub, 'Caps & beanies', '/caps/', attr(f, 'src'),
            ' '.join([attr(f, 'alt'), attr(f, 'data-cap'), attr(f, 'data-colour'), 'hat cap']), find_product(attr(f, 'data-buy')))
    # sticker packs (deck figures) and singles
    for f in figures('stickers'):
        name, sub = inner(f, 'dz-t'), inner(f, 'dz-s')
        add(attr(f, 'data-slug'), name + ' sticker pack', sub, 'Stickers', '/stickers/', attr(f, 'src'),
            ' '.join([attr(f, 'alt'), attr(f, 'data-cap'), 'sticker pack']), find_product(attr(f, 'data-buy')))
    for f in figures('stickers', r'<figure class="sh sk"[^>]*>.*?</figure>'):
        slug = attr(f, 'data-umami-event-sticker')
        if not slug:
            continue
        name, sub = inner(f, 'dz-t'), inner(f, 'dz-s')
        add(slug, name + ' sticker', sub, 'Stickers', '/stickers/', attr(f, 'src'),
            ' '.join([attr(f, 'alt'), attr(f, 'data-cap'), 'sticker']), find_product(attr(f, 'data-buy')))
    # hand towels
    for f in figures('towels'):
        name, sub = inner(f, 'dz-t'), inner(f, 'dz-s')
        if attr(f, 'data-line') == 'beach-blanket':  # 4 Dec 2026: beach blanket towels on /towels/
            add(attr(f, 'data-slug'), name, 'Beach blanket towel', 'Beach blanket towels', '/towels/', attr(f, 'src'),
                ' '.join([sub, attr(f, 'alt'), attr(f, 'data-cap'), attr(f, 'data-code'), 'beach blanket towel illusion']), None)
            continue
        if attr(f, 'data-line') == 'dive-seek':  # 16 Dec 2026: Dive & Seek seek-and-find beach towels on /towels/ (coming soon)
            add(attr(f, 'data-slug'), 'Dive & Seek™: ' + name, 'Seek-and-find beach towel · coming soon', 'Dive & Seek™ beach towels', '/towels/#dive-and-seek', attr(f, 'src'),
                ' '.join([sub, attr(f, 'alt'), attr(f, 'data-cap'), attr(f, 'data-code'), 'dive and seek seek-and-find hidden object beach towel']), None)
            continue
        if attr(f, 'data-line') == 'coastal-map':  # 16 Dec 2026: coastal map beach towels (Satellite + Night Lights) on /towels/ (coming soon)
            add(attr(f, 'data-slug'), name + ' coastal map beach towel', 'Coastal map beach towel · coming soon', 'Coastal map beach towels', '/towels/#coastal-map-towels', attr(f, 'src'),
                ' '.join([sub, attr(f, 'alt'), attr(f, 'data-cap'), attr(f, 'data-code'), 'coastal map satellite night lights beach towel']), None)
            continue
        if attr(f, 'data-line') == 'signature-beach':  # 16 Dec 2026: Signature Series beach towels on /towels/ (coming soon)
            add(attr(f, 'data-slug'), name + ' beach towel', 'Signature Series beach towel · coming soon', 'Signature Series beach towels', '/towels/#signature-beach-towels', attr(f, 'src'),
                ' '.join([sub, attr(f, 'alt'), attr(f, 'data-cap'), attr(f, 'data-code'), 'signature series beach towel dive site map']), None)
            continue
        series = 'House Colors' if attr(f, 'data-line') == 'house-colors' else 'Water Hazard'  # 3 Dec 2026: House Colors on /towels/
        add(attr(f, 'data-slug'), name, series + ' hand towel', 'Hand towels', '/towels/', attr(f, 'src'),
            ' '.join([sub, attr(f, 'alt'), attr(f, 'data-cap'), attr(f, 'data-code'), series, 'towel']), find_product(attr(f, 'data-buy')))
    # 4 Dec 2026: the swim pairs (/swim/) and the body pillows (/body-pillows/)
    if os.path.exists(f'{SITE}/swim/index.html'):
        for f in figures('swim'):
            name, sub = inner(f, 'dz-t'), inner(f, 'dz-s')
            garment = sub.split(' · ')[0]
            add(attr(f, 'data-slug'), f'{name} {garment.lower()}', 'His & hers swim · ' + inner(f, 'mono sw-who'), 'His & hers swim', '/swim/', attr(f, 'src'),
                ' '.join([sub, attr(f, 'alt'), attr(f, 'data-cap'), 'swim swimsuit swimwear bathing suit pair couple']), None)
    if os.path.exists(f'{SITE}/body-pillows/index.html'):
        for f in figures('body-pillows'):
            name, sub = inner(f, 'dz-t'), inner(f, 'dz-s')
            add(attr(f, 'data-slug'), name + ' body pillow', 'Body pillow · 20 × 54 in', 'Body pillows', '/body-pillows/', attr(f, 'src'),
                ' '.join([sub, attr(f, 'alt'), attr(f, 'data-cap'), attr(f, 'data-code'), 'body pillow']), None)
    # 8 Dec 2026: the woven blankets and pillows (/blankets-pillows/)
    if os.path.exists(f'{SITE}/blankets-pillows/index.html'):
        for f in figures('blankets-pillows'):
            piece, sub = inner(f, 'dz-t'), inner(f, 'dz-s')
            design = attr(f, 'data-cap').split(' woven ')[0]
            if attr(f, 'data-line') == 'woven-mazes':  # 20 Dec 2026: the maze blankets (live); the card title is the maze's name
                add(attr(f, 'data-slug'), f'{design} maze woven blanket', 'Woven · Maze blanket', 'Blankets & pillows', '/blankets-pillows/', attr(f, 'src'),
                    ' '.join([sub, attr(f, 'alt'), attr(f, 'data-cap'), attr(f, 'data-code'), 'woven blanket throw home maze puzzle labyrinth octopus']), find_product(attr(f, 'data-buy')))
                continue
            if attr(f, 'data-line') == 'woven-maps':  # 11 Dec 2026: the map blankets (live since 22 Dec); the card title is the map's name
                add(attr(f, 'data-slug'), f'{design} woven blanket, {inner(f, "mono wv-code")}', 'Woven · Map blanket', 'Blankets & pillows', '/blankets-pillows/', attr(f, 'src'),
                    ' '.join([sub, attr(f, 'alt'), attr(f, 'data-cap'), attr(f, 'data-code'), 'woven blanket throw home pirate treasure map']), find_product(attr(f, 'data-buy')))
                continue
            add(attr(f, 'data-slug'), f'{design} woven {piece.lower()}', 'Woven · ' + piece, 'Blankets & pillows', '/blankets-pillows/', attr(f, 'src'),
                ' '.join([sub, attr(f, 'alt'), attr(f, 'data-cap'), attr(f, 'data-code'), 'woven blanket pillow throw home']), find_product(attr(f, 'data-buy')))
    # 8 Dec 2026: the bags (/bags/), one card per colour
    if os.path.exists(f'{SITE}/bags/index.html'):
        for f in figures('bags'):
            code = attr(f, 'data-code')
            if code.startswith(('DS-GB-', 'DS-CD-')):  # 16 Dec 2026: printed gym bags and cylinder duffles (coming soon)
                gym = code.startswith('DS-GB-')
                name = inner(f, 'dz-t') + (' gym bag' if gym else ' cylinder duffle')
                add(attr(f, 'data-slug'), name, 'Bag · ' + ('gym bag, $48' if gym else 'cylinder duffle, $44'), 'Bags', '/bags/', attr(f, 'src'),
                    ' '.join([inner(f, 'dz-s'), attr(f, 'alt'), attr(f, 'data-cap'), code, 'bag duffel duffle gym bag barrel travel coming soon']), None)
                continue
            colour, sub = inner(f, 'dz-t'), inner(f, 'dz-s')
            name = attr(f, 'data-cap').split(' · ')[0]
            add(attr(f, 'data-slug'), f'{name} · {colour}', 'Bag · embroidered', 'Bags', '/bags/', attr(f, 'src'),
                ' '.join([sub, attr(f, 'alt'), attr(f, 'data-cap'), attr(f, 'data-code'), 'bag backpack rucksack pack storage luggage']), find_product(attr(f, 'data-buy')))
    # 22 Dec 2026: the brand page (/brand/, tools/brand_page.py): everything that carries only the marks
    for f in figures('brand'):
        name, sub, slug, line = inner(f, 'dz-t'), inner(f, 'dz-s'), attr(f, 'data-slug'), attr(f, 'data-line')
        cap, code, buy, kind = attr(f, 'data-cap'), attr(f, 'data-code'), attr(f, 'data-buy'), attr(f, 'data-kind')
        words = ' '.join([sub, attr(f, 'alt'), cap, attr(f, 'data-colour'), 'brand DS mark'])
        if line == 'org-hats':
            entry = (f"{cap.split(' · ')[0]} · organic {kind or 'cap'}", 'Organic · ' + attr(f, 'data-colour'), 'hat cap organic')
        elif line == 'house-colors':
            entry = (name, 'House Colors hand towel', code + ' towel')
        elif line == 'woven':
            entry = (f"{cap.split(' woven ')[0]} woven {name.lower()}", 'Woven · ' + name, code + ' woven blanket pillow throw home')
        elif line == 'bags':
            entry = (f"{cap.split(' · ')[0]} · {name}", 'Bag · embroidered', code + ' bag backpack rucksack pack storage luggage')
        elif line == 'polos':
            entry = ("Under Armour women's tech polo · " + name, 'Polo · S to 2XL', 'polo shirt embroidered under armour womens golf')
        elif slug.startswith('jacket-'):
            entry = (name or cap.split(' · ')[0], sub or attr(f, 'data-colour'), 'jacket windbreaker')
        elif 'data-sku="DS-PK' in f or code.startswith('DS-PK') or buy.startswith('DS-PK'):
            entry = (name + ' sticker pack', sub, 'sticker pack')
        else:
            entry = (name, sub, 'hat cap beanie visor')
        add(slug, entry[0], entry[1], 'The brand', '/brand/', attr(f, 'src'), words + ' ' + entry[2], find_product(buy))
    for f in figures('brand', r'<figure class="sh sk"[^>]*>.*?</figure>'):
        slug = attr(f, 'data-umami-event-sticker')
        if slug:
            add(slug, inner(f, 'dz-t') + ' sticker', inner(f, 'dz-s'), 'The brand', '/brand/', attr(f, 'src'),
                ' '.join([attr(f, 'alt'), attr(f, 'data-cap'), 'sticker brand DS mark']), find_product(attr(f, 'data-buy')))
    # 24 Dec 2026: the Coming soon page (/coming-soon/, tools/coming_soon_page.py): shown, not open for orders
    if os.path.exists(f'{SITE}/coming-soon/index.html'):
        for f in figures('coming-soon'):
            add(attr(f, 'data-slug'), attr(f, 'alt'), 'Coming soon', 'Coming soon', '/coming-soon/', attr(f, 'src'),
                ' '.join([inner(f, 'dz-s'), attr(f, 'data-line').replace('-', ' ')]), None)
    # 8 Dec 2026: the luggage covers (/luggage-covers/)
    if os.path.exists(f'{SITE}/luggage-covers/index.html'):
        for f in figures('luggage-covers'):
            name, sub = inner(f, 'dz-t'), inner(f, 'dz-s')
            add(attr(f, 'data-slug'), name + ' luggage cover', 'Luggage cover · S to XL', 'Luggage covers', '/luggage-covers/', attr(f, 'src'),
                ' '.join([sub, attr(f, 'alt'), attr(f, 'data-cap'), attr(f, 'data-code'), 'luggage cover suitcase bag travel']), None)
    # organic editions
    for f in figures('organic'):
        cap = attr(f, 'data-cap')
        base = cap.split(' · ')[0]
        kind = attr(f, 'data-kind') or 'tee'
        add(attr(f, 'data-slug'), f'{base} · organic {kind}', ' · '.join(cap.split(' · ')[2:]) or attr(f, 'data-colour'),
            'Organic', '/organic/', attr(f, 'src'), ' '.join([attr(f, 'alt'), attr(f, 'data-text'), 'organic eco']),
            find_product(attr(f, 'data-buy')))

    # descriptors for the art designs: the regular tee (and the dark one) for each design
    def design_handles(x):
        n, line = x['name'].lower(), x['line']
        want = []
        if line == 'Signature Series':
            want = [f'{n} — signature series tee', f'{n} — signature series dark tee']
        elif line == 'Certified-ish':
            want = [f'certified-ish — {n} tee', f'certified-ish dark — {n} tee']
        elif line == 'Off-World Hunt Club':
            want = [f'off-world hunt club — {n} tee', f'off-world hunt club dark — {n} tee']
        elif line == '1N73LL1G3NC3':
            want = [f'1n73ll1g3nc3 — {n} tee']
        elif line == 'Surface Interval':
            want = [t for t in by_title if t.startswith('surface interval') and t.endswith(f'— {n} tee')
                    and (x.get('sub', '').split(' \u00b7 ')[0].lower() in t)]
        elif line == 'Signature Series rash guards':
            site = re.sub(r'^the ', '', n.replace(' rash guard', ''))
            want = [f"{site} — signature series rash guard · men's long sleeve"]
        return [by_title[t] for t in want if t in by_title]

    for x in idx:
        x['q'] = x['q'].split(MARK)[0]
        hs = design_handles(x)
        txt = D[hs[0]]['text'][:MAXTXT] if hs else ''
        if txt:
            x['q'] += MARK + txt.lower()
    for x in extra:
        h = x.pop('h')
        if h and D.get(h) and x['line'] != 'Organic':  # organic editions share their design's copy; the design result carries it
            x['q'] += MARK + D[h]['text'][:MAXTXT].lower()

    seen = {x['slug'] for x in idx}
    extra = [x for x in extra if x['slug'] and x['slug'] not in seen]
    out = idx + extra
    json.dump(out, open(IDX, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    with_desc = sum(1 for x in out if MARK in x['q'])
    print(f'js/designs.json: {len(idx)} designs + {len(extra)} items = {len(out)}; {with_desc} with product descriptions')


if __name__ == '__main__':
    if '--snapshot' in sys.argv:
        snapshot()
    main()
