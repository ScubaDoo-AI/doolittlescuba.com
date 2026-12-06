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


def ser(v):
    if isinstance(v, list): return '[' + ', '.join(ser(x) for x in v) + ']'
    if isinstance(v, dict): return '{' + ', '.join(f'{k}={ser(x)}' for k, x in v.items()) + '}'
    if isinstance(v, bool): return str(v).lower()
    return str(v)


def sign(method, path, params):
    n = {k: ser(v) for k, v in params.items() if k not in ('signature', 'file') and v not in (None, '', 'null')}
    s = '&'.join(f'{k}={n[k]}' for k in sorted(n))
    return hmac.new(os.environ['PRINTKK_SECRET'].encode(), f'{method.upper()}\n{path}\n{s}'.encode(), hashlib.sha256).hexdigest()


def call(method, path, params=None, tries=6):
    """Signed request. GET/DELETE: params in the query; POST/PUT: JSON body. → (status, json|text)"""
    for k in range(tries):
        p = dict(params or {}); p.update(timestamp=str(int(time.time() * 1000)), recvWindow='5000')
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
            if (e.code == 429 or (e.code == 400 and method == 'GET')) and k < tries - 1:   # PrintKK's 400 on reads is intermittent
                time.sleep(3 * (k + 1)); continue
            return e.code, t
        except urllib.error.URLError as e:
            if k < tries - 1: time.sleep(5); continue
            return 0, str(e)


def get(path, extra=None):
    return call('GET', path, extra)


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


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    if sys.argv[1] == 'raw':
        for u in sys.argv[2:]:
            t = fetch(u if u.startswith('http') else DOCS + u); print(f'\n===== {u} ({len(t)} chars) =====\n{t[:400000]}')
    elif sys.argv[1] == 'docs': docs(sys.argv[2:])
    elif sys.argv[1] == 'details': details(sys.argv[2:])
    elif sys.argv[1] == 'search': search(sys.argv[2:])
    elif sys.argv[1] == 'catalog': catalog(detail_words=sys.argv[2:] or None)
    elif sys.argv[1] == 'get':
        code, r = get(sys.argv[2], dict(a.split('=', 1) for a in sys.argv[3:]))
        print(code, json.dumps(r)[:20000] if not isinstance(r, str) else r)
