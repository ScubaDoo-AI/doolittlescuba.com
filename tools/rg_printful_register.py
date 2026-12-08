#!/usr/bin/env python3
"""Custom swim shirt print files → Printful's file library (8 Dec 2026, Eric chose "B": copy into Printful, then remove).

The files of one design are public for a few minutes as assets of a temporary release (the workflow makes and deletes
it). This hands each URL to Printful (POST /v2/files, hidden from the library view), waits until Printful has stored
it, and checks Printful's own md5, size and dimensions against the file built. The Printful file id goes into the
manifest; orders use the id, so the public copy is never needed again (proved 8 Dec: runs 48068460954, 48069162272).

  PRINTFUL_TOKEN=… rg_printful_register.py OUT_DIR BASE_URL     # OUT_DIR holds manifest_<DESIGN>.json
"""
import glob, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aquatic_order as AO

H = lambda: {'Authorization': 'Bearer ' + os.environ['PRINTFUL_TOKEN'], 'X-PF-Store-Id': AO.PF_STORE, 'Content-Type': 'application/json'}


def call(method, path, body=None):
    for k in range(8):
        code, r = AO.http(method, 'https://api.printful.com' + path, H(), body, tries=1)
        if code < 300: return r['data']
        if code in (429, 500, 502, 503, 504): time.sleep(15 * (k + 1)); continue
        raise SystemExit(f'Printful {method} {path}: {code} {str(r)[:300]}')
    raise SystemExit(f'Printful {method} {path}: still failing after retries')


def main():
    out, base = sys.argv[1], sys.argv[2].rstrip('/')
    bad = 0
    for mp in sorted(glob.glob(os.path.join(out, 'manifest_*.json'))):
        man = json.load(open(mp))
        for i, e in enumerate(man):
            d = call('POST', '/v2/files', {'role': 'printfile', 'url': f'{base}/{e["file"]}', 'filename': e['file'], 'visible': False})
            e['printful_id'] = d['id']; e['_st'] = d.get('status'); e['_d'] = d
            time.sleep(0.6)
            if (i + 1) % 50 == 0: print(f'  handed over {i + 1}/{len(man)}', flush=True)
        for rnd in range(60):
            wait = [e for e in man if e['_st'] == 'waiting']
            if not wait: break
            time.sleep(10)
            for e in wait:
                d = call('GET', f"/v2/files/{e['printful_id']}"); e['_st'] = d.get('status'); e['_d'] = d; time.sleep(0.55)
            print(f'  waiting on {sum(e["_st"] == "waiting" for e in man)}', flush=True)
        for e in man:
            d = e.pop('_d'); st = e.pop('_st')
            ok = st == 'ok' and d.get('hash') == e['md5'] and d.get('width') == e['w'] and d.get('height') == e['h']
            e['printful_ok'] = ok
            if not ok: bad += 1; print('NOT OK', e['file'], st, d.get('hash'), d.get('width'), d.get('height'), flush=True)
        json.dump(man, open(mp, 'w'), indent=0)
        print(os.path.basename(mp), len(man), 'files,', sum(e['printful_ok'] for e in man), 'stored and identical', flush=True)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
