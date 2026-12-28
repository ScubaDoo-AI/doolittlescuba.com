#!/usr/bin/env python3
"""Read-only: every Shopify product and size next to its Printful link, for a listing check across suppliers.
No costs, buyers or print-file addresses are written, because this repo's job files are public.
Output: audit/shop.jsonl, audit/printful.jsonl.   Run: Actions, System audit, mode listings."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import system_audit as S

PQ = """query($a: String) { products(first: 10, after: $a) { nodes {
  id handle title status productType vendor tags createdAt updatedAt publishedAt onlineStoreUrl templateSuffix
  category { id fullName } mediaCount { count } featuredMedia { id } descriptionPlain: description
  seo { title description }
  variants(first: 100) { nodes { id sku barcode title price compareAtPrice inventoryQuantity inventoryPolicy availableForSale
    deliveryProfile { name } inventoryItem { tracked requiresShipping measurement { weight { value unit } } } } }
} pageInfo { hasNextPage endCursor } } }"""


def shop():
    after, n = None, 0
    with open('audit/shop.jsonl', 'w') as f:
        while True:
            for k in range(8):
                code, r = S.http('POST', f'https://{S.SHOP}/admin/api/{S.API_VER}/graphql.json',
                                 {'X-Shopify-Access-Token': S.shopify_token(), 'Content-Type': 'application/json'},
                                 {'query': PQ, 'variables': {'a': after}})
                if code == 200 and isinstance(r, dict) and not r.get('errors'): break
                if 'ACCESS_DENIED' in str(r): sys.exit('products: ' + str(r)[:300])
                print('retry', code, str(r)[:300], flush=True); time.sleep(5 * (k + 1))
            else: sys.exit('products: gave up')
            d = r['data']['products']
            for p in d['nodes']: f.write(json.dumps(p) + '\n'); n += 1
            if r.get('extensions', {}).get('cost', {}).get('throttleStatus', {}).get('currentlyAvailable', 2000) < 900: time.sleep(4)
            if not d['pageInfo']['hasNextPage']: break
            after = d['pageInfo']['endCursor']
    print('shop products', n, flush=True)


def printful():
    prods, off = [], 0
    while True:
        r = S.printful('GET', f'/sync/products?limit=100&offset={off}')
        prods += r['result']; off += 100
        if off >= r['paging']['total']: break
    print('printful products', len(prods), flush=True)
    with open('audit/printful.jsonl', 'w') as f:
        for i, p in enumerate(prods):
            r = S.printful('GET', f'/sync/products/{p["id"]}')['result']; sp = r['sync_product']
            f.write(json.dumps({'id': sp['id'], 'ext': sp['external_id'], 'name': sp['name'], 'ignored': sp.get('is_ignored'),
                'synced': sp.get('synced'), 'variants': [{'ext': v.get('external_id'), 'sku': v.get('sku'), 'synced': v.get('synced'),
                'ignored': v.get('is_ignored'), 'price': v.get('retail_price'), 'variant_id': v.get('variant_id'), 'name': v.get('name'),
                'blank': (v.get('product') or {}).get('name'), 'stock': v.get('availability_status'),
                'files': [x.get('type') for x in v.get('files') or [] if x.get('type') != 'preview']} for v in r['sync_variants']]}) + '\n')
            if i % 100 == 0: print('printful', i, flush=True)
            time.sleep(0.5)


if __name__ == '__main__':
    import threading
    t = threading.Thread(target=printful); t.start()      # Printful allows 120 reads a minute, so run the two side by side
    try: shop()
    finally: t.join()
