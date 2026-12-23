#!/usr/bin/env python3
"""Link new Shopify swim listings to Printful the way a live suit of the same cut is linked (blank, options), with their own print files.

  PRINTFUL_TOKEN=… tools/printful_link_like.py PLAN [--apply]
PLAN: {cut: {"like": "@<Shopify variant id of a live suit>", "variants": {size: "@<Shopify variant id>"}, "files": {placement: Printful library file id}}}
Sizes, blanks and placements must match the live suit exactly, or nothing is sent for that cut. Every link is read back. Makes no order.
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); plan, APPLY = json.load(open(sys.argv[1])), '--apply' in sys.argv
src = open(os.path.join(HERE, 'swim_mockups.py')).read(); sys.argv = ['swim_mockups.py', 'none']; ns = {'__file__': os.path.join(HERE, 'swim_mockups.py')}
exec(src[:src.index("if sys.argv[1] == 'list':")], ns); call = ns['call']
art = lambda v: {('front' if f['type'] == 'default' else f['type']): f for f in v['files'] if f['type'] not in ('preview', 'mockup')}
bad = ok = 0; live = {}
for cut, s in plan.items():
    if s['like'] not in live: live[s['like']] = call(f"/sync/products/{call(f'/sync/variant/{s["like"]}')['result']['sync_variant']['sync_product_id']}")['result']['sync_variants']
    like = live[s['like']]
    by = {v['size']: v for v in like}; want = art(like[0])
    lib = {t: call(f'/files/{i}')['result'] for t, i in s['files'].items()}
    why = [f'sizes {sorted(by)} / {sorted(s["variants"])}'] if set(by) != set(s['variants']) else []
    if set(want) != set(lib): why.append(f'placements {sorted(want)} / {sorted(lib)}')
    else: why += [f"{t}: {f['status']} {f['width']}x{f['height']}, live {want[t]['width']}x{want[t]['height']}" for t, f in lib.items() if f['status'] != 'ok' or (f['width'], f['height']) != (want[t]['width'], want[t]['height'])]
    print(f'== {cut}:', '; '.join(why) or 'matches the live suit', '| options', like[0]['options'], '|', {t: f['filename'] for t, f in lib.items()}, flush=True)
    if why: bad += 1; continue
    if not APPLY and len(plan) > 10: continue      # a long plan's trial run checks the suits, not every size
    for size, key in s['variants'].items():
        L = by[size]
        if APPLY:
            r = call(f'/sync/variant/{key}', 'PUT', {'variant_id': L['variant_id'], 'files': [{'type': t, 'id': i} for t, i in s['files'].items()], 'options': [o for o in L['options'] if o['value']], 'is_ignored': False})
            if 'result' not in r: bad += 1; print('  ERROR', size, r); continue
        v = call(f'/sync/variant/{key}')['result']['sync_variant']; a = art(v)
        good = v['synced'] and not v['is_ignored'] and v['variant_id'] == L['variant_id'] and {t: f['filename'] for t, f in a.items()} == {t: f['filename'] for t, f in lib.items()}
        ok += bool(good); bad += bool(APPLY and not good)
        print(f"  {v['name']}: {'LINKED' if good else 'not linked'} blank {v['variant_id']} ({v['size']}) {v['availability_status']}, files {[(t, f['filename'], f['status']) for t, f in a.items()]}, options {v['options']}", flush=True)
print(f'linked and checked: {ok}, problems: {bad}'); sys.exit(1 if bad else 0)
