#!/usr/bin/env python3
"""Printful Mockup Generator for the beach towels whose art changed (read-only on the store: mockup tasks only).

  PRINTFUL_TOKEN=… tools/printful_towel_mockups.py OUT     → OUT/<key>_<option>.jpg for every mockup Printful returns

Added 4 Dec 2026 after the OI12 Satellite City and OI20 Summer Lawn print-file swap (tools/printful_towel_swap.py).
The art is a 2000 px copy on the Shopify CDN: the 63 MP masters are too big for the CDN's image service.
"""
import os, sys, json, time, urllib.request, urllib.error

TOKEN = os.environ.get('PRINTFUL_TOKEN') or sys.exit('PRINTFUL_TOKEN not set')
STORE = '18960047'
CDN = 'https://cdn.shopify.com/s/files/1/0787/3350/8794/files/'
TOWELS = {  # key: (sync variant id, mockup art: 2000 px copy turned 90° counter-clockwise)
    # 4 Dec 11:34 batch; the 10:30 batch was OI12_Satellite-City (5666738053) and OI20_Summer-Lawn (5666782211)
    'OI06_Sandy-Sinkhole':  (5666694250, CDN + 'DS-OI_OI06_Sandy-Sinkhole_mockup-art-ccw-2026-12-04.jpg'),
    'OI16_Hungry-Sinkhole': (5666771574, CDN + 'DS-OI_OI16_Hungry-Sinkhole_mockup-art-ccw-2026-12-04.jpg'),
    'OI01_Blue-Hole':       (5666686009, CDN + 'DS-OI_OI01_Blue-Hole_mockup-art-ccw-2026-12-04.jpg'),
}


def call(path, method='GET', body=None):
    req = urllib.request.Request('https://api.printful.com' + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Authorization': f'Bearer {TOKEN}', 'X-PF-Store-Id': STORE,
                                          'Content-Type': 'application/json', 'User-Agent': 'doolittlescuba-tools/1.0'})
    for _ in range(6):
        try:
            with urllib.request.urlopen(req, timeout=120) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(65); continue
            return {'code': e.code, 'error': e.read().decode()[:600]}
    return {'code': 429, 'error': 'rate limited'}


def slug(s): return ''.join(c if c.isalnum() else '-' for c in (s or 'mockup').lower()).strip('-')


out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for key, (svid, art) in TOWELS.items():
    sv = call(f'/sync/variant/{svid}')['result']['sync_variant']
    vid, pid = sv['variant_id'], sv['product']['product_id']
    pf = call(f'/mockup-generator/printfiles/{pid}')['result']
    print(key, 'catalog product', pid, 'variant', vid, '| options:', pf.get('options'), '| option groups:', pf.get('option_groups'))
    pfile = next(f for f in pf['printfiles'] if f['printfile_id'] == pf['variant_printfiles'][0]['placements']['default'])
    W, H = pfile['width'], pfile['height']
    print('  printfile', W, 'x', H, '@', pfile.get('dpi'), 'dpi, fill', pfile.get('fill_mode'))
    # the mockup print area is landscape (9300 x 4800); the art is portrait, so it goes in turned 90° counter-clockwise
    # (pre-rotated copy on the CDN), as on the photos that were up before. The flat shot is turned back upright after.
    body = {'variant_ids': [vid], 'format': 'jpg', 'width': 2000,
            'options': [o for o in pf.get('options', []) if o], 'option_groups': pf.get('option_groups', []),
            'files': [{'placement': 'default', 'image_url': art,
                       'position': {'area_width': W, 'area_height': H, 'width': W, 'height': H, 'top': 0, 'left': 0}}]}
    task = call(f'/mockup-generator/create-task/{pid}', 'POST', body)
    if 'result' not in task: print('  create-task failed:', task); continue
    tk = task['result']['task_key']
    for _ in range(40):
        time.sleep(10)
        r = call(f'/mockup-generator/task?task_key={tk}').get('result', {})
        if r.get('status') in ('completed', 'failed'): break
    print('  task', tk, r.get('status'), r.get('error', ''))
    n = 0
    for m in r.get('mockups', []):
        imgs = [(m.get('placement'), m.get('mockup_url'))] + [(e.get('option') or e.get('title'), e.get('url')) for e in m.get('extra', [])]
        for name, url in imgs:
            if not url: continue
            fn = f'{key}_{slug(name)}.jpg'
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'doolittle-tools'}), timeout=120) as resp:
                open(os.path.join(out, fn), 'wb').write(resp.read())
            print('  saved', fn); n += 1
    print('  mockups:', n)
