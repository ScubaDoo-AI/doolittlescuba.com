#!/usr/bin/env python3
"""Item counts for DoolittleScuba.com (Eric, 4 Dec 2026: "list the number of items (x) next to each button and a total
number of items carried next to shop", "Bundles excluded" — bundles are combined items already counted in their lines).

Reads the Headless storefront with the PUBLIC Storefront token (as tools/catalog_map.py does) and writes js/counts.json:
  {"total": N, "apparel": N, "goods": N, "offtopic": N, "brand": N, "lines": {collection handle: N, ...}}
Bundles (tag pair: cap & tee pairs; tag woven-set: blanket + pillow sets) are left out of every number. The group
numbers come from the shop's Apparel / Goods / Off topic collections, so a product in two lines counts once. Brand-only
products (tags line:brand, line:house-colors) count only under "brand", and every other number leaves them out (22 Dec 2026).
tools/site_nav.py puts the total next to Shop; tools/home_collections.py puts the group numbers on the deck bar.
Run daily by .github/workflows/catalog-map.yml.
"""
import json, os, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catalog_map import TOKEN, API

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GROUPS = {'apparel': 'apparel', 'goods': 'goods', 'offtopic': 'off-topic'}
LINES = ['signature-series', 'certified-ish', 'aquatic-comic', 'hats', 'organic', 'jackets', 'rash-guards', 'custom',
         'his-and-hers-swim', 'towels', 'hand-towels', 'water-hazard', 'house-colors', 'beach-towels', 'woven-home', 'body-pillows', 'stickers',
         '1n73ll1g3nc3', 'off-world-hunt-club']
BUNDLE = {'pair', 'woven-set'}
BRAND = {'line:brand', 'line:house-colors'}
BRAND_ONLY = {'jackets', 'house-colors'}   # collections that hold nothing else


def gql(q, v):
    req = urllib.request.Request(API, json.dumps({'query': q, 'variables': v}).encode(),
                                 {'Content-Type': 'application/json', 'X-Shopify-Storefront-Access-Token': TOKEN})
    d = json.load(urllib.request.urlopen(req, timeout=60))
    if d.get('errors'): sys.exit(d['errors'])
    return d['data']


def handles(coll=None, brand=None):
    """Product ids (bundles left out) in a collection, or in the whole storefront; brand=True only the brand-only products,
    brand=False only the others."""
    out, after = set(), None
    while True:
        if coll:
            d = gql('query($h:String!,$a:String){ collection(handle:$h){ products(first:250, after:$a){ nodes{ id tags } pageInfo{ hasNextPage endCursor } } } }', {'h': coll, 'a': after})
            c = (d.get('collection') or {}).get('products')
            if c is None: return None
        else:
            c = gql('query($a:String){ products(first:250, after:$a){ nodes{ id tags } pageInfo{ hasNextPage endCursor } } }', {'a': after})['products']
        out |= {n['id'] for n in c['nodes'] if not BUNDLE & set(n['tags']) and brand in (None, bool(BRAND & set(n['tags'])))}
        if not c['pageInfo']['hasNextPage']: return out
        after = c['pageInfo']['endCursor']


def main():
    res = {'total': len(handles())}
    for k, h in GROUPS.items():
        s = handles(h, False); res[k] = len(s) if s is not None else None
    res['brand'] = len(handles(brand=True))
    res['lines'] = {}
    for h in LINES:
        s = handles(h, None if h in BRAND_ONLY else False)
        if s is not None: res['lines'][h] = len(s)
    open(os.path.join(ROOT, 'js', 'counts.json'), 'w').write(json.dumps(res, indent=1) + '\n')
    print('js/counts.json:', {k: v for k, v in res.items() if k != 'lines'})


if __name__ == '__main__':
    main()
