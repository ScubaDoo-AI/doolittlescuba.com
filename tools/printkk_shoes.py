#!/usr/bin/env python3
"""PrintKK mockups of the shoe ideas (23 Dec 2026): makes unpublished designs in the PrintKK account and saves their pictures.

  tools/printkk_shoes.py pack <panel dir> <out.bin> [CODE ...]    (anywhere) panels + list -> one encrypted file, sealed for the job
  tools/printkk_shoes.py ci <in.bin> <reply pubkey> [KEY ...]     (job) builds what does not exist yet -> mockups.bin, sealed for the asker
  tools/printkk_shoes.py open <mockups.bin> <private key file> <out dir>
Nothing is ordered, paid, listed or deleted. The repo is public, so art and results only ever leave encrypted.
Env: SEAL_PUBKEY for pack (tools/sealed.py pubkey), PRINTKK_KEY and PRINTKK_SECRET for ci.
"""
import base64, glob, hashlib, io, json, os, sys, time, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sealed

TAG = 'shoe-ideas'
ACC = {'E78SFX', 'VN18YA', 'V8PKYT', 'YNHHYH', 'R7FH70'}       # scarves, blankets, clippers, fan, watch band: tagged ds-accessories


def lock(pub, raw):
    p = base64.b64decode(pub); e = X25519PrivateKey.generate(); ep = sealed.raw(e.public_key()); n = os.urandom(12)
    return ep + n + ChaCha20Poly1305(sealed.mix(e.exchange(X25519PublicKey.from_public_bytes(p)), ep, p)).encrypt(n, raw, None)


def unlock(key, b):
    return ChaCha20Poly1305(sealed.mix(key.exchange(X25519PublicKey.from_public_bytes(b[:32])), b[:32],
                                       sealed.raw(key.public_key()))).decrypt(b[32:44], b[44:], None)


def pack(src, out, codes):
    want = {}
    for f in sorted(glob.glob(f'{src}/*.json')):
        if not codes or os.path.basename(f)[:-5] in codes: want.update(json.load(open(f)))
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_STORED) as z:
        z.writestr('want.json', json.dumps(want))
        if os.path.exists(f'{src}/names.txt'): z.write(f'{src}/names.txt', 'names.txt')     # final design names, one JSON object by key
        for h in sorted({h for a in want.values() for h in a.values()}): z.write(f'{src}/{h}.jpg', h + '.jpg')
    open(out, 'wb').write(lock(os.environ['SEAL_PUBKEY'], buf.getvalue()))
    print(len(want), 'designs,', os.path.getsize(out) // 1024, 'KB')


def ci(src, pub, only, workers=6, minutes=300):
    import printkk as kk; kk.print = lambda *a, **k: None      # its upload lines name picture addresses, and this log is public
    z = zipfile.ZipFile(io.BytesIO(unlock(sealed.private(), open(src, 'rb').read())))
    want = {k: v for k, v in json.loads(z.read('want.json')).items() if not only or k in only}
    names = json.loads(z.read('names.txt')) if 'names.txt' in z.namelist() else {}
    t0 = time.time(); say = lambda *a: print(f'[{int(time.time() - t0):5d}s]', *a, flush=True)
    left = lambda: time.time() < t0 + minutes * 60
    say('to build:', len(want))

    def areas(prod):
        c, r = kk.call('GET', f'/api/v1/product/{prod}')
        if c != 200: say('product fail', prod, c); return prod, []
        return prod, [(g['isWhole'], {a['printAreaName']: a['printAreaCode'] for a in g['printAreas']}) for g in r['data']['productPrintAreas']]

    # one upload per picture, even when several panels share it
    def upload(h):
        i = kk.upload_raw(z_read[h], f'{TAG}-{h}.jpg')
        if not i: say('upload failed', h)
        return h, i
    z_read = {h: z.read(h + '.jpg') for h in {h for a in want.values() for h in a.values()}}
    with ThreadPoolExecutor(workers) as ex:
        cat = dict(ex.map(areas, sorted({k.split('-')[0] for k in want})))
        have = {k: existing(kk, tags(k, v)) for k, v in want.items()}
        need = {h for k, v in want.items() if not have[k] for h in v.values()}
        img = dict(ex.map(upload, sorted(need)))
    say('pictures up:', sum(1 for v in img.values() if v), 'of', len(img))

    def one(k):
        a, prod, tg = want[k], k.split('-')[0], tags(k, want[k]); found = have[k]
        if not found:
            grp = next((g for g in cat[prod] if set(g[1]) == set(a)), None)
            if not grp: say('area mismatch', k, sorted(a), [sorted(g[1]) for g in cat[prod]]); return
            if not all(img.get(h) for h in a.values()): return
            body = {'designTags': tg, 'isWhole': grp[0], 'productCode': prod, 'productPrintAreas':
                    [{'imageFillingMode': 'cover', 'imageId': img[h], 'printAreaCode': grp[1][n]} for n, h in a.items()]}
            c, r, task = 0, None, None
            for _ in range(8):                # look for the design before sending again: a timed-out create can still have made it
                if found or not left(): break
                try: c, r = kk.call('POST', '/api/v1/design', body, tries=1)
                except Exception as e: c, r = 0, repr(e)
                task = r.get('data') if isinstance(r, dict) and r.get('code') == 200 else None
                if task: break
                time.sleep(25); found = existing(kk, tg)
            if isinstance(task, dict): task = task.get('taskId')
            for _ in range(40 if task else 0):
                time.sleep(8); c, t = kk.call('GET', f'/api/v1/design/task/{task}')
                d = (t.get('data') or {}) if isinstance(t, dict) else {}
                if d.get('designCode') or d.get('designTaskStatus') in ('completed', 'failed'): found = d.get('designCode'); break
            for _ in range(4):
                if found: break
                time.sleep(15); found = existing(kk, tg)
            if not found: say('design not made', k, c, str(r)[:300]); return
            kk.call('PUT', f'/api/v1/design/{found}', {'designName': names.get(k, f'Shoe idea {k} (mockup only)')})
        d = {}
        for _ in range(12):                   # the pictures are drawn after the design exists
            c, dd = kk.call('GET', f'/api/v1/design/{found}'); d = (dd.get('data') or {}) if isinstance(dd, dict) else {}
            if d.get('designImageUrls'): break
            time.sleep(15)
        urls = list(dict.fromkeys([u for u in [d.get('designMainImageUrl'), *(d.get('designImageUrls') or [])] if u]))
        pics = []
        for u in urls:
            for _ in range(4):
                try: pics.append(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=90).read()); break
                except Exception: time.sleep(4)
        say('built', k, found, 'pictures', len(pics), 'of', len(urls)); return k, found, urls, pics, d

    def safe(k):
        try: return one(k)
        except Exception as e: say('error', k, repr(e)[:300])
    for c, n in names.items():                # a design code instead of a key renames an older design, so nobody orders it by mistake
        if '-' not in c: say('renamed', c, kk.call('PUT', f'/api/v1/design/{c}', {'designName': n})[0], (kk.call('GET', f'/api/v1/design/{c}')[1].get('data') or {}).get('designName') == n)
    with ThreadPoolExecutor(workers) as ex: done = [r for r in ex.map(safe, want) if r]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_STORED) as o:
        o.writestr('designs.json', json.dumps({k: {'design_code': c, 'urls': u} for k, c, u, _, _ in done}, indent=1))
        o.writestr('details.json', json.dumps({k: d for k, _, _, _, d in done}, indent=1))      # sizes, colors and prices per design
        o.writestr('products.json', json.dumps({p: kk.call('GET', f'/api/v1/product/{p}')[1] for p in cat}, indent=1))
        for k, _, _, ps, _ in done:
            for n, p in enumerate(ps): o.writestr(f'{k}_{n}.jpg', p)
    open('mockups.bin', 'wb').write(lock(pub, buf.getvalue())); say('done:', len(done), 'of', len(want))


def tags(k, a):
    """The last tag changes with the art, so a redrawn idea is a new design and an unchanged one is reused."""
    return ['ds-accessories' if k.split('-')[0] in ACC else TAG, k, hashlib.md5(json.dumps(a, sort_keys=True).encode()).hexdigest()[:10]]


def existing(kk, tg):
    c, r = kk.call('GET', '/api/v1/design/page', {'current': 1, 'size': 50, 'designTag': tg[2]})
    for d in ((r.get('data') or {}).get('records') or []) if isinstance(r, dict) else []:
        if set(tg) <= set(d.get('designTags') or []): return d['designCode']


if __name__ == '__main__':
    c, a = sys.argv[1], sys.argv[2:]
    if c == 'pack': pack(a[0], a[1], a[2:])
    elif c == 'ci':
        if os.environ.get('PRINTKK_WRITE') != '1': sys.exit('ci needs the PrintKK build job')
        ci(a[0], a[1], a[2:])
    elif c == 'open':
        key = X25519PrivateKey.from_private_bytes(open(a[1], 'rb').read())
        z = zipfile.ZipFile(io.BytesIO(unlock(key, open(a[0], 'rb').read()))); os.makedirs(a[2], exist_ok=True); z.extractall(a[2]); print(len(z.namelist()), 'files')
