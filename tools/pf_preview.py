#!/usr/bin/env python3
"""Give Printful swimsuits a picture that shows the whole DS mark (28 Dec 2026, Eric: "bathing suits in printful look wrong when it comes to the
DS mark"). Printful's own picture of a one-piece or trunks is a worn view, where an arm or the side seam hides half the mark. This sets the
listing's current flat front photo instead. Print files are sent back by id, unchanged, and checked after every write.

  pf_preview.py dry|apply [limit|Printful product id ...]      Run: Actions, System audit, mode pfpreview (args "apply 1")
"""
import json, os, re, sys, threading, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.makedirs('audit', exist_ok=True)
import system_audit as S

BLANKS = ('One-Piece Swimsuit', 'Swim Trunks')
SKIP = ('preview', 'mockup')
mode, args = (sys.argv[1:2] or ['dry'])[0], sys.argv[2:]
rep, lock, last = [], threading.Lock(), [0.0]


def pf(method, path, body=None):
    with lock:                                            # one call every 0.6 s: Printful allows 120 a minute
        time.sleep(max(0, last[0] + 0.6 - time.time())); last[0] = time.time()
    for k in range(5):
        code, r = S.http(method, 'https://api.printful.com' + path, {'Authorization': 'Bearer ' + os.environ['PRINTFUL_TOKEN'],
                         'X-PF-Store-Id': S.PF_STORE, 'Content-Type': 'application/json'}, body)
        if code != 429: break
        time.sleep(30)
    if code >= 300: raise RuntimeError(f'{method} {path}: {code} {str(r)[:200]}')
    return r['result']


def photo(product_id):
    q = 'query($i: ID!) { product(id: $i) { media(first: 30) { nodes { alt ... on MediaImage { image { url } } } } } }'
    n = S.shopify(q, {'i': f'gid://shopify/Product/{product_id}'})['product']['media']['nodes']
    u = [m['image']['url'] for m in n if m.get('image') and re.search(r', front, light background$', m['alt'] or '') and 'worn' not in m['alt']]
    return u[0] if len(u) == 1 else None


def art(files): return sorted(('front' if f['type'] == 'default' else f['type'], f['id']) for f in files if f['type'] not in SKIP)


def one(p):
    row = {'id': p['id'], 'name': p['name'], 'done': 0, 'errors': []}
    try:
        url = photo(p['external_id'])
        if not url: row['errors'].append('no single light flat front photo'); return row
        for v in pf('GET', f"/sync/products/{p['id']}")['sync_variants']:
            if not v.get('synced'): continue
            old = art(v['files'])
            if any(f['type'] == 'preview' and url.split('?')[0].rsplit('/', 1)[-1] == f.get('filename') for f in v['files']): row['done'] += 1; continue
            if mode != 'apply': continue
            pf('PUT', f"/sync/variant/{v['id']}", {'files': [{'type': t, 'id': i} for t, i in old] + [{'type': 'preview', 'url': url}], 'options': v.get('options') or []})
            new = pf('GET', f"/sync/variant/{v['id']}")['sync_variant']
            if art(new['files']) != old or not new['synced']: row['errors'].append(f"{v['name']}: PRINT FILES DIFFER {old} {art(new['files'])}"); return row
            row['done'] += 1; row['preview'] = [(f.get('filename'), f.get('status')) for f in new['files'] if f['type'] in SKIP]
    except BaseException as e: row['errors'].append(str(e)[:300])
    return row


def main():
    prods, off = [], 0
    while True:
        code, r = S.http('GET', f'https://api.printful.com/sync/products?limit=100&offset={off}', {'Authorization': 'Bearer ' + os.environ['PRINTFUL_TOKEN'], 'X-PF-Store-Id': S.PF_STORE})
        prods += r['result']; off += 100
        if off >= r['paging']['total']: break
    prods = sorted((p for p in prods if p.get('synced') and any(b in p['name'] for b in BLANKS)), key=lambda p: p['name'])
    if args and args[0].isdigit(): prods = [p for p in prods if str(p['id']) in args] if len(args[0]) > 4 else prods[:int(args[0])]
    print(mode, len(prods), 'products', flush=True); todo = list(prods)

    def work():
        while True:
            with lock:
                if not todo: return
                p = todo.pop(0)
            r = one(p); rep.append(r); print(r['name'], r['done'], r['errors'] or '', r.get('preview', ''), flush=True)

    ts = [threading.Thread(target=work) for _ in range(4)]; [t.start() for t in ts]; [t.join() for t in ts]
    json.dump(rep, open('audit/pf_preview.json', 'w'), indent=1)
    bad = [r for r in rep if r['errors']]; print('sizes done', sum(r['done'] for r in rep), 'products with a problem', len(bad))
    if bad: sys.exit(1)


if __name__ == '__main__': main()
