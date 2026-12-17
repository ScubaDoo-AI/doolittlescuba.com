#!/usr/bin/env python3
"""Certified-ish, any colour (Eric, 17 Dec 2026): "Certified-ish varied colors in sales and catalog however when
purchasing allow for any of the 16 colors"; then, of the listing options, "20 listings, all 16" (the Dark listings
archived, their links redirected).

  tools/ci_any_shopify.py hd                 # ci-any/raw/*.webp (Printful mockups) → ci-any/hd/*.jpg on the store wallpaper
  tools/ci_any_shopify.py dry                # read the 40 listings, write ci-any/shopify-plan.json, change nothing
  tools/ci_any_shopify.py apply              # productSet the 20 listings, archive the 20 Dark ones, add the redirects

Each of the 20 "Certified-ish — <design> tee" listings keeps its id, handle, title, tags (colour:/tone: replaced) and its
watermarked back-print preview, and gets Colour (16, the design's lead colour first) x Size (6) = 96 variants at
$40 S-XL / $43 2XL-3XL, SKU DS-<code>-T-<colour code>-<size> (tools/printful_certifiedish.any_plan), new copy and seven
pictures: lead colour back / front / side, the preview, second colour back / front / side.
Credentials as tools/aquatic_order.py (SHOPIFY_CLIENT_ID + SHOPIFY_CLIENT_SECRET, or SHOPIFY_TOKEN).
"""
import os, sys, json, re, glob, html
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
import printful_certifiedish as C

ANY = C.ANY
COL = {c['slug']: c for c in ANY['colours']}
RAW = 'https://raw.githubusercontent.com/ScubaDoo-AI/doolittlescuba.com/ci-any-colour/ci-any/hd/'
VIEWS = ('back', 'front', 'side')
VIEW_WORDS = {'back': 'back: the full design', 'front': 'front: the Certified Diver ~ish logo on the left chest',
              'side': 'side: the DS mark on the right sleeve'}


def hd():
    from PIL import Image
    import dark_bg as DB
    os.makedirs(os.path.join(ROOT, 'ci-any', 'hd'), exist_ok=True)
    n = 0
    for p in sorted(glob.glob(os.path.join(ROOT, 'ci-any', 'raw', '*.webp'))):
        out = os.path.join(ROOT, 'ci-any', 'hd', os.path.basename(p)[:-5] + '.jpg')
        if os.path.exists(out): continue
        im = Image.open(p).convert('RGBA')
        DB.place(im, *im.size).save(out, 'JPEG', quality=88, optimize=False, progressive=True)
        n += 1
    print('hd:', n, 'new')


def name_of(slug): return COL[slug]['name']


def copy(cur_html, d):
    """New description from the reviewed one: same lines, the shirt colour opened up to all 16."""
    lead, second = name_of(d['lead']), name_of(d['second'])
    ps = re.findall(r'<p>(.*?)</p>', cur_html, re.S)
    intro = re.sub(r', full back on an? [^.]+? tee\.', ', full back, printed on the shirt colour you pick.', ps[1])
    if intro == ps[1]: raise SystemExit(f"{d['code']}: colour sentence not found in {ps[1][:120]!r}")
    back = re.search(r'<li>\s*<strong>Back:</strong>(.*?)</li>', cur_html, re.S).group(1).strip()
    cert = re.search(r'back=(cert-[a-z-]+)', cur_html).group(1)
    mk = ('https://doolittlescuba.com/custom/#colour=' + d['lead'] + '&amp;back=' + cert
          + '&amp;bsize=full&amp;chest=none&amp;sleeve=dsmark&amp;spos=right')
    return (f'<p>{ps[0]}</p><p>{intro}</p><ul>\n'
            f'<li>\n<strong>Back:</strong> {back}</li>\n'
            '<li>\n<strong>Front:</strong> the Certified Diver ~ish logo on the left chest.</li>\n'
            '<li>\n<strong>Sleeve:</strong> the DS mark, along the arm hole.</li>\n'
            '<li>\n<strong>Shirt:</strong> Comfort Colors 1717, garment-dyed, in any of 16 colours. Water-based ink, printed to order: '
            'black on the light colours; white on Black, True Navy and Graphite; white with a navy accent on Red.</li>\n</ul>'
            f'<p>Photos are mockups on {lead} and {second}; the design preview is watermarked. '
            f'<a href="{mk}">Make it yours</a>: the design full front, your own line.</p>')


def seo(d):
    return (f"Certified-ish {d['name']} tee: the {d['name']} card divers earn, redrawn with a wink, full back on any of 16 "
            f"Comfort Colors 1717 shirt colours.")


def tags(cur, d):
    keep = [t for t in cur if not t.startswith(('colour:', 'tone:'))]
    return sorted(set(keep + ['colour:' + d['lead'], 'tone:light', 'tone:dark', 'any-colour']))


def colour_order(d):
    rest = [c['slug'] for c in ANY['colours'] if c['slug'] != d['lead']]
    return [d['lead']] + rest


def variants(d):
    by = {(p['colour_slug'], v['size']): v for p in C.any_plan() if p['code'] == d['code'] for v in p['variants']}
    out = []
    for slug in colour_order(d):
        for z in C.SIZES:
            v = by[(slug, z)]
            out.append({'optionValues': [{'optionName': 'Colour', 'name': name_of(slug)}, {'optionName': 'Size', 'name': z}],
                        'price': f"{v['price']:.2f}", 'sku': v['sku'], 'inventoryPolicy': 'DENY', 'taxable': True,
                        'inventoryItem': {'tracked': True, 'requiresShipping': True,
                                          'measurement': {'weight': {'value': 1, 'unit': 'POUNDS'}}}})
    return out


def files(d, preview_id):
    out = []
    for slug, first in ((d['lead'], True), (d['second'], False)):
        for v in VIEWS:
            fn = f"{d['code']}-{slug}-{v}.jpg"
            out.append({'originalSource': RAW + fn, 'contentType': 'IMAGE', 'filename': f"certified-ish-{C.handle(d['code'])[14:-4]}-{slug}-{v}.jpg",
                        'alt': f"Certified-ish {d['name']} tee in {name_of(slug)}, {VIEW_WORDS[v]} (Printful mockup)"})
        if first and preview_id: out.append({'id': preview_id})
    return out


Q = '''query($h: String!) { productByIdentifier(identifier: {handle: $h}) { id handle title status tags descriptionHtml
  media(first: 20) { nodes { id alt } } } }'''
SET = '''mutation($id: ID!, $input: ProductSetInput!) { productSet(identifier: {id: $id}, input: $input, synchronous: true) {
  product { id handle variantsCount { count } media(first: 10) { nodes { id alt status } } }
  userErrors { field message code } } }'''
ARCH = 'mutation($p: ProductUpdateInput!) { productUpdate(product: $p) { product { id status } userErrors { field message } } }'
RED = '''mutation($r: UrlRedirectInput!) { urlRedirectCreate(urlRedirect: $r) { urlRedirect { id path target } userErrors { field message code } } }'''


def main():
    mode = sys.argv[1]
    if mode == 'hd': return hd()
    import aquatic_order as AO
    plan, log = [], []
    for d in ANY['designs']:
        h = C.handle(d['code']); dh = h.replace('certified-ish-', 'certified-ish-dark-', 1)
        p = AO.shopify(Q, {'h': h})['productByIdentifier'] or sys.exit(f'no listing {h}')
        dk = AO.shopify(Q, {'h': dh})['productByIdentifier']
        prev = next((m['id'] for m in p['media']['nodes'] if 'watermarked preview' in (m['alt'] or '').lower()), None)
        for v in VIEWS:
            for slug in (d['lead'], d['second']):
                if not os.path.exists(os.path.join(ROOT, 'ci-any', 'hd', f"{d['code']}-{slug}-{v}.jpg")): sys.exit(f"missing picture {d['code']}-{slug}-{v}")
        inp = {'descriptionHtml': copy(p['descriptionHtml'], d), 'seo': {'description': seo(d)}, 'tags': tags(p['tags'], d),
               'productOptions': [{'name': 'Colour', 'position': 1, 'values': [{'name': name_of(s)} for s in colour_order(d)]},
                                  {'name': 'Size', 'position': 2, 'values': [{'name': z} for z in C.SIZES]}],
               'variants': variants(d), 'files': files(d, prev)}
        plan.append({'code': d['code'], 'id': p['id'], 'handle': h, 'preview': prev, 'dark': dk and {'id': dk['id'], 'handle': dk['handle'], 'status': dk['status']},
                     'input': {k: v for k, v in inp.items() if k != 'variants'}, 'variants': len(inp['variants']),
                     'skus': [inp['variants'][0]['sku'], inp['variants'][-1]['sku']]})
        if mode == 'apply':
            r = AO.shopify(SET, {'id': p['id'], 'input': inp})['productSet']
            ok = not r['userErrors']
            log.append({'code': d['code'], 'set': r['userErrors'] or r['product']['variantsCount']})
            print(d['code'], 'productSet', 'OK' if ok else 'FAILED', json.dumps(r['userErrors'] or r['product']['variantsCount']), flush=True)
            if not ok: continue
            if dk and dk['status'] != 'ARCHIVED':
                a = AO.shopify(ARCH, {'p': {'id': dk['id'], 'status': 'ARCHIVED'}})['productUpdate']
                print(d['code'], 'dark archived', json.dumps(a['userErrors'] or a['product']['status']), flush=True)
            if dk:
                rr = AO.shopify(RED, {'r': {'path': '/products/' + dk['handle'], 'target': '/products/' + h}})['urlRedirectCreate']
                print(d['code'], 'redirect', json.dumps(rr['userErrors'] or [rr['urlRedirect']['path'], rr['urlRedirect']['target']]), flush=True)
    os.makedirs(os.path.join(ROOT, 'ci-any'), exist_ok=True)
    json.dump(plan, open(os.path.join(ROOT, 'ci-any', 'shopify-plan.json'), 'w'), indent=1, ensure_ascii=False)
    print(mode, 'done:', len(plan), 'listings')


if __name__ == '__main__':
    main()
