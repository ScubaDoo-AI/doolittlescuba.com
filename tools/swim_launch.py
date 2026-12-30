#!/usr/bin/env python3
"""The swim launch (Eric, 23 Dec 2026: "Launch the bathing suits"). Swim only: active, tag `swim`, tag hold:coming-soon.

  tools/swim_launch.py audit            read-only: what every held suit has (price, sizes, weight, stock rule, shipping profile, wording)
  tools/swim_launch.py ship             the PrintKK suits go on their own shipping profile (on the General one the shop page says sold out);
                                        every suit weighs 1 lb, which is how the shipping rates count items (tools/ship_units.py)
  tools/swim_launch.py check [handle..] what a buyer's product page data says: can it be bought, is it still held
  tools/swim_launch.py open [handle..]  the PrintKK suits may sell at zero stock (made to order), then the hold comes off and they go on every sales channel
  tools/swim_launch.py hold [handle..]  the undo: the hold goes back on, and those suits stop selling at zero stock
Stock itself is not written: this app has no inventory scope, and these suits are made to order. Writes swim-launch-report.json.
"""
import collections, json, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from store_seo_audit import gql
from channels import publish

TAG = 'hold:coming-soon'
KK = {o['handle'] for o in json.load(open(os.path.join(HERE, 'data', 'printkk_link.json'), encoding='utf-8'))}
Q = '''query($q: String!, $a: String) { products(first: 25, after: $a, query: $q) { pageInfo { hasNextPage endCursor }
  nodes { id handle title status tags productType descriptionHtml category { name } media(first: 1) { nodes { id } }
    variants(first: 30) { nodes { id sku price compareAtPrice inventoryQuantity inventoryPolicy availableForSale
      inventoryItem { tracked measurement { weight { value unit } } } deliveryProfile { name } } } } } }'''
POLICY = '''mutation($p: ID!, $v: [ProductVariantsBulkInput!]!) { productVariantsBulkUpdate(productId: $p, variants: $v) { userErrors { field message } } }'''
PROFILE = 'gid://shopify/DeliveryProfile/110136983738'      # "PrintKK: Swimwear", made 23 Dec 2026, US, the General profile's $9.64
ASSOC = '''mutation($id: ID!, $v: [ID!]!) { deliveryProfileUpdate(id: $id, profile: {variantsToAssociate: $v}) { userErrors { field message } } }'''
ADD = 'mutation($id: ID!, $t: [String!]!) { tagsAdd(id: $id, tags: $t) { userErrors { message } } }'
DROP = 'mutation($id: ID!, $t: [String!]!) { tagsRemove(id: $id, tags: $t) { userErrors { message } } }'


def find(q):
    out, a = [], None
    while True:
        d = gql(Q, {'q': q, 'a': a})['products']; out += d['nodes']
        if not d['pageInfo']['hasNextPage']: return out
        a = d['pageInfo']['endCursor']


def do(m, v):
    for k in range(4):
        try:
            e = next(iter(gql(m, v).values()))['userErrors']
            return '; '.join(x['message'] for x in e) or None
        except BaseException as x: err = repr(x)[:200]; time.sleep(4 * (k + 1))
    return err


def style(p):
    return next((t for t in p['tags'] if t.startswith('style:')), p['productType'])


def audit(P):
    C = collections.Counter
    print(len(P), 'suits,', sum(len(p['variants']['nodes']) for p in P), 'sizes;', sum(p['handle'] in KK for p in P), 'PrintKK')
    c = C()
    for p in P:
        for v in p['variants']['nodes']:
            i = v['inventoryItem']; w = (i['measurement'] or {}).get('weight') or {}
            c[('PrintKK' if p['handle'] in KK else 'Printful', style(p), v['price'], f"{w.get('value')} {w.get('unit')}", i['tracked'], v['inventoryPolicy'],
               'stock' if v['inventoryQuantity'] > 0 else 'zero', (v['deliveryProfile'] or {}).get('name'))] += 1
    for k, n in sorted(c.items(), key=str): print(f'{n:5}', *k, sep=' | ')
    words = C(m.lower() for p in P for m in re.findall(r'[^<>.]*(?:coming soon|sample|not (?:yet )?(?:on sale|for sale)|open for orders)[^<>.]*', p['descriptionHtml'], re.I))
    print('wording to change:', len(words)); [print('  ', n, w.strip()[:200]) for w, n in words.most_common(20)]
    print('other soon tags:', C(t for p in P for t in p['tags'] if 'soon' in t or 'draft' in t))
    print('no category:', [p['handle'] for p in P if not p['category']][:10], 'no photo:', [p['handle'] for p in P if not p['media']['nodes']][:10],
          'no SKU:', [p['handle'] for p in P if any(not v['sku'] for v in p['variants']['nodes'])][:10])


def ship(P):
    ids = [v['id'] for p in P if p['handle'] in KK for v in p['variants']['nodes'] if (v['deliveryProfile'] or {}).get('name') != 'PrintKK: Swimwear']
    bad = [e for i in range(0, len(ids), 100) if (e := do(ASSOC, {'id': PROFILE, 'v': ids[i:i + 100]}))]
    print('to the PrintKK swim profile:', len(ids), 'sizes, errors:', bad)

    def light(v):
        w = (v['inventoryItem']['measurement'] or {}).get('weight') or {}
        return (w.get('value'), w.get('unit')) != (1, 'POUNDS')
    def one(p):
        v = [{'id': x['id'], 'inventoryItem': {'measurement': {'weight': {'value': 1, 'unit': 'POUNDS'}}}} for x in p['variants']['nodes'] if light(x)]
        return (len(v), do(POLICY, {'p': p['id'], 'v': v})) if v else (0, None)
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, P))
    err = [e for _, e in R if e]
    print('weights set to 1 lb:', sum(n for n, e in R if not e), 'errors:', err[:5])
    if bad or err: sys.exit(1)


def check(H):
    import urllib.error, urllib.request, store_check as SC
    print('signed:', SC.SIGNED)
    def one(h):
        for k in range(6):
            st, _, body, _ = SC.fetch(f'https://shop.doolittlescuba.com/products/{h}.js?c={int(time.time())}')
            if st == 200: d = json.loads(body); return h, TAG in d['tags'], sum(v['available'] for v in d['variants']), len(d['variants'])
            time.sleep(4 * (k + 1))
        return h, 'status', st, 0
    with ThreadPoolExecutor(3) as ex: R = list(ex.map(one, H))
    json.dump(R, open('swim-launch-report.json', 'w'))
    ok = [r for r in R if r[1] is False and r[2] == r[3] > 0]
    print(len(R), 'pages;', 'open and every size buyable:', len(ok), '; held:', sum(r[1] is True for r in R), '; unread:', sum(r[1] == 'status' for r in R))
    print('not fully open:', [r for r in R if r not in ok][:25])


def change(P, on):
    def one(p):
        e = None
        if p['handle'] in KK:
            want = 'CONTINUE' if on else 'DENY'
            v = [{'id': x['id'], 'inventoryPolicy': want} for x in p['variants']['nodes'] if x['inventoryPolicy'] != want]
            if v: e = do(POLICY, {'p': p['id'], 'v': v})
        e = e or do(DROP if on else ADD, {'id': p['id'], 't': [TAG]})
        return p['handle'], e or (publish(p['id'])[1] if on else None)
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, P))
    bad = [r for r in R if r[1]]
    print('changed', len(R) - len(bad), 'of', len(P)); [print('  error:', *r) for r in bad]
    json.dump(dict(done=[h for h, e in R if not e], errors=bad), open('swim-launch-report.json', 'w'), indent=1)
    if bad: sys.exit(1)


def main():
    mode, only = sys.argv[1], set(sys.argv[2:])
    if mode == 'check': return check(sorted(only) or json.load(open(os.path.join(HERE, 'data', 'swim_launch.json'))))
    P = find(f"status:active tag:'swim' tag:'{TAG}'" if mode != 'hold' else "status:active tag:'swim'")
    if mode == 'hold':
        if not only: only = set(json.load(open(os.path.join(HERE, 'data', 'swim_launch.json'))))
        P = [p for p in P if TAG not in p['tags']]
    if only: P = [p for p in P if p['handle'] in only]
    if mode == 'audit':
        audit(P); json.dump(P, open('swim-launch-report.json', 'w'))
    elif mode == 'ship': ship(P)
    elif mode in ('open', 'hold'): change(P, mode == 'open')
    else: sys.exit('audit | ship | check | open | hold')


if __name__ == '__main__': main()
