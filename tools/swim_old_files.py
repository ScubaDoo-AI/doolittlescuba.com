#!/usr/bin/env python3
"""Which swim files in Shopify Files are no longer used (Eric, 22 Dec 2026: list old print files and images to remove).

  swim_old_files.py OUT      reads every file whose name belongs to the swim sets and writes OUT/shopify-files.json; deletes nothing
A file is current when the Printful plan (tools/data/swim_swaps.json) or its picture copy uses it, or when a product shows it."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from store_seo_audit import gql

Q = '''query($a: String, $q: String) { files(first: 100, after: $a, query: $q) { pageInfo { hasNextPage endCursor } nodes { id createdAt fileStatus
  ... on GenericFile { url originalFileSize } ... on MediaImage { image { url } originalSource { fileSize } } } } }'''
USED = '''query($a: String, $q: String) { products(first: 40, after: $a, query: $q) { pageInfo { hasNextPage endCursor } nodes { handle status media(first: 30) { nodes { id } } } } }'''


def every(q, key, query):
    out, a = [], None
    while True:
        d = gql(q, {'a': a, 'q': query})[key]; out += d['nodes']
        if not d['pageInfo']['hasNextPage']: return out
        a = d['pageInfo']['endCursor']


out = sys.argv[1]; os.makedirs(out, exist_ok=True)
P = json.load(open(f'{HERE}/data/swim_swaps.json'))
plan = {k: {**P['_done_rb'].get(k, {}), **v} for k, v in P.items() if k[0] != '_'}   # unchanged pieces still use the 21 Dec file
now = {u.rsplit('/', 1)[1] for v in plan.values() for u in v.values()}
now |= {re.sub(r'\.pdf$', '_mk.jpg', n) for n in now}
shown = {m['id'] for p in every(USED, 'products', None) for m in p['media']['nodes']}
seen, rows = set(), []
for f in every(Q, 'files', None):
    u = f.get('url') or (f.get('image') or {}).get('url') or ''; n = u.split('?')[0].rsplit('/', 1)[-1]
    if f['id'] in seen or not re.match(r'(DS-?SWIM|DSBK|DS-?PAT|ds-swim|DSKK)', n): continue
    seen.add(f['id'])
    size = f.get('originalFileSize') or (f.get('originalSource') or {}).get('fileSize') or 0
    rows.append({'id': f['id'], 'name': n, 'made': f['createdAt'][:10], 'bytes': int(size), 'shown': f['id'] in shown, 'current': n in now or 'PAT' in n})
json.dump(rows, open(f'{out}/shopify-files.json', 'w'), indent=1)
kind = lambda r: ('shown on a listing' if r['shown'] else 'current' if r['current'] else 'old: ' + (re.search(r'(_v\d+|_rb|_clean|)(_mk)?\.\w+$', r['name']).group(0)))
c = {}
for r in rows: k = kind(r); c.setdefault(k, [0, 0]); c[k][0] += 1; c[k][1] += r['bytes']
for k, (n, b) in sorted(c.items()): print(f'{k}: {n} files, {b / 1e6:.0f} MB')
