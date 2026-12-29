#!/usr/bin/env python3
"""Printful mockups of the long sleeve rash guards with only the left sleeve printed, old and new art (29 Dec 2026). The two are
compared to move the sleeve art in the shop's own photos (tools/rg_sleeve_photos.py). Mockup tasks only; no product changes.
  rg_sleeve_mocks.py small SRC_DIR NEW_DIR OUT              quarter-size copies: OUT/<KEY>_old.png, OUT/<KEY>_new.png
  rg_sleeve_mocks.py probe BASE_URL OUT                     one product per cut, every view Printful offers
  rg_sleeve_mocks.py render BASE_URL OUT [KEY,KEY]          the views named in VIEWS, both sleeves
"""
import glob, json, os, re, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rg_sleeve_swap as R
VIEWS = {}      # cut -> [groups, options], filled from the probe; each result's first view is named 'main', so two views in one default group overwrite each other
p = os.path.join(R.HERE, 'data', 'rg_sleeve_views.json')
if os.path.exists(p): VIEWS = json.load(open(p))


def small(src, new, out):
    from PIL import Image
    from concurrent.futures import ThreadPoolExecutor
    Image.MAX_IMAGE_PIXELS = None; os.makedirs(out, exist_ok=True); jobs = []
    for d, tag in ((src, 'old'), (new, 'new')):
        for f in glob.glob(os.path.join(d, '*.png')):
            m = R.NAME.match(os.path.basename(f))
            if m: jobs.append((f, os.path.join(out, f"{m.group(2)}-{'L' if m.group(1) == 'LT' else 'D'}-{m.group(3)}_{tag}.png")))
    def go(j):
        with Image.open(j[0]) as im: im.convert('RGB').reduce(4).save(j[1])
    with ThreadPoolExecutor(4) as ex: list(ex.map(go, jobs))
    print(len(jobs), 'small copies')


def task(key, tag, base, out, groups, options):
    k = tuple(key.split('-')); o = R.IDX[k]; f = o['files']['sleeve_left']; w, h = f['w'] // 2, f['h'] // 2     # print area at 150 dpi
    vid = list(o['variants'].values())[len(o['variants']) // 2]
    body = {'variant_ids': [vid], 'format': 'jpg', 'width': 1000,
            'files': [{'placement': 'sleeve_left', 'image_url': f'{base}/{key}_{tag}.png',
                       'position': {'area_width': w, 'area_height': h, 'width': w, 'height': h, 'top': 0, 'left': 0}}]}
    if groups: body['option_groups'] = groups
    if options: body['options'] = options
    return R.call(f'/mockup-generator/create-task/{o["product_id"]}', 'POST', body)['result']['task_key']


def fetch(tk, key, tag, out):
    for _ in range(60):
        r = R.call(f'/mockup-generator/task?task_key={tk}')['result']
        if r['status'] != 'pending': break
        time.sleep(4)
    if r['status'] != 'completed': print('FAILED', key, tag, str(r)[:300], flush=True); return 1
    n = 0
    for m in r['mockups']:
        for e in [dict(title='main', option='', option_group='', url=m['mockup_url'])] + (m.get('extra') or []):
            s = re.sub(r'[^A-Za-z0-9]+', '-', f"{e.get('option_group')}__{e.get('option') or e.get('title')}")
            open(os.path.join(out, f'{key}_{tag}__{s}.jpg'), 'wb').write(urllib.request.urlopen(urllib.request.Request(e['url'], headers={'User-Agent': 'doolittlescuba-tools/1.0'}), timeout=120).read()); n += 1
    print(key, tag, n, 'pictures', flush=True); return 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'small': small(*a[1:4]); sys.exit()
    base, out = a[1].rstrip('/'), a[2]; os.makedirs(out, exist_ok=True); bad = 0
    if a[0] == 'probe' and len(a) > 3 and a[3]:                              # which filters give which view, for the named products
        for key in a[3].split(','):
            for n, (g, op) in enumerate([([], []), (['Default'], []), ([], ['Left sleeve']), ([], ['Left']), (['Default'], ['Front', 'Back', 'Left', 'Left sleeve'])]):
                try: tk = task(key, 'old', base, out, g, op)
                except RuntimeError as e: print(key, n, g, op, str(e)[:120], flush=True); continue
                d = os.path.join(out, str(n)); os.makedirs(d, exist_ok=True); print(n, g, op); bad += fetch(tk, key, 'old', d); time.sleep(5)
    elif a[0] == 'probe':
        for cut in ('MLS', 'WLS', 'YTH', 'KID'):
            o = R.IDX[('BAL', 'D', cut)]; pf = R.call(f'/mockup-generator/printfiles/{o["product_id"]}')['result']
            print(cut, pf['option_groups'], pf['options'])
            bad += fetch(task(f'BAL-D-{cut}', 'old', base, out, pf['option_groups'], pf['options']), f'BAL-D-{cut}', 'old', out)
    else:
        only = a[3].split(',') if len(a) > 3 and a[3] else None; todo = []
        for k in sorted(R.IDX):
            key = '-'.join(k)
            if only and key not in only: continue
            for tag in ('old', 'new'):
                g, op = VIEWS[k[2]]; todo.append((task(key, tag, base, out, g, op), key, tag)); time.sleep(2)
                if len(todo) >= 6: bad += fetch(*todo.pop(0), out)
        for t in todo: bad += fetch(*t, out)
    sys.exit(1 if bad else 0)
