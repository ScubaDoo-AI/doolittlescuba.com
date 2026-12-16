#!/usr/bin/env python3
"""Bubble Watcher: Printful 2000 px mockups (front, back, right-sleeve side), the same look as the other Surface Interval
listings (Eric, 16 Dec 2026: "Shirts should match existing series"; picked "Shop pictures").

  PRINTFUL_TOKEN=… tools/bw_mockups.py OUT [N01,N02 …]

One mockup task per design and colour (Comfort Colors 1717, size M), with the sample-name masters from
renders/bubble-watcher/AC-<code>_<scheme>_{front,back}.png placed at the full print area, as the personalized
Surface Interval shirts are (printful_aquatic.AREA). Three colours per design, one per ink scheme:
Chalky Mint (A, navy + red), True Navy (B, white + red), Red (C, white + navy).
Saves OUT/<code>-<colour>-<view>.webp (Printful's transparent PNG as WebP q95) and OUT/log.json. Read-only at Printful.
"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import printful_read as PR, mockups_hd as MH, custom_tee as CT

BASE = os.environ.get('BW_BASE', 'https://raw.githubusercontent.com/ScubaDoo-AI/doolittlescuba.com/bw-mockups/renders/bubble-watcher/')
AREA = {'area_width': 1800, 'area_height': 2400, 'width': 1800, 'height': 2400, 'top': 0, 'left': 0}
COLOURS = [('aqua', 'Chalky Mint', 'A'), ('true-navy', 'True Navy', 'B'), ('red', 'Red', 'C')]

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
only = sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] else None
BW = json.load(open(os.path.join(HERE, 'bubble_watcher.json')))
V = CT._variants()
lp = os.path.join(out, 'log.json'); log = json.load(open(lp)) if os.path.exists(lp) else {}
for d in BW['designs']:
    if only and d['code'] not in only: continue
    for slug, cc, sch in COLOURS:
        key = f"{d['code']}-{slug}"
        if log.get(key, {}).get('ok'): continue
        vid = V[(cc, 'M')]
        files = [{'placement': v, 'image_url': f"{BASE}AC-{d['code']}_{sch}_{v}.png", 'position': AREA} for v in ('front', 'back')]
        body = {'variant_ids': [vid], 'format': 'png', 'width': 2000, 'files': files}
        try:
            r = PR._post('/mockup-generator/create-task/586', body)
            tk = r.get('result', {}).get('task_key') or (_ for _ in ()).throw(RuntimeError(json.dumps(r)[:300]))
            st = {}
            for _ in range(60):
                time.sleep(6)
                st = PR.get(f'/mockup-generator/task?task_key={tk}').get('result', {})
                if st.get('status') in ('completed', 'failed'): break
            if st.get('status') != 'completed': raise RuntimeError(f"task {st.get('status')}: {st.get('error')}")
            urls = MH.pick(st)
            for v, u in urls.items():
                MH.webp(MH.fetch(u), os.path.join(out, f'{key}-{v}.webp'))
            log[key] = {'ok': True, 'variant': vid, 'views': sorted(urls)}
            print(key, 'ok', sorted(urls), flush=True)
        except Exception as e:
            log[key] = {'ok': False, 'error': repr(e)[:300]}; print(key, 'FAILED', repr(e)[:300], flush=True)
            if '429' in repr(e): time.sleep(65)
        json.dump(log, open(lp, 'w'), indent=1)
print('done:', sum(1 for x in log.values() if x.get('ok')), 'ok,', sum(1 for x in log.values() if not x.get('ok')), 'failed')
