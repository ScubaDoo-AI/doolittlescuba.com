#!/usr/bin/env python3
"""Read-only: every file in Shopify Files with where it is still used, to list what is old. Deletes nothing.
A file counts as used when a listing shows it, Shopify says something uses it, or its name appears in a theme, page, article, collection,
menu, listing text, metafield or metaobject, or at Printful. The result holds print-file names, and this repo's job files are public, so
it is encrypted for the thread that asked (tools/data/audit_cert.pem).   Run: Actions, System audit, mode unusedfiles."""
import json, os, re, subprocess, sys, threading, time
from urllib.parse import unquote
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import system_audit as S
NAME = re.compile(r'(?:/files/|shopify://shop_images/|shopify://files/)(?:[^\s"\'<>?\\]*/)?([^\s"\'<>?/\\)&]+\.[A-Za-z0-9]{2,5})')
R = {'files': [], 'none': [], 'shown': {}, 'named': {}, 'errors': [], 'printful': []}
SEEN = {}


def gql(q, v=None):
    for k in range(6):
        try: return S.shopify(q, v)
        except SystemExit as e:
            if 'THROTTLED' in str(e) or ' 5' in str(e)[:12]: time.sleep(4 * (k + 1)); continue
            raise
    raise SystemExit('gave up')


def pages(q, key, query=None):
    a = None
    while True:
        d = gql(q, {'a': a, 'q': query})[key]; yield from d['nodes']
        if not d['pageInfo']['hasNextPage']: return
        a = d['pageInfo']['endCursor']


def note(where, text):
    for n in NAME.findall(unquote(text or '')): SEEN.setdefault(n, set()).add(where)


def step(name, fn):
    t = time.time()
    try: fn()
    except (SystemExit, Exception) as e: R['errors'].append([name, str(e)[:300]])
    print(name, round(time.time() - t), 's', flush=True)


def files():
    q = '''query($a:String,$q:String){ files(first:250,after:$a,query:$q,sortKey:CREATED_AT){ pageInfo{hasNextPage endCursor} nodes{ __typename id createdAt fileStatus alt
      ... on GenericFile{ url originalFileSize } ... on MediaImage{ image{url width height} originalSource{fileSize} } ... on Video{ filename } } } }'''
    R['files'] = list(pages(q, 'files'))


def none():
    R['none'] = [f['id'] for f in pages('query($a:String,$q:String){ files(first:250,after:$a,query:$q,sortKey:CREATED_AT){ pageInfo{hasNextPage endCursor} nodes{ id } } }', 'files', 'used_in:none')]


def products():
    q = '''query($a:String,$q:String){ products(first:25,after:$a,query:$q){ pageInfo{hasNextPage endCursor} nodes{ handle status descriptionHtml media(first:60){nodes{id}} metafields(first:40){nodes{key value}} } } }'''
    for p in pages(q, 'products'):
        for m in p['media']['nodes']: R['shown'].setdefault(m['id'], []).append([p['handle'], p['status']])
        note('listing:' + p['status'], p['descriptionHtml'] + ' ' + json.dumps(p['metafields']['nodes'], ensure_ascii=False).replace('\\/', '/'))
        for i in re.findall(r'gid://shopify/(?:MediaImage|GenericFile|Video)/\d+', json.dumps(p['metafields'])): R['shown'].setdefault(i, []).append([p['handle'], 'METAFIELD'])


def themes():
    for t in gql('{ themes(first: 30) { nodes { id name role } } }')['themes']['nodes']:
        a = None
        while True:
            d = gql('''query($i:ID!,$a:String){ theme(id:$i){ files(first:50,after:$a){ pageInfo{hasNextPage endCursor} nodes{ filename body{ ... on OnlineStoreThemeFileBodyText{content} } } } } }''', {'i': t['id'], 'a': a})['theme']['files']
            for f in d['nodes']: note(f'theme:{t["role"]}', ((f.get('body') or {}).get('content') or '').replace('\\/', '/'))
            if not d['pageInfo']['hasNextPage']: break
            a = d['pageInfo']['endCursor']


def simple(key, field):
    def go():
        for n in pages('query($a:String,$q:String){ %s(first:50,after:$a,query:$q){ pageInfo{hasNextPage endCursor} nodes{ id %s } } }' % (key, field), key): note(key, json.dumps(n, ensure_ascii=False).replace('\\/', '/'))
    return go


def metaobjects():
    for d in gql('{ metaobjectDefinitions(first:50){nodes{type}} }')['metaobjectDefinitions']['nodes']:
        a = None
        while True:
            m = gql('query($t:String!,$a:String){ metaobjects(type:$t,first:50,after:$a){ pageInfo{hasNextPage endCursor} nodes{ fields{ value } } } }', {'t': d['type'], 'a': a})['metaobjects']
            s = json.dumps(m['nodes']); note('metaobject', s.replace('\\/', '/'))
            for i in re.findall(r'gid://shopify/(?:MediaImage|GenericFile|Video)/\d+', s): R['shown'].setdefault(i, []).append([d['type'], 'METAOBJECT'])
            if not m['pageInfo']['hasNextPage']: break
            a = m['pageInfo']['endCursor']


def printful():
    prods, off = [], 0
    while True:
        r = S.printful('GET', f'/sync/products?limit=100&offset={off}'); prods += r['result']; off += 100
        if off >= r['paging']['total']: break
    lock, todo = threading.Lock(), list(prods)

    def work():
        while True:
            with lock:
                if not todo: return
                p = todo.pop()
            names = set(); n = 0
            if not p.get('is_ignored'):
                r = S.printful('GET', f'/sync/products/{p["id"]}')['result']
                for v in r['sync_variants']:
                    n += 1
                    for f in v.get('files') or []:
                        if f['type'] in ('preview', 'mockup'): continue
                        names.add(f.get('filename') or '')
                        u = (f.get('url') or '').split('?')[0]
                        if '/files/' in u: names.add(unquote(u.rsplit('/', 1)[1]))
                time.sleep(1.1)
            with lock:
                R['printful'].append({k: p.get(k) for k in ('id', 'external_id', 'name', 'variants', 'synced', 'is_ignored')})
                for x in names: SEEN.setdefault(x, set()).add('printful')
    errs = []

    def safe():
        try: work()
        except (SystemExit, Exception) as e: errs.append(str(e)[:200])
    ts = [threading.Thread(target=safe) for _ in range(2)]; [t.start() for t in ts]; [t.join() for t in ts]
    if errs or todo: raise RuntimeError(f'{errs} left {len(todo)}')


T = [threading.Thread(target=step, args=a) for a in (('files', files), ('unused by Shopify', none), ('listings', products), ('themes', themes), ('printful', printful))]
[t.start() for t in T]
for k, f in (('pages', 'body metafields(first:20){nodes{value}}'), ('articles', 'body image{url}'), ('collections', 'descriptionHtml image{url} metafields(first:20){nodes{value}}'), ('menus', 'items{url items{url items{url}}}')): step(k, simple(k, f))
step('metaobjects', metaobjects); [t.join() for t in T]
R['named'] = {k: sorted(v) for k, v in SEEN.items()}
print('files', len(R['files']), 'unused by Shopify', len(R['none']), 'shown on listings', len(R['shown']), 'names found', len(SEEN), 'errors', [e[0] for e in R['errors']])
os.makedirs('audit', exist_ok=True); json.dump(R, open('/tmp/uf.json', 'w'))
subprocess.run(['openssl', 'cms', '-encrypt', '-binary', '-aes256', '-outform', 'DER', '-stream', '-in', '/tmp/uf.json', '-out', 'audit/unused_files.cms', os.path.dirname(os.path.abspath(__file__)) + '/data/audit_cert.pem'], check=True)
