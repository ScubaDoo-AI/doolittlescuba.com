#!/usr/bin/env python3
"""The merchandise catalog's code of every shop product, in the product field "Catalog code" (custom.catalog_code).
SKUs are left alone: Printful, Gooten and PrintKK listings, the order jobs, the price watch and the site cart use them.
tools/data/catalog_codes.json = product id -> code (30 Dec 2026). usage: catalog_codes.py dry | apply
Only empty fields are filled; a field that holds another code is reported and kept. Reads everything back."""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import aquatic_order as O
Q = 'query($c:String){ products(first:250, after:$c){ pageInfo{ hasNextPage endCursor } nodes{ legacyResourceId handle status metafield(namespace:"custom", key:"catalog_code"){ value } } } }'
M = 'mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){ metafields{ id } userErrors{ field message } } }'
def read():
    out, c = {}, None
    while True:
        d = O.shopify(Q, {'c': c})['products']
        for n in d['nodes']: out[n['legacyResourceId']] = (n['handle'], n['status'], (n['metafield'] or {}).get('value'))
        if not d['pageInfo']['hasNextPage']: return out
        c = d['pageInfo']['endCursor']
def main(mode):
    W = json.load(open(os.path.join(HERE, 'data', 'catalog_codes.json'))); S = read()
    gone = [k for k in W if k not in S]; other = [(S[k][0], S[k][2], v) for k, v in W.items() if k in S and S[k][2] not in (None, v)]
    todo = [(k, v) for k, v in W.items() if k in S and S[k][2] is None]
    print(len(S), 'products,', len(W), 'codes,', len(todo), 'to fill,', len(gone), 'gone', gone[:5], len(other), 'hold another code', other[:5])
    print('active without a code in the list:', [h for k, (h, st, v) in S.items() if st == 'ACTIVE' and k not in W][:40])
    if mode != 'apply': return
    for i in range(0, len(todo), 25):
        time.sleep(1.5)                                            # 110 points a call, 100 come back each second
        r = O.shopify(M, {'m': [dict(ownerId=f'gid://shopify/Product/{k}', namespace='custom', key='catalog_code', type='single_line_text_field', value=v) for k, v in todo[i:i + 25]]})['metafieldsSet']
        if r['userErrors']: print('FAILED', i, r['userErrors'])
    time.sleep(15); S = read(); bad = [(k, v) for k, v in W.items() if k in S and S[k][2] != v]; print('read back:', sum(1 for k, v in W.items() if k in S and S[k][2] == v), 'right,', len(bad), 'not', bad[:5]); sys.exit(bool(bad))
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else 'dry')
