#!/usr/bin/env python3
"""Swap the print file on Printful beach-towel sync products (Shopify-connected store, sync API).

  PRINTFUL_TOKEN=… tools/printful_towel_swap.py            # dry run: list matched variants and their current files
  PRINTFUL_TOKEN=… tools/printful_towel_swap.py --apply    # send the new file to every matched variant

Added 4 Dec 2026 (Eric: "Yes these 2") for the reworked OI12 Satellite City and OI20 Summer Lawn masters
(5700 x 11100 px, 150 dpi, 38 x 74 in canvas), hosted as Shopify generic files.
They are sent as PDFs (the JPEG wrapped unchanged by img2pdf, one point per pixel, 5700 x 11100 pt page, because Printful rasterises PDFs at 72 dpi): Shopify's CDN sends .jpg/.png through its
image service, which refuses images over 25 megapixels (these are 63 MP) and answers 404, and Printful only takes
jpg/jpeg/png/pdf names. The CDN serves PDFs as-is.
"""
import os, sys, json, time, urllib.request, urllib.error

TOKEN = os.environ.get('PRINTFUL_TOKEN') or sys.exit('PRINTFUL_TOKEN not set')
STORE = '18960047'
CDN = 'https://cdn.shopify.com/s/files/1/0787/3350/8794/files/'
SWAPS = {  # 4 Dec 11:34 (Eric: "These 3 pass make them live"): Comfy Cloud rerenders, see CHANGELOG-2026-12-04-beach-blanket-towels
    # earlier the same morning: 'Satellite City' / 'Summer Lawn' -> DS-OI_OI12_… / DS-OI_OI20_…_PF-beach-towel_FINAL_5700x11100.pdf (done)
    'Sandy Sinkhole':  CDN + 'DS-OI_OI06_Sandy-Sinkhole_PF-beach-towel_FINAL_5700x11100.pdf',
    'Hungry Sinkhole': CDN + 'DS-OI_OI16_Hungry-Sinkhole_PF-beach-towel_FINAL_5700x11100.pdf',
    'Blue Hole':       CDN + 'DS-OI_OI01_Blue-Hole_PF-beach-towel_FINAL_5700x11100.pdf',
}
APPLY = '--apply' in sys.argv


def call(path, method='GET', body=None):
    req = urllib.request.Request('https://api.printful.com' + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Authorization': f'Bearer {TOKEN}', 'X-PF-Store-Id': STORE,
                                          'Content-Type': 'application/json', 'User-Agent': 'doolittlescuba-tools/1.0'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(30); continue
            return {'code': e.code, 'error': e.read().decode()[:600]}
    return {'code': 429, 'error': 'rate limited'}


products, off = [], 0
while True:
    r = call(f'/sync/products?limit=100&offset={off}')
    batch = r.get('result') or []
    products += batch; off += len(batch)
    if len(batch) < 100: break
print(len(products), 'sync products in the store')

done = 0
for key, url in SWAPS.items():
    hits = [p for p in products if key.lower() in (p.get('name') or '').lower()]
    print(f'\n== {key}: {len(hits)} product(s) ==')
    for p in hits:
        det = call(f"/sync/products/{p['id']}")['result']
        print(f"product {p['id']} {p['name']!r} external_id={p.get('external_id')}")
        for v in det['sync_variants']:
            files = v.get('files') or []
            print(f"  variant {v['id']} sku={v.get('sku')} product={v.get('product', {}).get('name')}")
            for f in files:
                print(f"    {f.get('type')}: {f.get('filename')} {f.get('width')}x{f.get('height')} dpi={f.get('dpi')} status={f.get('status')}"
                      f" position={json.dumps(f.get('position'))}")
            prints = [f for f in files if f.get('type') not in ('preview', 'mockup')] or [{'type': 'default'}]
            new = [{'type': f.get('type') or 'default', 'url': url} for f in prints]
            if APPLY:
                res = call(f"/sync/variant/{v['id']}", 'PUT', {'files': new})
                ok = 'result' in res
                print('    ->', 'updated' if ok else res)
                if ok:
                    done += 1
                    for f in res['result'].get('files', []):
                        print(f"       now {f.get('type')}: {f.get('filename')} {f.get('width')}x{f.get('height')} status={f.get('status')}")
            else:
                print('    -> would send', json.dumps(new))
print('\nupdated variants:', done if APPLY else '(dry run)')
