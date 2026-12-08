#!/usr/bin/env python3
"""Index the Signature Series rash guards as Printful has them (read-only): per product, the four print files
(id, md5 hash, filename, size) and the catalog variant id of each size. For the custom swim shirts (7 Dec 2026):
the print files for a new colour set + design pairing are recoloured from these, so the originals on disk are
checked against these hashes first.

  PRINTFUL_TOKEN=… tools/rg_index.py OUT.json
"""
import json, re, sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import printful_read as PR

SKU = re.compile(r'^DS-([A-Z0-9]+)-RG(MLS|WLS|MSS|YTH|KID)-([LD])-(.+)$')
out, off = [], 0
while True:
    r = PR.get(f'/sync/products?limit=100&offset={off}'); res = r.get('result') or []
    for p in res:
        if 'rash guard' not in p['name'].lower(): continue
        for _ in range(4):
            d = PR.get(f'/sync/products/{p["id"]}').get('result')
            if d: break
            time.sleep(20)
        vs = d['sync_variants']; m = SKU.match(vs[0]['sku'] or '')
        if not m: print('skip (sku)', p['name'], vs[0]['sku']); continue
        files = {f['type']: dict(id=f['id'], hash=f['hash'], filename=f['filename'], w=f['width'], h=f['height'], dpi=f['dpi'])
                 for f in vs[0]['files'] if f['type'] != 'preview'}
        same = all({f['type']: f['hash'] for f in v['files'] if f['type'] != 'preview'} == {k: x['hash'] for k, x in files.items()} for v in vs)
        out.append(dict(sync_id=p['id'], shopify_id=p['external_id'], name=p['name'], code=m.group(1), cut=m.group(2), tone=m.group(3),
                        product_id=vs[0]['product']['product_id'], files=files, same_files_all_sizes=same,
                        options=vs[0].get('options'), variants={SKU.match(v['sku']).group(4): v['variant_id'] for v in vs}))
        time.sleep(0.7)
    off += 100
    if off >= (r.get('paging') or {}).get('total', 0): break
json.dump(out, open(sys.argv[1], 'w'), indent=1)
print(len(out), 'rash guard products;', sum(not o['same_files_all_sizes'] for o in out), 'with files that differ by size')
