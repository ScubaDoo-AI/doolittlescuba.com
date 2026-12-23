#!/usr/bin/env python3
"""Pattern Swim (DS-PAT-NN) at Printful before any listing exists: adds the print files to the Printful file library and
renders supplier mockups. Makes no product and touches no order.

  PRINTFUL_TOKEN=… tools/pat_printful.py <sealed list> OUT [mockups]      "mockups": the files are in the library already, check them there and only render
Env ONLY=key,key: these suits. SHARD=i/n: every n-th suit, so runs can share the work.
List: {"set", "suits": {key: {"like": "@<Shopify variant id>" of a live suit on the same blank, "files": {placement: [pdf url, jpg url, name]}}}}
"""
import os, sys, json, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sealed
lst, out, add = sealed.read(sys.argv[1]), sys.argv[2], sys.argv[3:] != ['mockups']
PATH = sys.argv[1]; sys.argv = ['swim_mockups.py', 'none']                      # its helpers only
src = open(os.path.join(HERE, 'swim_mockups.py')).read(); ns = {'__file__': os.path.join(HERE, 'swim_mockups.py')}
exec(src[:src.index("if sys.argv[1] == 'list':")], ns)
exec(next(l for l in src.splitlines() if l.startswith('OPTIONS = ')), ns); OPTIONS = ns['OPTIONS']      # the views the listings use
call, areas, slug, MODEL = ns['call'], ns['areas'], ns['slug'], ns['MODEL']
os.makedirs(out, exist_ok=True); index = {'files': {}, 'mockups': {}}; bad = 0
WIDTH = 1750                                                # see swim_mockups.py: keeps a full run inside Printful's daily allowance
ONLY = [x for x in os.environ.get('ONLY', '').split(',') if x]; I, N = map(int, (os.environ.get('SHARD') or '1/1').split('/')); like = {}; spent = False


def keep(): json.dump(index, open(os.path.join(out, 'index.json'), 'w'), indent=1)


def blank(ref):
    """(variant, product, print areas) of the live suit a design copies its blank from"""
    if ref not in like:
        sv = call(f'/sync/variant/{ref}')['result']['sync_variant']
        vs = call(f"/sync/products/{sv['sync_product_id']}")['result']['sync_variants']
        pick = next((v for v in vs if v['size'] == 'M'), vs[len(vs) // 2]); vid, pid = pick['variant_id'], pick['product']['product_id']
        like[ref] = vid, pid, areas(pid)[0][vid]
    return like[ref]


def library():
    """what Printful made of the files: it fetches them after the request that adds them, so look again later.
    The ids come from the run that added them (its index.json, saved as <list name>_files.json with _printful left out)"""
    p = PATH.replace('_printful.json', '_files.json')
    if not os.path.exists(p): print('no file ids to check'); return 0
    from collections import Counter
    from concurrent.futures import ThreadPoolExecutor
    want = {s['files'][t][2]: blank(s['like'])[2][t] for s in lst['suits'].values() for t in s['files']}
    ids = json.load(open(p))
    with ThreadPoolExecutor(4) as ex: got = dict(zip(ids, ex.map(lambda i: call(f'/files/{i}').get('result'), ids.values())))
    wrong = [(n, f if not isinstance(f, dict) else (f.get('status'), f.get('width'), f.get('height'), want.get(n)))
             for n, f in got.items() if not isinstance(f, dict) or f.get('status') != 'ok' or abs(f['width'] / f['height'] - want[n][0] / want[n][1]) > .003]
    print('library:', Counter(f.get('status') if isinstance(f, dict) else 'none' for f in got.values()), 'missing', sorted(set(want) - set(got)), 'wrong', wrong[:40], flush=True)
    return len(wrong) + len(set(want) - set(got))


if not add: bad += library()
for at, (key, s) in enumerate(lst['suits'].items()):
    if at % N != I - 1 or (ONLY and key not in ONLY): continue
    vid, pid, A = blank(s['like']); files = []
    if set(s['files']) - set(A): bad += 1; print('AREA MISMATCH', key, sorted(s['files']), sorted(A)); continue
    for t, (pdf, jpg, name) in s['files'].items():
        if add:
            r = call('/files', 'POST', {'type': 'default', 'url': pdf, 'filename': name + '.pdf', 'visible': True})
            f = r.get('result') or {}
            if not f.get('id'): bad += 1; print('FILE ERROR', name, r.get('code'), str(r.get('error'))[:200].replace(pdf, '<url>'))
            index['files'][name] = f.get('id'); print('file', name, f.get('id'), f.get('status'), flush=True)
        w, h = A[t]
        files.append({'placement': t, 'image_url': jpg, 'position': {'area_width': w, 'area_height': h, 'width': w, 'height': h, 'top': 0, 'left': 0}})
    keep()
    if spent: continue                                     # the files still go in; the pictures wait for the next day's allowance
    r = call(f'/mockup-generator/create-task/{pid}', 'POST', {'variant_ids': [vid], 'format': 'jpg', 'width': WIDTH, 'files': files,
             'option_groups': ['Flat'] + ([MODEL[pid]] if pid in MODEL else []), 'options': OPTIONS[pid]})
    if 'Daily allowance' in str(r): spent = True; bad += 1; print('DAILY ALLOWANCE SPENT, no mockups from', key, 'on', flush=True); continue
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
    index['mockups'][key] = sorted(os.listdir(d)); print(key, index['mockups'][key], flush=True); keep()
print('files', len(index['files']), 'suits with mockups', len(index['mockups']), 'problems', bad)
keep(); sys.exit(1 if bad else 0)
