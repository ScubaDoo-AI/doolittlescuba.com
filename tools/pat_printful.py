#!/usr/bin/env python3
"""Pattern Swim (DS-PAT-NN) at Printful before any listing exists: adds the print files to the Printful file library and
renders supplier mockups. Makes no product and touches no order.

  PRINTFUL_TOKEN=… tools/pat_printful.py <sealed list> OUT
List: {"set", "suits": {key: {"like": "@<Shopify variant id>" of a live suit on the same blank, "files": {placement: [pdf url, jpg url, name]}}}}
"""
import os, sys, json, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sealed
lst, out = sealed.read(sys.argv[1]), sys.argv[2]
sys.argv = ['swim_mockups.py', 'none']                      # its helpers only
src = open(os.path.join(HERE, 'swim_mockups.py')).read(); ns = {'__file__': os.path.join(HERE, 'swim_mockups.py')}
exec(src[:src.index("if sys.argv[1] == 'list':")], ns)
call, areas, slug, MODEL = ns['call'], ns['areas'], ns['slug'], ns['MODEL']
os.makedirs(out, exist_ok=True); index = {'files': {}, 'mockups': {}}; bad = 0
for key, s in lst['suits'].items():
    sv = call(f"/sync/variant/{s['like']}")['result']['sync_variant']
    vs = call(f"/sync/products/{sv['sync_product_id']}")['result']['sync_variants']
    pick = next((v for v in vs if v['size'] == 'M'), vs[len(vs) // 2]); vid, pid = pick['variant_id'], pick['product']['product_id']
    A, _ = areas(pid); files = []
    for t, (pdf, jpg, name) in s['files'].items():
        r = call('/files', 'POST', {'type': 'default', 'url': pdf, 'filename': name + '.pdf', 'visible': True})
        f = r.get('result') or {}
        if not f.get('id'): bad += 1; print('FILE ERROR', name, r.get('code'), str(r.get('error'))[:200].replace(pdf, '<url>'))
        index['files'][name] = f.get('id'); print('file', name, f.get('id'), f.get('status'), flush=True)
        w, h = A[vid][t]
        files.append({'placement': t, 'image_url': jpg, 'position': {'area_width': w, 'area_height': h, 'width': w, 'height': h, 'top': 0, 'left': 0}})
    r = call(f'/mockup-generator/create-task/{pid}', 'POST', {'variant_ids': [vid], 'format': 'jpg', 'width': 2000, 'files': files, 'option_groups': ['Flat', MODEL[pid]]})
    if 'result' not in r: bad += 1; print('MOCKUP ERROR', key, r.get('code'), str(r.get('error'))[:300]); continue
    for _ in range(60):
        time.sleep(8); q = call(f"/mockup-generator/task?task_key={r['result']['task_key']}").get('result') or {'status': 'pending'}
        if q['status'] != 'pending': break
    if q['status'] != 'completed': bad += 1; print('MOCKUP FAILED', key, q.get('error')); continue
    d = os.path.join(out, key); os.makedirs(d, exist_ok=True)
    for m in q['mockups']:
        for g, o, u in [(m.get('placement'), 'main', m['mockup_url'])] + [(e.get('option_group'), e.get('option') or e.get('title'), e['url']) for e in m.get('extra', [])]:
            p = os.path.join(d, f'{slug(g)}__{slug(o)}.jpg')
            if not os.path.exists(p): urllib.request.urlretrieve(u, p)
    index['mockups'][key] = sorted(os.listdir(d)); print(key, index['mockups'][key], flush=True)
json.dump(index, open(os.path.join(out, 'index.json'), 'w'), indent=1); sys.exit(1 if bad else 0)
