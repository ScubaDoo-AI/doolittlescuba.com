#!/usr/bin/env python3
"""Read-only: a small picture, the name and the date of each print file now in use at Printful, one set per linked product, to compare
with the shop, website and catalog pictures. Print-file addresses are never written, because this repo's job files are public.
Output: audit/pf_thumbs/*.jpg and audit/pf_thumbs.jsonl.   Run: Actions, System audit, mode pfthumbs."""
import io, json, os, sys, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import system_audit as S


def thumb(url, out):
    for k in range(3):
        try:
            raw = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
            im = Image.open(io.BytesIO(raw)).convert('RGBA'); im.thumbnail((400, 400))
            bg = Image.new('RGBA', im.size, (236, 240, 245, 255)); bg.alpha_composite(im); bg.convert('RGB').save(out, quality=82); return True
        except Exception: time.sleep(2 * (k + 1))
    return False


def main():
    os.makedirs('audit/pf_thumbs', exist_ok=True); prods, off = [], 0
    while True:
        r = S.printful('GET', f'/sync/products?limit=100&offset={off}')
        prods += r['result']; off += 100
        if off >= r['paging']['total']: break
    todo = [p for p in prods if p.get('synced') and not p.get('is_ignored')]
    print('linked products', len(todo), 'of', len(prods), flush=True)
    lock, out, seen, jobs = threading.Lock(), open('audit/pf_thumbs.jsonl', 'w'), {}, []
    pool = ThreadPoolExecutor(12)

    def work():
        while True:
            with lock:
                if not todo: return
                p = todo.pop()
            r = S.printful('GET', f'/sync/products/{p["id"]}')['result']; sp = r['sync_product']; files = {}
            for v in r['sync_variants']:
                for f in v.get('files') or []:
                    if f['type'] in ('preview', 'mockup'): continue
                    key = f.get('hash') or f.get('id'); e = files.setdefault(str(key), {'type': f['type'], 'name': f.get('filename'), 'created': f.get('created'), 'w': f.get('width'), 'h': f.get('height'), 'sizes': 0}); e['sizes'] += 1
                    with lock:
                        if key not in seen:
                            seen[key] = f'{len(seen)}.jpg'; u = f.get('preview_url') or f.get('thumbnail_url')
                            if u: jobs.append(pool.submit(thumb, u, f'audit/pf_thumbs/{seen[key]}'))
                        e['pic'] = seen[key]
            with lock: out.write(json.dumps({'ext': sp['external_id'], 'name': sp['name'], 'files': list(files.values())}) + '\n')
            time.sleep(1.1)

    ts = [threading.Thread(target=work) for _ in range(2)]     # Printful allows 120 reads a minute
    [t.start() for t in ts]; [t.join() for t in ts]; out.close()
    print('pictures', sum(j.result() for j in jobs), 'of', len(jobs))


if __name__ == '__main__': main()
