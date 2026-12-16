#!/usr/bin/env python3
"""DS-CTW coastal beach towels (28 coasts x Satellite / Night Lights), 16 Dec 2026.

Modes (ctw-final/RUN holds one line: '<mode> [apply]'):
  probe     list the 56 36x72 sync products + their variants/files; try GET /files/<id> for one library file
  swap36    PUT /sync/variant: new final print file (library file id) on every 36x72 towel   (needs 'apply')
  link30    link the 56 new 30x60 Shopify products (SKU DS-CTW-<CODE>-<LOOK>-BT30) to Beach Towel 259 / 8874 + file
  mockups   Printful mockup generator for each design, both sizes -> ctw-final/mockups.json (URLs)
Plan: ctw-final/plan.json  [{code, look, title, title30, file36, file30, art}]
"""
import os, sys, json, time, urllib.request, urllib.error

TOKEN = os.environ.get('PRINTFUL_TOKEN') or sys.exit('PRINTFUL_TOKEN not set')
STORE = '18960047'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ctw-final')
mode, *flags = open(os.path.join(ROOT, 'RUN')).read().split()
APPLY = 'apply' in flags
PLAN = json.load(open(os.path.join(ROOT, 'plan.json')))
if 'first' in flags: PLAN = PLAN[:1]
ONLY = [f[5:] for f in flags if f.startswith('only=')]
if ONLY: PLAN = [p for p in PLAN if f"{p['code']}-{p['look']}" in ONLY[0].split(',')]
OUT = {}


def api(method, path, body=None, tries=6):
    for k in range(tries):
        req = urllib.request.Request('https://api.printful.com' + path, method=method,
                                     data=json.dumps(body).encode() if body is not None else None,
                                     headers={'Authorization': 'Bearer ' + TOKEN, 'X-PF-Store-Id': STORE,
                                              'Content-Type': 'application/json', 'User-Agent': 'doolittlescuba-tools/1.0'})
        try:
            with urllib.request.urlopen(req, timeout=120) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:600]
            if e.code == 429 and k < tries - 1: time.sleep(40); continue
            return {'code': e.code, 'error': msg}
    return {'code': 429, 'error': 'rate limited'}


def sync_products():
    items, off = [], 0
    while True:
        r = api('GET', f'/sync/products?offset={off}&limit=100')
        items += r['result']; off += 100
        if off >= r['paging']['total']: return items


def by_title(items, title):
    t = title.lower().replace('&amp;', '&')
    return [p for p in items if (p.get('name') or '').lower().replace('&amp;', '&') == t]


items = sync_products()
print(len(items), 'sync products', flush=True)

if mode == 'probe':
    p = PLAN[0]
    for title in (p['title'], p['title30']):
        for sp in by_title(items, title):
            det = api('GET', f"/sync/products/{sp['id']}")['result']
            for sv in det['sync_variants']:
                print(title, sp['id'], 'ext', sp.get('external_id'), 'sv', sv['id'], 'sku', sv.get('sku'), 'variant', sv.get('variant_id'), 'synced', sv.get('synced'))
                for f in sv.get('files', []): print('   file', f.get('id'), f.get('type'), f.get('filename'), f.get('width'), f.get('height'), json.dumps(f.get('position')))
    pf = api('GET', '/mockup-generator/printfiles/259')['result']
    pfiles = {f['printfile_id']: f for f in pf['printfiles']}
    for v in pf['variant_printfiles']:
        if v['variant_id'] in (22610, 8874): print('printfile', v['variant_id'], json.dumps(pfiles[v['placements']['default']]))
    print('mockup options', pf.get('options'), pf.get('option_groups'))
    for fid in (p['file36'], p.get('file30')):
        if fid: r = api('GET', f'/files/{fid}'); print('GET /files', fid, json.dumps(r)[:400])

if mode in ('swap36', 'link30'):
    done, fail, missing = 0, [], []
    for p in PLAN:
        title = p['title'] if mode == 'swap36' else p['title30']
        fid = p['file36'] if mode == 'swap36' else p['file30']
        if not fid: missing.append(title + ' (no file)'); continue
        hits = by_title(items, title)
        if len(hits) != 1: missing.append(f'{title} ({len(hits)} matches)'); continue
        det = api('GET', f"/sync/products/{hits[0]['id']}")['result']; time.sleep(0.3)
        for sv in det['sync_variants']:
            body = {'files': [{'type': 'default', 'id': fid}]}
            if mode == 'link30': body.update(variant_id=8874, is_ignored=False)
            if not APPLY: print('would PUT', sv['id'], title, json.dumps(body), flush=True); continue
            r = api('PUT', f"/sync/variant/{sv['id']}", body); time.sleep(0.6)
            if 'result' in r:
                f = [x for x in r['result'].get('files', []) if x.get('type') == 'default']
                print('ok', title, sv['id'], [(x.get('id'), x.get('filename'), x.get('width'), x.get('height'), x.get('status')) for x in f], flush=True); done += 1
                OUT[f"{p['code']}-{p['look']}-{'36' if mode == 'swap36' else '30'}"] = dict(sync_product=hits[0]['id'], sync_variant=sv['id'], external=hits[0].get('external_id'))
            else: fail.append((title, r)); print('FAILED', title, r, flush=True)
    print(f'\n{mode}: updated {done} · failed {len(fail)} · missing {len(missing)}')
    for m in missing: print('  missing', m)
    json.dump(OUT, open(os.path.join(ROOT, f'result-{mode}.json'), 'w'), indent=1)

if mode == 'mockups':
    pf = api('GET', '/mockup-generator/printfiles/259')['result']
    print('options', pf.get('options'), 'groups', pf.get('option_groups'))
    pfiles = {f['printfile_id']: f for f in pf['printfiles']}
    vp = {v['variant_id']: pfiles[v['placements']['default']] for v in pf['variant_printfiles']}
    res = {}
    for p in PLAN:
        for vid, size in ((22610, '36'), (8874, '30')):
            if size not in flags and 'both' not in flags: continue
            W, H = vp[vid]['width'], vp[vid]['height']
            art = p['art_l'] if W > H else p['art']
            body = {'variant_ids': [vid], 'format': 'jpg', 'width': 2000,
                    'option_groups': pf.get('option_groups', []),
                    'files': [{'placement': 'default', 'image_url': art,
                               'position': {'area_width': W, 'area_height': H, 'width': W, 'height': H, 'top': 0, 'left': 0}}]}
            t = api('POST', '/mockup-generator/create-task/259', body)
            if 'result' not in t: print('task failed', p['code'], p['look'], size, t, flush=True); continue
            tk = t['result']['task_key']
            for _ in range(60):
                time.sleep(8)
                r = api('GET', f'/mockup-generator/task?task_key={tk}').get('result', {})
                if r.get('status') in ('completed', 'failed'): break
            urls = []
            for m in r.get('mockups', []):
                urls.append(dict(name=m.get('placement'), url=m.get('mockup_url')))
                urls += [dict(name=e.get('option') or e.get('title'), url=e.get('url')) for e in m.get('extra', [])]
            res[f"{p['code']}-{p['look']}-{size}"] = urls
            print(p['code'], p['look'], size, r.get('status'), len(urls), [u['name'] for u in urls], flush=True)
            json.dump(res, open(os.path.join(ROOT, 'mockups.json'), 'w'), indent=1)
