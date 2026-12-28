#!/usr/bin/env python3
"""Read-only: the pictures Printful shows for each swim product (product thumbnail and every preview or mockup file), next to the names of the
print files now in use. Print-file addresses are never written, because this repo's job files are public.
Output: audit/pf_pictures.jsonl.   Run: Actions, System audit, mode pfpictures."""
import json, os, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import system_audit as S

WORDS = ('swim', 'bikini', 'one-piece', 'board shorts', 'trunks')


def main():
    prods, off = [], 0
    while True:
        r = S.printful('GET', f'/sync/products?limit=100&offset={off}')
        prods += r['result']; off += 100
        if off >= r['paging']['total']: break
    prods = [p for p in prods if p.get('synced') and any(w in p['name'].lower() for w in WORDS)]
    print('swim products', len(prods), flush=True)
    todo, lock, out = list(prods), threading.Lock(), open('audit/pf_pictures.jsonl', 'w')

    def work():
        while True:
            with lock:
                if not todo: return
                p = todo.pop()
            r = S.printful('GET', f'/sync/products/{p["id"]}')['result']; sp = r['sync_product']; vs = r['sync_variants']
            row = {'id': sp['id'], 'ext': sp['external_id'], 'name': sp['name'], 'thumb': sp.get('thumbnail_url'), 'variants': [
                {'name': v['name'], 'files': [{'type': f['type'], 'name': f.get('filename'), 'created': f.get('created'), 'status': f.get('status'),
                 **({'url': f.get('preview_url')} if f['type'] in ('preview', 'mockup') else {})} for f in v.get('files') or []]} for v in vs]}
            with lock: out.write(json.dumps(row) + '\n')
            time.sleep(1.2)

    ts = [threading.Thread(target=work) for _ in range(2)]     # Printful allows 120 reads a minute
    [t.start() for t in ts]; [t.join() for t in ts]


if __name__ == '__main__': main()
