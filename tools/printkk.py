#!/usr/bin/env python3
"""PrintKK: read its API docs and call its API (read-only by default).

  tools/printkk.py docs [page ...]       print the text of api-docs.printkk.com pages (the site is JS-rendered;
                                         this reads the page bundles). No page = list the pages.
  tools/printkk.py get <path> [k=v ...]  signed GET, e.g. /api/v1/general/ping
Env: PRINTKK_KEY (api-key), PRINTKK_SECRET (secret key).
Signing (docs, Authentication): HMAC-SHA256(secret, "{METHOD}\\n{PATH}\\n{sorted k=v joined by &}") as hex,
over the parameters including timestamp (ms) and recvWindow.
"""
import os, sys, re, json, time, hmac, hashlib, urllib.request, urllib.parse, urllib.error

DOCS = 'https://api-docs.printkk.com'
API = os.environ.get('PRINTKK_API', 'https://api.printkk.com')


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (doolittlescuba audit)'})
    with urllib.request.urlopen(req, timeout=60) as r: return r.read().decode('utf-8', 'replace')


def docs(pages):
    html = fetch(DOCS + '/')
    assets = sorted(set(re.findall(r'(?:src|href)="(/assets/[^"]+\.js)"', html)))
    print('index assets:', assets)
    # VitePress: pages live in /assets/<path>_<name>.md.<hash>.js; the app chunk lists them
    names = set()
    for a in assets:
        try: js = fetch(DOCS + a)
        except Exception as e: print('skip', a, e); continue
        names |= set(re.findall(r'["\']((?:custom|api|guide|en)[A-Za-z0-9_/.-]*?\.md\.[A-Za-z0-9_-]+\.js)["\']', js))
        names |= set(re.findall(r'assets/([A-Za-z0-9_.-]+\.md\.[A-Za-z0-9_-]+\.js)', js))
        if not pages:
            for m in re.findall(r'(/(?:custom|api)[A-Za-z0-9_/.-]*\.html)', js): names.add(m)
    names = sorted(names)
    print('pages/bundles found:', len(names)); [print(' ', n) for n in names[:400]]
    for p in pages:
        hits = [n for n in names if p.lower() in n.lower()]
        for n in hits[:6]:
            url = DOCS + ('/assets/' + n.split('assets/')[-1] if not n.startswith('/') else n)
            try: t = fetch(url)
            except Exception as e: print('fail', url, e); continue
            t = t.encode().decode('unicode_escape', 'ignore') if '\\u' in t else t
            t = re.sub(r'<[^>]+>', ' ', t); t = re.sub(r'\s+', ' ', t)
            print(f'\n===== {n} =====\n{t[:20000]}')


RECV = '60000'                                              # PrintKK's maximum; its servers answer slowly
_SKEW = {}

# PrintKK's servers often drop the opening handshake. Left alone, Linux keeps trying the same address for about 130 s, by which time
# the signed timestamp is out of its 60 s window and the call is refused ("Param validation error"). Give up on an address after 6 s.
import socket
_connect = socket.create_connection
def _quick_connect(address, timeout=60, *a, **k):
    s = _connect(address, 6, *a, **k); s.settimeout(timeout if isinstance(timeout, (int, float)) else 60); return s
socket.create_connection = _quick_connect


def now_ms():
    """Our clock corrected to PrintKK's (GET /api/v1/general/time, unsigned), so the timestamp sits inside the window."""
    if 'd' not in _SKEW:
        _SKEW['d'] = 0
        try:
            t0 = time.time()
            with urllib.request.urlopen(urllib.request.Request(API + '/api/v1/general/time', headers={
                    'Api-Key': os.environ.get('PRINTKK_KEY', ''), 'Accept': '*/*'}), timeout=60) as r:
                d = json.loads(r.read().decode()).get('data') or {}
            srv = next((int(v) for v in (d.values() if isinstance(d, dict) else [d]) if str(v).isdigit()), None)
            if srv: _SKEW['d'] = srv - int((t0 + time.time()) / 2 * 1000)
            print('PrintKK clock offset ms:', _SKEW['d'], flush=True)
        except Exception as e: print('server time unavailable:', e, flush=True)
    return str(int(time.time() * 1000))       # no correction: PrintKK runs ~30 s ahead, inside the 60 s window; a future timestamp is refused


def ser(v):
    if isinstance(v, list): return '[' + ', '.join(ser(x) for x in v) + ']'
    if isinstance(v, dict): return '{' + ', '.join(f'{k}={ser(x)}' for k, x in v.items()) + '}'
    if isinstance(v, bool): return str(v).lower()
    return str(v)


def sign(method, path, params):
    n = {k: ser(v) for k, v in params.items() if k not in ('signature', 'file') and v not in (None, '', 'null')}
    s = '&'.join(f'{k}={n[k]}' for k in sorted(n))
    return hmac.new(os.environ['PRINTKK_SECRET'].encode(), f'{method.upper()}\n{path}\n{s}'.encode(), hashlib.sha256).hexdigest()


def call(method, path, params=None, tries=10):
    """Signed request. GET/DELETE: params in the query; POST/PUT: JSON body. → (status, json|text)"""
    for k in range(tries):
        p = dict(params or {}); p.update(timestamp=now_ms(), recvWindow=RECV)
        p['signature'] = sign(method, path, p)
        h = {'Api-Key': os.environ['PRINTKK_KEY'], 'Accept': '*/*'}
        if method not in ('GET', 'DELETE'): h['Content-Type'] = 'application/json'
        if method in ('GET', 'DELETE'):
            q = urllib.parse.urlencode({x: (ser(y) if isinstance(y, (list, dict)) else y) for x, y in p.items()})
            req = urllib.request.Request(f'{API}{path}?{q}', headers=h, method=method)
        else:
            req = urllib.request.Request(API + path, data=json.dumps(p).encode(), headers=h, method=method)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                t = r.read().decode() or '{}'; return r.status, json.loads(t)
        except urllib.error.HTTPError as e:
            t = e.read().decode()[:2000]
            if e.code in (429, 400) and k < tries - 1:   # PrintKK's 400 'Param validation error' is intermittent; a 400 creates nothing
                time.sleep(3 * (k + 1)); continue
            return e.code, t
        except urllib.error.URLError as e:
            if k < tries - 1: time.sleep(5); continue
            return 0, str(e)


def get(path, extra=None):
    return call('GET', path, extra)


def order_items(ids):
    """orderitems <id> ... — what our own PrintKK orders hold: design and size only. The recipient is never read out
    (this repo's job logs are public)."""
    for kid in ids:
        st, r = call('GET', f'/api/v1/order/{kid}')
        d = (r.get('data') if isinstance(r, dict) else None) or {}
        print(f"== order {kid}: {st} {d.get('orderStatus')}")
        for p in d.get('orderProducts') or []:
            code = p.get('designCode'); g = get(f'/api/v1/design/{code}')[1] if code else {}
            g = (g.get('data') if isinstance(g, dict) else None) or {}
            print('ITEM', json.dumps({'q': p.get('quantity'), 'design': code, 'size': p.get('designSpecificationName'),
                                      'name': p.get('designName') or g.get('designName'), 'tags': g.get('designTags'), 'code': p.get('code'), 'title': p.get('name'), 'picture': p.get('mainImageUrl')}))


def catalog(out='printkk_catalog.json', detail_words=None):
    """Product list (all pages) → out; with detail_words, also the detail of every product whose name holds one."""
    prods, cur = [], 1
    while True:
        c, r = call('GET', '/api/v1/product/page', {'current': cur, 'size': 50})
        if c != 200 or not isinstance(r, dict): print('page fail', c, str(r)[:500], flush=True); break
        d = r.get('data') or {}
        recs = d.get('records') or []
        prods += recs; print('page', cur, len(recs), 'total', d.get('total'), flush=True)
        if not recs or len(prods) >= int(d.get('total') or 0): break
        cur += 1; time.sleep(1.05)
    res = {'products': prods, 'details': {}}
    json.dump(res, open(out, 'w'), indent=1)
    if detail_words:
        words = [w.lower().replace('_', ' ') for w in detail_words]
        pick = [p for p in prods if any(w in (p.get('productName') or '').lower() for w in words)]
        print('details for', len(pick), 'products', flush=True)
        for i, p in enumerate(pick):
            time.sleep(1.05)
            c, r = call('GET', f'/api/v1/product/{p["productCode"]}')
            res['details'][p['productCode']] = r.get('data') if isinstance(r, dict) else {'error': c, 'text': r}
            if i % 25 == 0:
                print('detail', i, p['productCode'], flush=True); json.dump(res, open(out, 'w'), indent=1)
        json.dump(res, open(out, 'w'), indent=1)
    print('saved', out, len(prods), 'products,', len(res['details']), 'details', flush=True)


def search(words, out='printkk_catalog.json'):
    """Name search (fuzzy) for each word, all pages → out {word: [products]}."""
    res = {}
    for w in words:
        q = w.replace('_', ' '); got, cur = [], 1
        while True:
            time.sleep(1.05)
            c, r = call('GET', '/api/v1/product/page', {'current': cur, 'size': 50, 'productName': q})
            if c != 200 or not isinstance(r, dict): print('fail', q, cur, c, str(r)[:200], flush=True); break
            d = r.get('data') or {}; recs = d.get('records') or []
            got += recs
            if not recs or len(got) >= int(d.get('total') or 0): break
            cur += 1
        res[q] = got; print(q, len(got), flush=True)
        json.dump(res, open(out, 'w'), indent=1)


def details(codes, out='printkk_catalog.json'):
    res = {}
    for c in codes:
        time.sleep(1.05)
        st, r = call('GET', f'/api/v1/product/{c}')
        res[c] = r.get('data') if isinstance(r, dict) else {'error': st, 'text': r}
        print(c, st, flush=True)
        json.dump(res, open(out, 'w'), indent=1)


def check_link(plan='tools/data/printkk_link.json'):
    """Read-only: every suit in the plan against its PrintKK design (exists, right base product, same sizes).
    Writes printkk_catalog.json: suit handle -> design name, tags and the size codes."""
    from concurrent.futures import ThreadPoolExecutor
    P = json.load(open(plan, encoding='utf-8')); out, bad, found, skus = {}, [], {}, {}

    def page(a):
        st, r = call('GET', '/api/v1/design/page', {'current': a[1], 'size': 50, 'productCode': a[0]})
        if st != 200: sys.exit(f'design page {a}: {st} {str(r)[:200]}')
        print('page', a, len(r['data']['records']), 'of', r['data']['total'], flush=True)
        return a[0], r['data']
    with ThreadPoolExecutor(4) as ex:                          # the list carries the size codes; PrintKK answers slowly
        first = list(ex.map(page, [(b, 1) for b in sorted({o['base'] for o in P})]))
        rest = list(ex.map(page, [(b, n) for b, d in first for n in range(2, -(-d['total'] // 50) + 1)]))
    for b, d in first + rest: found.update({r['designCode']: dict(r, base=b) for r in d['records']})
    for o in P:
        d = found.get(o['design']) or {}
        sizes = {s['designSpecificationName']: s['designSpecificationCode'] for s in d.get('designSpecifications') or []}
        out[o['handle']] = dict(name=d.get('designName'), tags=d.get('designTags'), base=d.get('base'), sizes=sizes)
        why = []
        if not d: why.append('no such design')
        elif d['base'] != o['base']: why.append('other product')
        for v in o['variants']:
            n = v['size'] if len(o['variants']) > 1 else next(iter(sizes), None) if len(sizes) == 1 else None
            if n == '2XL' and n not in sizes: n = 'XXL'             # the long sleeve two-piece calls it XXL
            if n in sizes: skus[v['sku']] = [o['design'], n, sizes[n]]
            else: why.append('no size ' + v['size'])
        if why: bad.append(o['handle']); print('PROBLEM', o['handle'], o['design'], why, sizes)
    json.dump(dict(suits=out, skus=skus), open('printkk_catalog.json', 'w'), indent=1, ensure_ascii=False)
    print('checked:', len(P), 'suits,', len(skus), 'sizes, problems:', len(bad))


def designs(out='printkk_catalog.json'):
    """Read-only: every design in our PrintKK account: code, name, tags, base product, sizes."""
    from concurrent.futures import ThreadPoolExecutor

    def page(n):
        st, r = call('GET', '/api/v1/design/page', {'current': n, 'size': 50})
        if st != 200: sys.exit(f'design page {n}: {st} {str(r)[:200]}')
        print('page', n, len(r['data']['records']), 'of', r['data']['total'], flush=True)
        return r['data']
    first = page(1); recs = first['records'][:]
    print('fields', sorted(recs[0]) if recs else None)
    with ThreadPoolExecutor(4) as ex:
        for d in ex.map(page, range(2, -(-first['total'] // 50) + 1)): recs += d['records']
    keep = [{'code': r.get('designCode'), 'name': r.get('designName'), 'tags': r.get('designTags'), 'product': r.get('productCode'),
             'productName': r.get('productName'), 'status': r.get('status') or r.get('publishStatus'),
             'created': r.get('createTime') or r.get('createdAt'),
             'sizes': [x.get('designSpecificationName') for x in r.get('designSpecifications') or []]} for r in recs]
    json.dump(keep, open(out, 'w'), indent=1, ensure_ascii=False); print('designs', len(keep))


def shrink(raw, name, max_side=3000, max_bytes=8 * 1024 * 1024):
    """Big files outlast PrintKK's 60 s signature window in transit (slow link, then 400). Scale down to max_side and
    re-encode: PNG (keeps transparency, optimized) or JPEG q90; smaller again until under max_bytes."""
    try:
        from PIL import Image
        import io
        Image.MAX_IMAGE_PIXELS = None
        im = Image.open(io.BytesIO(raw)); im.load()
        side = max_side
        while True:
            w, h = im.size; k = min(1.0, side / max(w, h))
            j = im.resize((max(1, int(w * k)), max(1, int(h * k))), Image.LANCZOS) if k < 1 else im
            buf = io.BytesIO()
            if j.mode in ('RGBA', 'LA', 'P') and name.lower().endswith('.png'):
                j.save(buf, 'PNG', optimize=True); out_name = os.path.splitext(name)[0] + '.png'
            else:
                j.convert('RGB').save(buf, 'JPEG', quality=90); out_name = os.path.splitext(name)[0] + '.jpg'
            if buf.tell() <= max_bytes or side <= 1200: break
            side = int(side * 0.8)
        print(f'shrunk {len(raw) // 1024} KB to {buf.tell() // 1024} KB ({j.size[0]}x{j.size[1]})', flush=True)
        return buf.getvalue(), out_name
    except Exception as e:
        print('shrink skipped:', e, flush=True); return raw, name


def upload(url, name, keep=False):
    """Download url, upload it to PrintKK's image library → imageId. keep=True uploads the file at full size (no shrink)."""
    import uuid
    try: raw = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=300).read()
    except Exception as e: print('download failed', url[-80:], e, flush=True); return None
    if raw[:4] == b'%PDF':                                  # PrintKK takes JPG/PNG only: render the PDF's first page at 150 dpi
        import subprocess, tempfile
        with tempfile.TemporaryDirectory() as td:
            open(f'{td}/a.pdf', 'wb').write(raw)
            for dpi, q in ((150, 92), (120, 88), (100, 85)):       # JPEG under PrintKK's 100 MB limit (PNG was over)
                subprocess.run(['pdftoppm', '-r', str(dpi), '-jpeg', '-jpegopt', f'quality={q}', '-singlefile', f'{td}/a.pdf', f'{td}/a'], check=True)
                raw = open(f'{td}/a.jpg', 'rb').read()
                if len(raw) < 80 * 1024 * 1024: break
        name = os.path.splitext(name)[0] + '.jpg'
        print('converted PDF to JPEG', len(raw) // 1024, 'KB', flush=True)
    if not keep: raw, name = shrink(raw, name)
    return upload_raw(raw, name)


def upload_raw(raw, name):
    """Upload file bytes to PrintKK's image library as they are → imageId."""
    import uuid
    path = '/api/v1/image'
    stem, ext = os.path.splitext(name); name = stem[:50 - len(ext)] + ext          # PrintKK: 50 characters, keep the extension
    for k in range(14):
        f = {'fileName': name[:50], 'folderId': '0', 'timestamp': now_ms(), 'recvWindow': RECV}
        f['signature'] = sign('POST', path, f)
        b = uuid.uuid4().hex; body = b''
        for kk, vv in f.items():
            body += f'--{b}\r\nContent-Disposition: form-data; name="{kk}"\r\n\r\n{vv}\r\n'.encode()
        mime = 'image/png' if name.lower().endswith('.png') else 'image/jpeg'
        body += f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{name[:50]}"\r\nContent-Type: {mime}\r\n\r\n'.encode() + raw + f'\r\n--{b}--\r\n'.encode()
        req = urllib.request.Request(API + path, data=body, method='POST', headers={
            'Api-Key': os.environ['PRINTKK_KEY'], 'Accept': '*/*', 'Content-Type': f'multipart/form-data; boundary={b}'})
        try:
            with urllib.request.urlopen(req, timeout=300) as r: res = json.loads(r.read().decode())
            print('upload', name, json.dumps(res)[:300], flush=True)
            d = res.get('data') or {}
            if res.get('code') not in (200, None) or not (d.get('imageId') or d.get('id')):
                if k < 13: time.sleep(min(20, 5 * (k + 1))); continue
                return None
            return d.get('imageId') or d.get('id')
        except urllib.error.HTTPError as e:
            t = e.read().decode()[:500]; print('upload fail', e.code, t, flush=True)
            if e.code in (400, 429) and k < 13: time.sleep(min(20, 5 * (k + 1))); continue
            return None
        except Exception as e:                                   # a hung connection: try again
            print('upload error', repr(e)[:200], flush=True)
            if k < 13: time.sleep(2); continue
            return None


def design(code, areas, tags, fill='contain', keep=False):
    """areas: {printAreaName: url}. Looks up the product's area codes, uploads each file, creates the design,
    waits for the task → design detail."""
    st, r = call('GET', f'/api/v1/product/{code}')
    if st != 200: print('product', code, st, r); return None
    prod = r['data']; group = None
    for g in prod['productPrintAreas']:
        names = {a['printAreaName']: a['printAreaCode'] for a in g['printAreas']}
        if all(n in names for n in areas): group = (g['isWhole'], names); break
    if not group: print('no print-area group has', list(areas), prod['productPrintAreas']); return None
    pa = []
    for n, url in areas.items():
        img = url[4:] if url.startswith('img:') else upload(url, url.split('/')[-1].split('?')[0], keep=keep)   # img:<id> reuses an upload
        if not img: return None
        pa.append({'imageFillingMode': fill, 'imageId': img, 'printAreaCode': group[1][n]})
    body = {'designTags': tags[:10], 'isWhole': group[0], 'productCode': code, 'productPrintAreas': pa}
    st, r = call('POST', '/api/v1/design', body)
    print('design create', st, json.dumps(r)[:600], flush=True)
    task = r.get('data') if isinstance(r, dict) else None
    if isinstance(task, dict): task = task.get('taskId')
    if not task: return r
    for k in range(30):
        time.sleep(10)
        st, t = call('GET', f'/api/v1/design/task/{task}')
        print('task', st, json.dumps(t)[:600], flush=True)
        if isinstance(t, dict) and (t.get('data') or {}).get('designTaskStatus') == 'completed':
            code_ = (t['data'].get('designCode') or (t['data'].get('designCodes') or [None])[0])
            if code_:
                st, dd = call('GET', f'/api/v1/design/{code_}'); print('design detail', st, json.dumps(dd)[:3000], flush=True)
            return t
    return None


BP_VER = os.environ.get('BP_VER', 'v2')   # v3 (6 Dec evening): back turned 180° so it mirrors the front's outline
BP_BACK = {'v2': 'back-kk', 'v3': 'back-kk3', 'v4': 'back-kk4'}[BP_VER]   # v4 (7 Dec): grouper 05 only, blue gill dot removed
BP_FRONT = {'v4': 'bp-backs-2026-12-06/ds-bp-{k}-front-kk4.jpg'}.get(BP_VER, 'printkk-art/ds-bp-{k}-front-kk.jpg')
BP_KK = os.environ.get('BP_STATE', f'tools/data/printkk_bp_covers_{BP_VER}.json')
BP_BAD = {'nLcZjvndwji'}          # 6 Dec pilot made with fill=cover: art zoomed in. Never use.
BP_NAMES = {1: 'West Indian Manatee', 2: 'Atlantic Tarpon', 3: 'Great Barracuda', 4: 'Sandbar Shark', 5: 'Goliath Grouper',
            6: 'Atlantic Sailfish', 7: 'Bottlenose Dolphin', 8: 'Harbor Seal', 9: 'Whale Shark', 11: 'Green Sea Turtle',
            12: 'Giant Pacific Octopus', 13: 'Purple Nudibranch', 14: 'Pineapple Sea Cucumber', 15: 'Caribbean Spiny Lobster',
            16: 'Red Lionfish', 17: 'Seahorse', 18: 'Humboldt Squid', 19: 'Scuba Tank', 21: 'Hard-Hat Diver', 22: 'Mermaid Tail',
            23: 'Kelp Forest', 24: 'Cenote'}


def bpcovers(nums=None):
    """Body pillow covers (HTWX8R), corrected backs (6 Dec): a NEW design per pillow, same front as before, new back,
    full-size portrait art. Published designs are immutable, so the shop products are re-synced to these by hand.
    State → BP_KK {NN: {design_code, spec_code, task}}."""
    raw = 'https://raw.githubusercontent.com/ScubaDoo-AI/doolittlescuba.com'
    st = json.load(open(BP_KK)) if os.path.exists(BP_KK) else {}
    c, r = call('GET', '/api/v1/product/HTWX8R'); g = r['data']['productPrintAreas'][0]
    area = {a['printAreaName']: a['printAreaCode'] for a in g['printAreas']}
    for n in (nums or sorted(BP_NAMES)):
        k = f'{n:02d}'
        if st.get(k, {}).get('design_code'): print(k, 'done already', st[k]['design_code'], flush=True); continue
        code = bp_existing(k)
        if code: finish_bp(st, k, n, None, code); continue
        f = upload(f'{raw}/' + BP_FRONT.format(k=k), BP_FRONT.format(k=k).split('/')[-1], keep=True)
        b = upload(f'{raw}/bp-backs-2026-12-06/ds-bp-{k}-{BP_BACK}.jpg', f'ds-bp-{k}-back-{BP_VER}-kk.jpg', keep=True)
        if not (f and b): print(k, 'upload failed', flush=True); continue
        body = {'designTags': [f'DS-BP-{k}', f'cover-{BP_VER}'], 'isWhole': g['isWhole'], 'productCode': 'HTWX8R',
                'productPrintAreas': [{'imageFillingMode': 'contain', 'imageId': f, 'printAreaCode': area['Front']},
                                      {'imageFillingMode': 'contain', 'imageId': b, 'printAreaCode': area['Back']}]}
        c, r = call('POST', '/api/v1/design', body)
        task = r.get('data') if isinstance(r, dict) and r.get('code') == 200 else None
        if isinstance(task, dict): task = task.get('taskId')
        code = None
        if task:
            for i in range(30):
                time.sleep(8)
                c, t = call('GET', f'/api/v1/design/task/{task}')
                d = (t.get('data') or {}) if isinstance(t, dict) else {}
                if d.get('designCode') or d.get('designTaskStatus') in ('completed', 'failed'): break
            code = d.get('designCode')
        if not code:                                   # a 504 can still create the design: look before giving up
            for i in range(6):
                time.sleep(15); code = bp_existing(k)
                if code: break
        if not code: print(k, 'design not found after create', c, str(r)[:200], flush=True); continue
        finish_bp(st, k, n, task, code)


def bp_existing(k):
    """The cover-v2 design already made for pillow k, if any (tags DS-BP-k + cover-v2)."""
    c, r = call('GET', '/api/v1/design/page', {'current': 1, 'size': 50, 'designTag': f'DS-BP-{k}'})
    for d in ((r.get('data') or {}).get('records') or []) if isinstance(r, dict) else []:
        if f'cover-{BP_VER}' in (d.get('designTags') or []) and d['designCode'] not in BP_BAD: return d['designCode']
    return None


def finish_bp(st, k, n, task, code):
    c, dd = call('GET', f'/api/v1/design/{code}')
    spec = ((dd.get('data') or {}).get('designSpecifications') or [{}])[0]
    nm = f'Body Pillow Cover 20x54 DS-BP-{k} {BP_NAMES[n]} {BP_VER}'
    call('PUT', f'/api/v1/design/{code}', {'designName': nm})
    st[k] = {'task': task, 'design_code': code, 'spec_code': spec.get('designSpecificationCode'),
             'image': (dd.get('data') or {}).get('designMainImageUrl'), 'name': nm}
    print(k, json.dumps(st[k]), flush=True)
    json.dump(st, open(BP_KK, 'w'), indent=1)


MANIFEST, STATE = 'tools/data/printkk_manifest.json', 'tools/data/printkk_designs.json'


def batch(limit=1000, minutes=50):
    """Build designs from the manifest that are not in the state file yet; the state is saved after each one.
    State: {"designs": {shopify_product_id: {...}}, "images": {url: imageId}}."""
    man = json.load(open(MANIFEST))
    st = json.load(open(STATE)) if os.path.exists(STATE) else {'designs': {}, 'images': {}}
    t_end, done, prod_cache = time.time() + minutes * 60, 0, {}
    todo = [m for m in man if m['shopify_product_id'] not in st['designs']]
    print('to build:', len(todo), 'of', len(man), flush=True)
    for m in todo[:limit]:
        if time.time() > t_end: print('time budget reached', flush=True); break
        if m['printkk'] not in prod_cache:
            c, r = call('GET', f"/api/v1/product/{m['printkk']}")
            if c != 200: print('product fail', m['printkk'], c, str(r)[:200], flush=True); continue
            prod_cache[m['printkk']] = r['data']
        prod = prod_cache[m['printkk']]
        group = next(((g['isWhole'], {a['printAreaName']: a['printAreaCode'] for a in g['printAreas']}) for g in prod['productPrintAreas']
                      if all(n in {a['printAreaName'] for a in g['printAreas']} for n in m['areas'])), None)
        if not group: print('no area group', m['name'], list(m['areas']), flush=True); continue
        pa, ok = [], True
        for n, url in m['areas'].items():
            img = st['images'].get(url) or upload(url, url.split('/')[-1].split('?')[0])
            if not img: ok = False; break
            st['images'][url] = img
            pa.append({'imageFillingMode': m['fill'], 'imageId': img, 'printAreaCode': group[1][n]})
        if not ok: print('upload failed', m['name'], flush=True); json.dump(st, open(STATE, 'w'), indent=1); continue
        c, r = call('POST', '/api/v1/design', {'designTags': m['tags'][:10], 'isWhole': group[0], 'productCode': m['printkk'], 'productPrintAreas': pa})
        task = r.get('data') if isinstance(r, dict) and r.get('code') == 200 else None
        if not task: print('design fail', m['name'], c, str(r)[:200], flush=True); continue
        st['designs'][m['shopify_product_id']] = {'name': m['name'], 'sku_stem': m['sku_stem'], 'printkk_product': m['printkk'],
                                                 'task': task, 'order_colour': m.get('order_colour'), 'design_code': None}
        done += 1; print('built', done, m['name'], task, flush=True)
        json.dump(st, open(STATE, 'w'), indent=1)
    # resolve finished tasks to design codes
    for k, v in st['designs'].items():
        if v.get('design_code') or time.time() > t_end + 300: continue
        c, t = call('GET', f"/api/v1/design/task/{v['task']}")
        if c == 200 and isinstance(t, dict) and (t.get('data') or {}).get('designCode'): v['design_code'] = t['data']['designCode']
    json.dump(st, open(STATE, 'w'), indent=1)
    print('designs in state:', len(st['designs']), 'with code:', sum(1 for v in st['designs'].values() if v.get('design_code')), flush=True)


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    if sys.argv[1] == 'raw':
        for u in sys.argv[2:]:
            t = fetch(u if u.startswith('http') else DOCS + u); print(f'\n===== {u} ({len(t)} chars) =====\n{t[:400000]}')
    elif sys.argv[1] == 'docs': docs(sys.argv[2:])
    elif sys.argv[1] == 'design':          # design <productCode> <Area>=<url> ... tag=<t> ... [fill=cover] [keep=1]
        if os.environ.get('PRINTKK_WRITE') != '1': sys.exit('design needs the PrintKK build job (writes to PrintKK)')
        a = dict(x.split('=', 1) for x in sys.argv[3:])
        tags = [v for k, v in [x.split('=', 1) for x in sys.argv[3:]] if k == 'tag']
        fill = a.pop('fill', 'contain'); keep = a.pop('keep', '') == '1'      # keep=1 uploads full size, no shrink
        a = {k: v for k, v in a.items() if k != 'tag'}
        design(sys.argv[2], a, tags, fill, keep)
    elif sys.argv[1] == 'batch':
        if os.environ.get('PRINTKK_WRITE') != '1': sys.exit('batch needs the PrintKK build job (writes to PrintKK)')
        batch(int(sys.argv[2]) if len(sys.argv) > 2 else 1000)
    elif sys.argv[1] == 'retag':           # retag <designCode> <tag> ... (PUT name/tags only; no artwork change is possible)
        if os.environ.get('PRINTKK_WRITE') != '1': sys.exit('retag needs the PrintKK build job')
        print(call('PUT', f'/api/v1/design/{sys.argv[2]}', {'designTags': sys.argv[3:], 'designName': 'UNUSED zoomed test ' + sys.argv[2]}))
    elif sys.argv[1] == 'bpcovers':
        if os.environ.get('PRINTKK_WRITE') != '1': sys.exit('bpcovers needs the PrintKK build job (writes to PrintKK)')
        bpcovers([int(x) for x in sys.argv[2:]] or None)
    elif sys.argv[1] == 'bpdump':          # read-only: design detail for every cover-v2 design → printkk_catalog.json
        import glob
        st = {}
        for f in glob.glob(f'tools/data/printkk_bp_covers_{(sys.argv[2] if len(sys.argv) > 2 else BP_VER)}*.json'): st.update(json.load(open(f)))
        out = {}
        for k, v in sorted(st.items()):
            if v.get('design_code'):
                c, d = call('GET', f"/api/v1/design/{v['design_code']}"); out[k] = (d or {}).get('data') if isinstance(d, dict) else None
                print(k, v['design_code'], c, len((out[k] or {}).get('designImageUrls') or []), flush=True)
                json.dump(out, open('printkk_catalog.json', 'w'), indent=1)          # saved as it goes: a timeout keeps what is done
        json.dump(out, open('printkk_catalog.json', 'w'), indent=1)
    elif sys.argv[1] == 'checklink': check_link(*sys.argv[2:])
    elif sys.argv[1] == 'designs': designs()
    elif sys.argv[1] == 'details': details(sys.argv[2:])
    elif sys.argv[1] == 'search': search(sys.argv[2:])
    elif sys.argv[1] == 'orderitems': order_items(sys.argv[2:])
    elif sys.argv[1] == 'catalog': catalog(detail_words=sys.argv[2:] or None)
    elif sys.argv[1] == 'get':
        code, r = get(sys.argv[2], dict(a.split('=', 1) for a in sys.argv[3:]))
        print(code, json.dumps(r)[:20000] if not isinstance(r, str) else r)
