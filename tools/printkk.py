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
API = os.environ.get('PRINTKK_API', 'https://openapi.printkk.com')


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


def sign(method, path, params):
    s = '&'.join(f'{k}={params[k]}' for k in sorted(params))
    return hmac.new(os.environ['PRINTKK_SECRET'].encode(), f'{method}\n{path}\n{s}'.encode(), hashlib.sha256).hexdigest()


def get(path, extra=None, header_names=('api-key', 'signature')):
    params = dict(extra or {}); params.update(timestamp=str(int(time.time() * 1000)), recvWindow='5000')
    sig = sign('GET', path, params)
    q = urllib.parse.urlencode(dict(params, signature=sig))
    req = urllib.request.Request(f'{API}{path}?{q}', headers={'api-key': os.environ['PRINTKK_KEY'], 'signature': sig,
                                                              'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return r.status, json.loads(r.read().decode() or '{}')
    except urllib.error.HTTPError as e: return e.code, e.read().decode()[:1500]


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    if sys.argv[1] == 'raw':
        for u in sys.argv[2:]:
            t = fetch(u if u.startswith('http') else DOCS + u); print(f'\n===== {u} ({len(t)} chars) =====\n{t[:400000]}')
    elif sys.argv[1] == 'docs': docs(sys.argv[2:])
    elif sys.argv[1] == 'get':
        code, r = get(sys.argv[2], dict(a.split('=', 1) for a in sys.argv[3:]))
        print(code, json.dumps(r)[:20000] if not isinstance(r, str) else r)
