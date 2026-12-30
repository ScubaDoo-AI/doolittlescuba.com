#!/usr/bin/env python3
"""Long sleeve rash guards: the left sleeve's flag + name + GPS 1.5 in nearer the shoulder (Eric, 29 Dec 2026: the GPS
"runs a little long down the arm"; he passed the proof and chose "Yes, swap all long sleeves").

  rg_sleeve_swap.py build SRC_DIR OUT_DIR           450 px shift at 300 dpi of every MLS / WLS / YTH / KID LEFT-SLEEVE
  rg_sleeve_swap.py register OUT_DIR BASE_URL       hand the files to Printful's library (hidden), check, write OUT_DIR/ids.json
  rg_sleeve_swap.py swap ids.json [--only BAL-L-MLS] [--apply]   sleeve_left on every sync variant; all else sent back as is
  rg_sleeve_swap.py revert ids.json [--only ...] [--apply]   back to the 7 Dec files (old_id in ids.json)
"""
import glob, hashlib, json, os, re, sys, time, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OLD = {tuple(e['key'].split('-')): e['old_md5'] for e in json.load(open(os.path.join(HERE, 'data', 'rg_sleeve_ids.json')))}     # the 7 Dec files
STORE, SHIFT = '18960047', 450
NAME = re.compile(r'^DS-RG-SIG-(LT|DK)_([A-Z0-9]+)_.*_(MLS|WLS|YTH|KID)_LEFT-SLEEVE_')
IDX = {(o['code'], o['tone'], o['cut']): o for o in json.load(open(os.path.join(HERE, 'data', 'rg_index.json'))) if o['cut'] != 'MSS'}


def call(path, method='GET', body=None):
    req = urllib.request.Request('https://api.printful.com' + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Authorization': 'Bearer ' + os.environ['PRINTFUL_TOKEN'], 'X-PF-Store-Id': STORE,
                                          'Content-Type': 'application/json', 'User-Agent': 'doolittlescuba-tools/1.0'})
    err = None
    for k in range(7):
        try:
            with urllib.request.urlopen(req, timeout=180) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            err = f'{e.code} {e.read().decode()[:400]}'
            if e.code not in (429, 500, 502, 503, 504): break
        except (urllib.error.URLError, TimeoutError) as e: err = str(e)
        time.sleep(15 * (k + 1))
    raise RuntimeError(f'{method} {path}: {err}')


def one(a):
    import numpy as np
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    p, out, k = a
    if hashlib.md5(open(p, 'rb').read()).hexdigest() != OLD[k]: raise SystemExit(f'{p}: not the 7 Dec file')
    im = Image.open(p); s = np.asarray(im.convert('RGB')); bg = s[0, 0]
    if not (s[:SHIFT] == bg).all(): raise SystemExit(f'{p}: art in the top 1.5 in')
    n = np.empty_like(s); n[:-SHIFT] = s[SHIFT:]; n[-SHIFT:] = bg
    name = os.path.basename(p).replace('.png', '_up1-5in.png'); q = os.path.join(out, name)
    Image.fromarray(n).save(q, dpi=im.info['dpi'], compress_level=6)
    return dict(key='-'.join(k), file=name, w=n.shape[1], h=n.shape[0], md5=hashlib.md5(open(q, 'rb').read()).hexdigest())


def build(src, out):
    from concurrent.futures import ProcessPoolExecutor
    os.makedirs(out, exist_ok=True); jobs = []
    for p in sorted(glob.glob(os.path.join(src, '*.png'))):
        m = NAME.match(os.path.basename(p))
        if m: jobs.append((p, out, (m.group(2), 'L' if m.group(1) == 'LT' else 'D', m.group(3))))
    if {j[2] for j in jobs} != set(IDX) or len(jobs) != len(IDX): raise SystemExit('sources and index do not match one to one')
    with ProcessPoolExecutor() as ex: man = list(ex.map(one, jobs))
    json.dump(man, open(os.path.join(out, 'ids.json'), 'w'), indent=0); print(len(man), 'sleeves built')


def register(out, base):
    f = os.path.join(out, 'ids.json'); man = json.load(open(f)); got = {}
    for e in man:
        got[e['key']] = call('/v2/files', 'POST', {'role': 'printfile', 'url': f'{base.rstrip("/")}/{e["file"]}', 'filename': e['file'], 'visible': False})['data']; time.sleep(.6)
    for _ in range(60):
        wait = [k for k, d in got.items() if d.get('status') == 'waiting']
        if not wait: break
        time.sleep(8)
        for k in wait: got[k] = call(f'/v2/files/{got[k]["id"]}')['data']; time.sleep(.55)
    bad = 0
    for e in man:
        d = got[e['key']]; e['id'] = d['id']
        if not (d.get('status') == 'ok' and d.get('hash') == e['md5'] and (d.get('width'), d.get('height')) == (e['w'], e['h'])): bad += 1; print('NOT OK', e['file'], d)
    json.dump(man, open(f, 'w'), indent=0); print(len(man) - bad, 'stored and identical,', bad, 'bad')
    if bad: sys.exit(1)


def left(v): return next((f for f in v['files'] if f['type'] == 'sleeve_left'), {})
keep = lambda fs: sorted((f['type'], f['hash']) for f in fs if f['type'] not in ('preview', 'mockup', 'sleeve_left'))


def swap(new, only, apply):
    n = dict(done=0, already=0, fail=0, products=0)
    for k, o in sorted(IDX.items()):
        key = '-'.join(k)
        if only and key not in only: continue
        e = new[key]; n['products'] += 1
        det = call(f'/sync/products/{o["sync_id"]}')['result']; before = {}
        for v in det['sync_variants']:
            cur = left(v).get('hash'); before[v['id']] = keep(v['files'])
            if cur == e['md5']: n['already'] += 1; continue
            if cur not in e['from']: n['fail'] += 1; print('UNEXPECTED sleeve file, left alone:', v['name'], cur); continue
            files = [{'type': 'front' if f['type'] == 'default' else f['type'], 'id': e['id'] if f['type'] == 'sleeve_left' else f['id']}
                     for f in v['files'] if f['type'] not in ('preview', 'mockup')]
            if not apply: continue
            try: call(f'/sync/variant/{v["id"]}', 'PUT', {'files': files, 'options': v.get('options') or []})
            except RuntimeError as x: n['fail'] += 1; print('ERROR', v['name'], x); continue
            n['done'] += 1; time.sleep(.5)
        if apply:      # read back: the new sleeve on every size, the other three files unchanged
            vs = call(f'/sync/products/{o["sync_id"]}')['result']['sync_variants']
            ok = len(vs) == len(o['variants']) and all(left(v).get('hash') == e['md5'] and keep(v['files']) == before[v['id']] and v.get('synced') for v in vs)
            if not ok: n['fail'] += 1
            print('ok ' if ok else 'BAD', key, len(vs), 'sizes', flush=True)
        else: print('dry', key, len(det['sync_variants']), 'sizes', flush=True)
    print(json.dumps(n)); sys.exit(1 if n['fail'] else 0)


if __name__ == '__main__':
    a = sys.argv[1:]; only = a[a.index('--only') + 1].split(',') if '--only' in a else None; apply = '--apply' in a
    if a[0] == 'build': build(a[1], a[2])
    elif a[0] == 'register': register(a[1], a[2])
    else:
        new = {e['key']: e for e in json.load(open(a[1]))}
        if a[0] == 'swap': swap({k: dict(id=e['id'], md5=e['md5'], **{'from': [e['old_md5']]}) for k, e in new.items()}, only, apply)
        elif a[0] == 'revert': swap({k: dict(id=e['old_id'], md5=e['old_md5'], **{'from': [e['md5']]}) for k, e in new.items()}, only, apply)
        else: sys.exit(__doc__)
