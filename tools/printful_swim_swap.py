#!/usr/bin/env python3
"""Replace the print files on Printful swim sync products, placement by placement (Shopify-connected store, sync API).

  PRINTFUL_TOKEN=… tools/printful_swim_swap.py            # dry run: current files per variant and what would be sent
  PRINTFUL_TOKEN=… tools/printful_swim_swap.py --apply    # send

Plan: tools/data/swim_swaps.json, {sync_product_id or "@<shopify variant id>": {placement type: file URL}}. Placements not in the plan keep their
current file (sent back by id); options (stitch colour etc.) are sent back unchanged. Previews and mockups are left alone.
A file URL may hold {size}: each size then gets its own file (men's shorts with lined-up center seams, 30 Dec 2026).
Added 19 Dec 2026 for the cleaned DS-SWIM-35 lobster repeat (Lobster Swim Trunks, Lobster Board Shorts).
"""
import os, sys, json, time, urllib.request, urllib.error
TOKEN = os.environ.get('PRINTFUL_TOKEN') or sys.exit('PRINTFUL_TOKEN not set')
STORE = '18960047'; APPLY = '--apply' in sys.argv
PLAN = {k: v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'swim_swaps.json'))).items() if not k.startswith('_')}
ONLY = os.environ.get('ONLY', '')          # e.g. _v8: only the products whose plan has a file name containing this
if ONLY: PLAN = {k: v for k, v in PLAN.items() if any(ONLY in u.rsplit('/', 1)[-1] for u in v.values())}

def call(path, method='GET', body=None):
    req = urllib.request.Request('https://api.printful.com' + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Authorization': f'Bearer {TOKEN}', 'X-PF-Store-Id': STORE,
                                          'Content-Type': 'application/json', 'User-Agent': 'doolittlescuba-tools/1.0'})
    for _ in range(4):
        try:
            with urllib.request.urlopen(req, timeout=180) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(30); continue
            return {'code': e.code, 'error': e.read().decode()[:600]}
    return {'code': 429, 'error': 'rate limited'}

def there(url):   # is the new file up yet?
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'doolittlescuba-tools/1.0'}), timeout=60) as r: return r.status == 200
    except urllib.error.URLError: return False

SIZES = '2XS XS S M L XL 2XL 3XL 4XL 5XL 6XL'.split()
done = fail = skipped = waiting = 0
for pid, plan in PLAN.items():
    if pid.startswith('@'):   # a Shopify variant id: resolve its Printful sync product
        r = call(f'/sync/variant/{pid}')
        if 'result' not in r: print('cannot resolve', pid, r); fail += 1; continue
        pid = str(r['result']['sync_variant']['sync_product_id'])
    det = call(f'/sync/products/{pid}')['result']; base = plan
    print(f"\n== {det['sync_product']['name']} ({pid}) ==")
    for v in det['sync_variants']:
        size = v['name'].rsplit('/', 1)[-1].strip()
        if any('{size}' in u for u in base.values()) and size not in SIZES: print('    !! unknown size, left alone:', v['name']); fail += 1; continue
        plan = {t: u.replace('{size}', size) for t, u in base.items()}
        # the sync API reports the front placement as 'default' but only accepts 'front' on write
        files = [dict(f, type='front' if f.get('type') == 'default' else f.get('type')) for f in (v.get('files') or []) if f.get('type') not in ('preview', 'mockup')]
        new = [{'type': f['type'], 'url': plan[f['type']]} if f['type'] in plan else {'type': f['type'], 'id': f['id']} for f in files]
        missing = set(plan) - {f['type'] for f in files}
        print(f"  {v['name']}: " + ', '.join(f"{f['type']}={f.get('filename')}" for f in files) + (f'  (plan has extra {missing})' if missing else ''))
        cur = {f['type']: (f.get('filename') or '') for f in files}
        if all(t in cur and cur[t] == plan[t].rsplit('/', 1)[-1] for t in plan if t in cur):   # resumable: already on the planned files
            print('    (already done)'); skipped += 1; continue
        if not APPLY: continue
        if base is not plan and any('{size}' in u for u in base.values()) and not all(there(u) for u in plan.values()):
            waiting += 1; print('    (new files not uploaded yet, left alone; run again later)'); continue
        body = {'files': new, 'options': v.get('options') or []}
        res = call(f"/sync/variant/{v['id']}", 'PUT', body)
        if 'result' in res:
            done += 1
            print('    -> ' + ', '.join(f"{f.get('type')}={f.get('filename')} {f.get('width')}x{f.get('height')} {f.get('status')}" for f in res['result'].get('files', []) if f.get('type') not in ('preview', 'mockup')))
        else:
            fail += 1; print('    -> ERROR', res)
print('\nupdated variants:', done, 'failed:', fail, 'already done:', skipped, 'waiting for files:', waiting) if APPLY else print('\n(dry run) already done:', skipped)
