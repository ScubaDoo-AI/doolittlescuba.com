#!/usr/bin/env python3
"""Download original files from the Printful file library by id (read-only), for re-editing artwork.

  tools/printful_file.py OUT ID [ID ...]      → OUT/<id>_<filename>, plus OUT/index.json
Used 2 Dec 2026 to fetch the beach towel masters (OI13 Jungle Punji Pit, OI20 Summer Lawn) for Eric's fixes.
"""
import os, sys, json, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import printful_read as PR

out = sys.argv[1]; os.makedirs(out, exist_ok=True); idx = []
for fid in sys.argv[2:]:
    r = PR.get(f'/files/{fid}'); f = r.get('result', r)
    url = f.get('url') or f.get('preview_url')
    name = f"{fid}_{f.get('filename') or 'file'}"
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'doolittle-tools'}), timeout=300) as resp: b = resp.read()
    open(os.path.join(out, name), 'wb').write(b)
    idx.append(dict(id=fid, name=name, bytes=len(b), width=f.get('width'), height=f.get('height'), dpi=f.get('dpi'), url=url))
    print(name, len(b), f.get('width'), f.get('height'), f.get('dpi'), flush=True)
json.dump(idx, open(os.path.join(out, 'index.json'), 'w'), indent=1)
