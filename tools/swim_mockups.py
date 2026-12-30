#!/usr/bin/env python3
"""Printful Mockup Generator for His & Hers swim pieces whose print files changed (read-only on the store: mockup tasks only).

  PRINTFUL_TOKEN=… tools/swim_mockups.py list              option groups / options / print areas of the six swim blanks
  PRINTFUL_TOKEN=… tools/swim_mockups.py render OUT        OUT/<product title>/<group>__<option>.jpg for every key in the plan

Plan: tools/data/swim_swaps.json (the keys the swap job used: "@<Shopify variant id>" or a sync product id). For each
product the art is the 3600 px copy on the Shopify CDN (<print file name>_mk.jpg next to <name>_clean.pdf), laid on
the full print area of every placement. Mockups are rendered at 2000 px for the flat ("Flat"/default) group and for the
model group the shop already uses for that blank (on-body photos, 12 Dec 2026): one-piece Women's 2, high-waisted
Women's, string Women's, bandeau Women's, trunks Men's. Board shorts have no model group.
Added 19 Dec 2026 (Eric: "Update images from printful, printkk, Shopify, the shop and the website") after batch 1.
"""
import os, re, sys, json, time, urllib.request, urllib.error

TOKEN = os.environ.get('PRINTFUL_TOKEN') or sys.exit('PRINTFUL_TOKEN not set')
STORE = '18960047'
HERE = os.path.dirname(os.path.abspath(__file__))
_ALL = json.load(open(os.path.join(HERE, 'data', 'swim_swaps.json')))
# a plan lists only the pieces that changed; the rest keep the file of the rebuild before it (_done_rb), and must be in the picture too
PLAN = {k: {**_ALL.get('_done_rb', {}).get(k, {}), **_ALL.get('_done_before_sm', {}).get(k, {}), **_ALL.get('_picture_pockets', {}).get(k, {}), **v} for k, v in _ALL.items() if not k.startswith('_')}
BLANKS = {571: 'trunks', 1483: 'board shorts', 272: 'one-piece', 468: 'high-waisted', 870: 'bandeau', 667: 'string'}
MODEL = {571: "Men's", 272: "Women's 2", 468: "Women's", 870: "Women's", 667: "Women's"}


def call(path, method='GET', body=None):
    req = urllib.request.Request('https://api.printful.com' + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Authorization': f'Bearer {TOKEN}', 'X-PF-Store-Id': STORE,
                                          'Content-Type': 'application/json', 'User-Agent': 'doolittlescuba-tools/1.0'})
    for _ in range(8):
        try:
            with urllib.request.urlopen(req, timeout=120) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:                                               # wait as long as Printful says, and say so in the log
                txt = e.read().decode()[:300]; ra = e.headers.get('Retry-After'); m = re.search(r'after (\d+) (second|minute)', txt)
                w = int(ra) if (ra or '').isdigit() else int(m[1]) * (60 if m and m[2] == 'minute' else 1) if m else 65
                print(f'  429 on {path.split("?")[0]}: Retry-After {ra}: {txt}', flush=True)
                if w > 3700 or 'Daily allowance' in txt: return {'code': 429, 'error': txt}
                time.sleep(w + 2); continue
            return {'code': e.code, 'error': e.read().decode()[:600]}
        except Exception as e:
            time.sleep(10); err = str(e)
    return {'code': 0, 'error': 'gave up'}


def slug(s): return ''.join(c if c.isalnum() else '-' for c in (s or 'x')).strip('-')


def areas(pid):
    pf = call(f'/mockup-generator/printfiles/{pid}')['result']
    dims = {p['printfile_id']: (p['width'], p['height']) for p in pf['printfiles']}
    return {v['variant_id']: {pl: dims[i] for pl, i in v['placements'].items()} for v in pf['variant_printfiles']}, pf


if sys.argv[1] == 'list':
    for pid, name in BLANKS.items():
        t = call(f'/mockup-generator/templates/{pid}')['result']
        _, pf = areas(pid)
        print(f'\n== {pid} {name} ==')
        print('  option_groups:', t.get('option_groups') or pf.get('option_groups'))
        print('  options:', t.get('options') or pf.get('options'))
        print('  available_placements:', pf.get('available_placements'))
    sys.exit()

out = sys.argv[2]; os.makedirs(out, exist_ok=True)
index = {}
ONLY = [x for x in os.environ.get('ONLY', '').split(',') if x]          # Shopify variant keys to render (default: all)
SHARD = os.environ.get('SHARD', '1/1').split('/')                         # i/n: every n-th product, so runs can share the work
PROBE = os.environ.get('ALLGROUPS') == '2'                              # only ask how many files each request counts for (use when the day's allowance is spent)
# the views the listings use (VIEWS in swim_photos.py); Printful counts every view of every placement against a daily allowance
OPTIONS = {272: ['Front', 'Back', 'Right'], 870: ['Front', 'Back'], 667: ['Front', 'Back', 'Left Front'], 468: ['Front', 'Back', 'Right Front'], 571: ['Front', 'Back', 'Right Front'], 1483: ['Front', 'Back']}
# a request counts as placements x views x (width/1000)^2 against about 10,000 a day; 1750 lets all 246 suits fit in one day (measured 22 Dec 2026)
WIDTH = int(os.environ.get('WIDTH') or 1750)
ALLGROUPS = os.environ.get('ALLGROUPS') == '1'                          # every option group (to pick views)
for at, (key, plan) in enumerate(PLAN.items()):
    if at % int(SHARD[1]) != int(SHARD[0]) - 1: continue
    if ONLY and key not in ONLY: continue
    sv = call(f'/sync/variant/{key}')['result']['sync_variant']
    det = call(f"/sync/products/{sv['sync_product_id']}")['result']
    title = det['sync_product']['name']
    vs = det['sync_variants']
    pick = next((v for v in vs if v['size'] in ('M',)), vs[len(vs) // 2])
    vid, pid = pick['variant_id'], pick['product']['product_id']
    A, _ = areas(pid)
    files = []
    for f in pick['files']:
        t = 'front' if f['type'] == 'default' else f['type']
        if t in ('preview', 'mockup') or t not in plan: continue
        w, h = A[vid][t]
        url = plan[t].replace('_clean.pdf', '_mk.jpg')
        url = url.replace('_sm-{size}.pdf', '_smk.jpg')      # one file per size: the picture has its own sheet, laid out for the seam Printful draws
        url = re.sub(r'_(rb|v[56789])\.pdf$', r'_\1_mk.jpg', url)
        files.append({'placement': t, 'image_url': url,
                      'position': {'area_width': w, 'area_height': h, 'width': w, 'height': h, 'top': 0, 'left': 0}})
    groups = ['Flat'] + ([MODEL[pid]] if pid in MODEL else [])
    body = {'variant_ids': [vid], 'format': 'jpg', 'width': WIDTH, 'files': files, 'option_groups': groups, 'options': OPTIONS[pid]}
    if ALLGROUPS:   # every view of the non-model groups, to pick the ones the listings use
        t = call(f'/mockup-generator/templates/{pid}')['result']
        body['option_groups'] = [g for g in t.get('option_groups', []) if not any(w in g for w in ("Women", "Men", "Couple", "Flat", "emplate"))]
        body['options'] = t.get('options', [])
    if PROBE:
        for w in (2000, 1500, 1400, 1000, 0):
            b = dict(body, options=OPTIONS[pid], width=w)
            if not w: b.pop('width')
            r = call(f'/mockup-generator/create-task/{pid}', 'POST', b); m = re.search(r'requested (\d+)', json.dumps(r))
            print('PROBE', BLANKS[pid], len(files), 'placements, width', w, m[1] if m else json.dumps(r)[:200], flush=True)
        continue
    r = call(f'/mockup-generator/create-task/{pid}', 'POST', body)
    if 'Daily allowance' in str(r): print('STOPPED at the daily allowance before', title, flush=True); break
    if 'result' not in r:   # group names differ: fall back to everything the generator offers
        body.pop('option_groups'); body.pop('options'); r = call(f'/mockup-generator/create-task/{pid}', 'POST', body)
    if 'result' not in r: print('ERROR', title, r); continue
    tk = r['result']['task_key']
    for _ in range(60):
        time.sleep(6)
        s = call(f'/mockup-generator/task?task_key={tk}')['result']
        if s['status'] != 'pending': break
    if s['status'] != 'completed': print('FAILED', title, s); continue
    d = os.path.join(out, slug(title)); os.makedirs(d, exist_ok=True); got = []
    for m in s['mockups']:
        shots = [(m.get('placement'), 'main', m['mockup_url'])] + [(e.get('option_group'), e.get('option') or e.get('title'), e['url']) for e in m.get('extra', [])]
        for g, o, u in shots:
            fn = f'{slug(g)}__{slug(o)}.jpg'
            if os.path.exists(os.path.join(d, fn)): continue
            urllib.request.urlretrieve(u, os.path.join(d, fn)); got.append(fn)
    index[title] = {'key': key, 'variant': vid, 'product': pid, 'files': got}
    print(f'{title}: {len(got)} images ({", ".join(got)})', flush=True)
    json.dump(index, open(os.path.join(out, 'index.json'), 'w'), indent=1)      # saved as it goes: a stopped run keeps what is done
json.dump(index, open(os.path.join(out, 'index.json'), 'w'), indent=1)
