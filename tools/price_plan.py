#!/usr/bin/env python3
"""Set the prices in a plan file, in Printful (retail) and then Shopify. Dry run unless --apply.

  tools/price_plan.py [--plan tools/data/d21_prices.json] [--apply] [--undo] [--shopify-only | --from N]

The plan maps a Shopify variant id to {handle, variant, sku, old, new}. A variant is changed only while its Shopify price
is still the plan's old price, so a price edited in the meantime is reported and left alone. --undo swaps old and new.
Shopify first and in minutes, then Printful, so a sync can't push the old price back; Shopify is read and corrected again at
the end. Printful takes about ten of these a minute: --from N picks up after the first N of the plan. Variants Printful doesn't hold (PrintKK) are Shopify only.

d21_prices.json: decision D21, 2XL and 3XL are $3 more than S-XL in every series (27 Dec 2026). Sizes 4XL and up unchanged.
"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import aquatic_order as O

READ = 'query($ids: [ID!]!) { nodes(ids: $ids) { ... on ProductVariant { id price product { id } } } }'
WRITE = '''mutation($p: ID!, $v: [ProductVariantsBulkInput!]!) { productVariantsBulkUpdate(productId: $p, variants: $v) {
  userErrors { field message } } }'''


def read(ids):
    out = {}
    for i in range(0, len(ids), 100):
        for n in O.shopify(READ, {'ids': ['gid://shopify/ProductVariant/' + x for x in ids[i:i + 100]]})['nodes']:
            if n: out[n['id'].split('/')[-1]] = (float(n['price']), n['product']['id'])
    return out


def pf(method, vid, body=None):
    head = {'Authorization': 'Bearer ' + os.environ['PRINTFUL_TOKEN'], 'X-PF-Store-Id': O.PF_STORE, 'Content-Type': 'application/json'}
    return O.http(method, f'https://api.printful.com/sync/variant/@{vid}', head, body)


def shop(plan, todo, now):
    by, bad = {}, 0
    for k in todo: by.setdefault(now[k][1], []).append(k)
    for pid, ks in by.items():
        e = O.shopify(WRITE, {'p': pid, 'v': [{'id': 'gid://shopify/ProductVariant/' + k, 'price': f'{plan[k]["new"]:.2f}'} for k in ks]})['productVariantsBulkUpdate']['userErrors']
        if e: bad += 1; print('  Shopify FAILED', plan[ks[0]]['handle'], e, flush=True)
    print(f'Shopify: {len(by)} products sent, {bad} failed', flush=True)
    return bad


def main():
    a = sys.argv[1:]
    path = a[a.index('--plan') + 1] if '--plan' in a else os.path.join(HERE, 'data', 'd21_prices.json')
    plan = json.load(open(path))
    if '--undo' in a: plan = {k: dict(p, old=p['new'], new=p['old']) for k, p in plan.items()}
    now = read(list(plan))
    todo = {k: p for k, p in plan.items() if k in now and now[k][0] == p['old']}
    done = [k for k, p in plan.items() if k in now and now[k][0] == p['new']]
    odd = [k for k in plan if k not in todo and k not in done]
    print(f'plan {len(plan)} · to change {len(todo)} · already right {len(done)} · other price or missing {len(odd)}')
    for k in odd: print('  left alone:', plan[k]['handle'], plan[k]['variant'], now.get(k, ('missing',))[0])
    if '--apply' not in a:
        for k in list(todo)[::max(1, len(todo) // 8)]:
            code, r = pf('GET', k)
            sv = r['result']['sync_variant'] if code == 200 else None
            print('  sample', todo[k]['handle'], todo[k]['variant'], todo[k]['old'], '→', todo[k]['new'], '· Printful', sv['retail_price'] if sv else code)
            time.sleep(0.6)
        return
    bad = shop(plan, todo, now)
    count = dict(ok=0, not_there=0, failed=0)
    if '--shopify-only' not in a:
        start = int(a[a.index('--from') + 1]) if '--from' in a else 0
        for i, (k, p) in enumerate(list(plan.items())):
            if i < start or k in odd: continue
            code, r = pf('PUT', k, {'retail_price': f'{p["new"]:.2f}'})
            s = 'ok' if code == 200 else 'not_there' if code == 404 else 'failed'
            count[s] += 1
            if s == 'failed': print('  Printful FAILED', p['handle'], p['variant'], code, str(r)[:160], flush=True)
            if i % 50 == 49: print(f'  Printful {i + 1}/{len(plan)}', count, flush=True)
            time.sleep(6.2)
        print('Printful', count, flush=True)
        now = read(list(plan))
        bad += shop(plan, [k for k, p in plan.items() if k in now and now[k][0] == p['old']], now)
    time.sleep(5)
    now = read(list(plan))
    right = sum(1 for k, p in plan.items() if k in now and now[k][0] == p['new'])
    print(f'Shopify read back: {right} of {len(plan)} at the new price')
    if bad or count['failed'] or right + len(odd) < len(plan): sys.exit(1)


main()
