#!/usr/bin/env python3
"""Swimsuit listings keep only their light photos (28 Dec 2026, Eric: "Remove out of date images"). Each of them carries every view twice, on the
old navy ground and on the light one. The navy photo is taken off the listing only when the same view exists on light (same alt text plus
", light background"). The files stay in Shopify Files, so undo puts them back.

  swim_light_only.py dry|apply [limit|handle ...]      swim_light_only.py undo REPORT.json      Run: Actions, System audit, mode swimlight
"""
import json, os, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.makedirs('audit', exist_ok=True)
import system_audit as S

L = ', light background'
Q = '''query($a: String) { products(first: 20, after: $a, query: "status:active tag:swim") { nodes { id handle
  media(first: 40) { nodes { id alt status } } variants(first: 30) { nodes { id media(first: 5) { nodes { id } } } } } pageInfo { hasNextPage endCursor } } }'''
SETV = 'mutation($p: ID!, $v: [ProductVariantsBulkInput!]!) { productVariantsBulkUpdate(productId: $p, variants: $v) { userErrors { field message } } }'
FILES = 'mutation($f: [FileUpdateInput!]!) { fileUpdate(files: $f) { userErrors { field message } } }'
ONE = 'query($i: ID!) { product(id: $i) { media(first: 40) { nodes { id alt } } variants(first: 30) { nodes { media(first: 5) { nodes { id } } } } } }'


def gql(q, v=None):
    for k in range(6):
        code, r = S.http('POST', f'https://{S.SHOP}/admin/api/{S.API_VER}/graphql.json', {'X-Shopify-Access-Token': TOK, 'Content-Type': 'application/json'}, {'query': q, 'variables': v or {}})
        if code == 200 and isinstance(r, dict) and not r.get('errors'):
            d = r['data']
            for x in d.values():
                if isinstance(x, dict) and x.get('userErrors'): raise RuntimeError(str(x['userErrors'])[:300])
            return d
        if 'ACCESS_DENIED' in str(r): break
        time.sleep(3 * (k + 1))
    raise RuntimeError(str(r)[:300])


def plan(p):
    by = {m['alt']: m for m in p['media']['nodes'] if m['alt'] and m['status'] == 'READY'}
    pair = {m['id']: by[a + L]['id'] for a, m in by.items() if not a.endswith(L) and a + L in by}
    return {'id': p['id'], 'handle': p['handle'], 'pair': pair, 'total': len(p['media']['nodes']),
            'variants': [[v['id'], m['id'], pair[m['id']]] for v in p['variants']['nodes'] for m in v['media']['nodes'][:1] if m['id'] in pair]}


def apply(r):
    if r['variants']: gql(SETV, {'p': r['id'], 'v': [{'id': v, 'mediaId': new} for v, _, new in r['variants']]})
    gql(FILES, {'f': [{'id': m, 'referencesToRemove': [r['id']]} for m in r['pair']]})
    for k in range(5):
        time.sleep(1.5); d = gql(ONE, {'i': r['id']})['product']; left = {m['id'] for m in d['media']['nodes']}
        if not left & set(r['pair']) and set(r['pair'].values()) <= left: break
    else: raise RuntimeError('photos not as planned')
    r['ok'] = len(left) == r['total'] - len(r['pair']) and all(v['media']['nodes'] for v in d['variants']['nodes']) if r['variants'] else len(left) == r['total'] - len(r['pair'])


def main():
    mode, args = sys.argv[1], sys.argv[2:]
    if mode == 'undo':
        for r in json.load(open(args[0])):
            gql(FILES, {'f': [{'id': m, 'referencesToAdd': [r['id']]} for m in r['pair']]})
            if r['variants']: gql(SETV, {'p': r['id'], 'v': [{'id': v, 'mediaId': old} for v, old, _ in r['variants']]})
        return
    rows, a = [], None
    while True:
        d = gql(Q, {'a': a})['products']; rows += [plan(p) for p in d['nodes']]; a = d['pageInfo']['endCursor']
        if not d['pageInfo']['hasNextPage']: break
    rows = [r for r in rows if r['pair']]
    if args: rows = rows[:int(args[0])] if args[0].isdigit() else [r for r in rows if r['handle'] in args]
    print(mode, len(rows), 'listings,', sum(len(r['pair']) for r in rows), 'navy photos,', sum(len(r['variants']) for r in rows), 'size pictures', flush=True)
    todo, lock = list(rows), threading.Lock()

    def work():
        while True:
            with lock:
                if not todo: return
                r = todo.pop(0)
            try: apply(r)
            except BaseException as e: r['error'] = str(e)[:300]; print(r['handle'], r['error'], flush=True)

    if mode == 'apply':
        ts = [threading.Thread(target=work) for _ in range(4)]; [t.start() for t in ts]; [t.join() for t in ts]
        print('done', sum(bool(r.get('ok')) for r in rows), 'not ok', [r['handle'] for r in rows if not r.get('ok')][:20])
    json.dump(rows, open('audit/swim_light_only.json', 'w'))
    if mode == 'apply' and not all(r.get('ok') for r in rows): sys.exit(1)


TOK = S.shopify_token()
main()
