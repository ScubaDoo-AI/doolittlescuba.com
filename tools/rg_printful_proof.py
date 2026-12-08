#!/usr/bin/env python3
"""Proof for "option B" (8 Dec 2026): can the custom swim shirt print files live in Printful's file library, private,
after being public only while Printful copies them?

  1. the given public URLs are handed to Printful (POST /v2/files) and must come back status ok with the right size
  2. (the caller then removes the public copies)
  3. --order: a DRAFT order is created whose layers name those same, now dead, URLs. If Printful accepts it and shows
     the stored files on the item, the library copy is what gets printed. The draft is deleted again; nothing is
     confirmed or charged. Recipient is the business's own mailing address.

  rg_printful_proof.py add  URL...          -> prints id, status, size, hash of each
  rg_printful_proof.py order VARIANT_ID front=URL sleeve_left=URL [back=URL sleeve_right=URL]
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aquatic_order as AO

def add(urls):
    ok = True
    for u in urls:
        d = AO.printful('POST', '/v2/files', {'role': 'printfile', 'url': u, 'filename': u.rsplit('/', 1)[1], 'visible': False})['data']
        for _ in range(40):
            if d.get('status') != 'waiting': break
            time.sleep(5); d = AO.printful('GET', f"/v2/files/{d['id']}")['data']
        print(json.dumps({k: d.get(k) for k in ('id', 'status', 'filename', 'mime_type', 'size', 'width', 'height', 'dpi', 'hash', 'url', 'is_temporary', 'visible')}), flush=True)
        ok = ok and d.get('status') == 'ok'
    return ok

def order(variant, pairs):
    body = {'external_id': 'RGC-PROOF-' + str(int(time.time())), 'shipping': 'STANDARD',
            'recipient': {'name': 'TEST DO NOT SHIP', 'company': 'Doolittle Scuba L.L.C.', 'address1': '8735 Dunwoody Place, Ste N', 'city': 'Atlanta',
                          'state_code': 'GA', 'country_code': 'US', 'zip': '30350'},
            'order_items': [{'source': 'catalog', 'catalog_variant_id': int(variant), 'quantity': 1, 'name': 'Custom swim shirt file proof (draft, to be deleted)',
                             'product_options': [{'name': 'stitch_color', 'value': 'white'}],
                             'placements': [{'placement': k, 'technique': 'cut-sew', 'layers': [({'type': 'file', 'id': int(u[3:])} if u.startswith('id:') else {'type': 'file', 'url': u})]} for k, u in pairs]}]}
    code, r = AO.http('POST', 'https://api.printful.com/v2/orders', {'Authorization': 'Bearer ' + os.environ['PRINTFUL_TOKEN'], 'X-PF-Store-Id': AO.PF_STORE, 'Content-Type': 'application/json'}, body)
    print('create order ->', code, json.dumps(r)[:1500], flush=True)
    if code >= 300: return False
    oid = r['data']['id']
    try:
        for i in range(15):
            time.sleep(8)
            o = AO.printful('GET', f'/v2/orders/{oid}')['data']
            it = AO.printful('GET', f'/v2/orders/{oid}/order-items')['data']
            pl = it[0].get('placements') or []
            print(f'  t+{8 * (i + 1)}s order {o.get("status")} costs {o["costs"].get("calculation_status")} total {o["costs"].get("total")} placements {len(pl)}', flush=True)
            if pl and o['costs'].get('calculation_status') != 'calculating': break
        print('items ->', json.dumps(it)[:3500], flush=True)
        code, r = AO.http('GET', f'https://api.printful.com/orders/@{body["external_id"]}', {'Authorization': 'Bearer ' + os.environ['PRINTFUL_TOKEN'], 'X-PF-Store-Id': AO.PF_STORE})
        try:
            for x in r['result']['items']: print('v1 view files ->', json.dumps([{k: f.get(k) for k in ('id', 'type', 'hash', 'filename', 'status', 'width', 'height')} for f in x.get('files', [])]), flush=True)
        except Exception as e: print('v1 view failed', code, str(r)[:300], e, flush=True)
    finally:
        code, r = AO.http('DELETE', f'https://api.printful.com/v2/orders/{oid}', {'Authorization': 'Bearer ' + os.environ['PRINTFUL_TOKEN'], 'X-PF-Store-Id': AO.PF_STORE})
        print('delete draft ->', code, str(r)[:200], flush=True)
    return True

if __name__ == '__main__':
    a = sys.argv[1:]
    sys.exit(0 if (add(a[1:]) if a[0] == 'add' else order(a[1], [x.split('=', 1) for x in a[2:]])) else 1)
