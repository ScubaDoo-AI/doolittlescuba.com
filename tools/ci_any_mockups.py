#!/usr/bin/env python3
"""Certified-ish, any colour (17 Dec 2026): Printful 2000 px mockups (front, back, right-sleeve side) for each listing's
lead colour and its contrasting second colour (tools/certifiedish_any.json).

  PRINTFUL_TOKEN=… tools/ci_any_mockups.py OUT [OWD,AOW …]

One mockup task per design and colour (Comfort Colors 1717, size M) with the same three files the order prints
(printful_certifiedish.any_files: chest logo, back, DS sleeve mark, inks by colour). Saves OUT/<code>-<slug>-<view>.webp
and OUT/log.json. Read-only at Printful.
"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import printful_read as PR, mockups_hd as MH, custom_tee as CT, printful_certifiedish as C

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
only = [x for x in (sys.argv[2].split(',') if len(sys.argv) > 2 else []) if x in {d['code'] for d in C.ANY['designs']}] or None   # unknown words = all
COL = {c['slug']: c for c in C.ANY['colours']}
V = CT._variants()
lp = os.path.join(out, 'log.json'); log = json.load(open(lp)) if os.path.exists(lp) else {}
for d in C.ANY['designs']:
    if only and d['code'] not in only: continue
    for slug in (d['lead'], d['second']):
        c = COL[slug]; key = f"{d['code']}-{slug}"
        if log.get(key, {}).get('ok'): continue
        vid = V[(c['cc'], 'M')]
        files = [{'placement': f['type'], 'image_url': f['url'], 'position': f['position']} for f in C.any_files(d['code'], c['ink'])]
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
