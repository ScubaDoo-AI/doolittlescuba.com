#!/usr/bin/env python3
"""Give every product and size in Shopify its own barcode: Code 128 of "DS" + the 14-digit variant id. Dry run unless --apply.

  tools/barcode_load.py [--apply]

Only empty barcode fields on Active and Draft products are filled; a barcode already there is never changed, so it is safe to run
again after adding products. The printed stickers (Avery 5195) use the same codes. These are in-house codes, not GS1 / UPC.
"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import aquatic_order as O

READ = '''query($a: String) { productVariants(first: 250, after: $a, query: "product_status:active OR product_status:draft") {
  pageInfo { hasNextPage endCursor }
  nodes { id barcodes(first: 5) { nodes { value } } product { id handle productType } } } }'''
WRITE = '''mutation($p: ID!, $v: [ProductVariantsBulkInput!]!) { productVariantsBulkUpdate(productId: $p, variants: $v) {
  userErrors { field message } } }'''


def scan():
    empty, right, other, after = {}, 0, [], None
    while True:
        d = O.shopify(READ, {'a': after})['productVariants']
        for v in d['nodes']:
            p, want = v['product'], 'DS' + v['id'].split('/')[-1]
            if p['productType'] == 'Service': continue
            have = [b['value'] for b in v['barcodes']['nodes']]
            if not have: empty.setdefault((p['id'], p['handle']), []).append((v['id'], want))
            elif want in have: right += 1
            else: other.append((p['handle'], want, have))
        if not d['pageInfo']['hasNextPage']: break
        after = d['pageInfo']['endCursor']; time.sleep(0.3)
    print(f'empty {sum(map(len, empty.values()))} in {len(empty)} products · right {right} · another barcode, left alone {len(other)}', flush=True)
    for x in other[:20]: print('  left alone', *x)
    return empty


def main():
    empty = scan()
    if '--apply' not in sys.argv: return
    bad = 0
    for n, ((pid, handle), vs) in enumerate(empty.items(), 1):
        e = O.shopify(WRITE, {'p': pid, 'v': [{'id': i, 'barcodes': [{'value': c}]} for i, c in vs]})['productVariantsBulkUpdate']['userErrors']
        if e: bad += 1; print('  FAILED', handle, e, flush=True)
        if n % 200 == 0: print(f'  {n}/{len(empty)} products', flush=True)
    time.sleep(5)
    left = scan()
    if bad or left: sys.exit(1)


main()
