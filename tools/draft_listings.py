#!/usr/bin/env python3
"""Make hidden Shopify DRAFT listings from a sealed list (tools/sealed.py), for goods whose names are not public yet.

  tools/draft_listings.py LIST OUT [CODE ...]     LIST = [{code, input: ProductSetInput, id?}]; all of them, or only those codes.

An item {code, id, activate: true} instead turns that finished draft ACTIVE, for a launch Eric has said yes to; only a draft on the
coming-soon hold with nothing in stock. Every other product is made as DRAFT whatever the list says, and this app cannot publish. A handle that is already in the store is
left alone, so a run can be repeated. An item with an id rewrites that product, and only while it is still a draft. The log and OUT/report.json are public: they carry codes and product ids, no names."""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sealed
from store_seo_audit import gql

SET = '''mutation($i: ProductSetInput!, $k: ProductSetIdentifiers) { productSet(synchronous: true, input: $i, identifier: $k) {
  product { id status } userErrors { field message } } }'''
OWN = 'query($id: ID!) { product(id: $id) { status } }'
FIND = 'query($h: String!) { productByIdentifier(identifier: {handle: $h}) { id status } }'


GO = 'mutation($p: ProductUpdateInput!) { productUpdate(product: $p) { product { id status } userErrors { field message } } }'
HELD = 'query($id: ID!) { product(id: $id) { id status tags totalInventory } }'


def activate(e):
    p = gql(HELD, {'id': e['id']})['product']
    if not p or 'hold:coming-soon' not in p['tags'] or p['totalInventory'] != 0: return {'code': e['code'], 'error': 'not on the coming-soon hold with zero stock'}
    if p['status'] == 'ACTIVE': return {'code': e['code'], 'id': p['id'], 'status': 'ACTIVE', 'existed': True}
    r = gql(GO, {'p': {'id': e['id'], 'status': 'ACTIVE'}})['productUpdate']
    return {'code': e['code'], 'error': str(r['userErrors'])} if r['userErrors'] else {'code': e['code'], **r['product']}


def one(e):
    try:
        if e.get('activate'): return activate(e)
        have = gql(FIND, {'h': e['input']['handle']})['productByIdentifier']
        if e.get('id'):
            p = gql(OWN, {'id': e['id']})['product']
            if not p or p['status'] != 'DRAFT' or have and have['id'] != e['id']: return {'code': e['code'], 'error': 'not a draft, or its new handle is taken'}
        elif have: return {'code': e['code'], 'id': have['id'], 'status': have['status'], 'existed': True}
        r = gql(SET, {'i': dict(e['input'], status='DRAFT'), 'k': {'id': e['id']} if e.get('id') else None})['productSet']
        if r['userErrors']: return {'code': e['code'], 'error': '; '.join(f'{u["field"]}: {u["message"]}' for u in r['userErrors'])}
        return {'code': e['code'], **r['product']}
    except BaseException as x:
        return {'code': e['code'], 'error': repr(x)[:300]}


def main():
    items, out, only = sealed.read(sys.argv[1]), sys.argv[2], set(sys.argv[3:])
    todo = [e for e in items if not only or e['code'] in only]
    if only - {e['code'] for e in items}: sys.exit('a code is not in the list')
    os.makedirs(out, exist_ok=True)
    with ThreadPoolExecutor(4) as ex: recs = list(ex.map(one, todo))
    json.dump(recs, open(f'{out}/report.json', 'w'), indent=1)
    for r in recs: print(r['code'], r.get('error') or f'{r["id"].rsplit("/", 1)[1]} {r["status"]}' + (' (was there)' if r.get('existed') else ''))
    bad = [r for r in recs if r.get('error')]
    print(json.dumps({'asked': len(todo), 'made': sum('id' in r and not r.get('existed') for r in recs), 'existed': sum(bool(r.get('existed')) for r in recs), 'errors': len(bad)}))
    if bad: sys.exit(1)


if __name__ == '__main__': main()
