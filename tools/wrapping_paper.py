#!/usr/bin/env python3
"""The 22 wrapping papers (Eric, 24 Dec 2026: "Create for printful and printkk"): saves them at both suppliers.

  tools/wrapping_paper.py pubkey                                (job) the key to seal the list with
  tools/wrapping_paper.py printful <list> <reply pubkey> [NN ...]   print files into the Printful file library + mockups
  tools/wrapping_paper.py printkk  <list> <reply pubkey> [NN ...]   unpublished PrintKK designs + their pictures
  tools/wrapping_paper.py open <wrap.bin> <private key file> <out dir>
Nothing is listed, ordered, paid or deleted. The repo is public, so the list and the results only ever leave sealed.
List: {"NN": {"name", "pdf": 30.25 x 36 in Printful file, "jpg": its picture}}. The PDF holds the 17.7 in repeat with a 16 px
wrap-around edge; the PrintKK picture is that repeat with the edge cut off again.
"""
import base64, io, json, os, re, sys, threading, time, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sealed

STORE, PF_PAPER, KK_PAPER, TAG, PAD = '18960047', 911, 'Y0YB0N', 'wrapping-paper', 16


def lock(pub, raw):
    p = base64.b64decode(pub); e = X25519PrivateKey.generate(); ep = sealed.raw(e.public_key()); n = os.urandom(12)
    return ep + n + ChaCha20Poly1305(sealed.mix(e.exchange(X25519PublicKey.from_public_bytes(p)), ep, p)).encrypt(n, raw, None)


def unlock(key, b):
    return ChaCha20Poly1305(sealed.mix(key.exchange(X25519PublicKey.from_public_bytes(b[:32])), b[:32],
                                       sealed.raw(key.public_key()))).decrypt(b[32:44], b[44:], None)


def fetch(u, tries=4):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=180).read()
        except Exception:
            if k == tries - 1: raise
            time.sleep(5)


def pf(path, method='GET', body=None):
    for k in range(8):
        q = urllib.request.Request('https://api.printful.com' + path, method=method, data=json.dumps(body).encode() if body else None, headers={
            'Authorization': 'Bearer ' + os.environ['PRINTFUL_TOKEN'], 'X-PF-Store-Id': STORE, 'Content-Type': 'application/json', 'User-Agent': 'doolittlescuba-tools/1.0'})
        try: return json.load(urllib.request.urlopen(q, timeout=120))
        except urllib.error.HTTPError as e:
            t = e.read().decode()[:400]
            if e.code == 429 or e.code >= 500: time.sleep(20 * (k + 1)); continue
            return {'code': e.code, 'error': re.sub(r'https?://\S+', '<url>', t)}
        except Exception as e: time.sleep(5)
    return {'code': 0, 'error': 'no answer'}


def printful(want, put):
    vs = pf(f'/products/{PF_PAPER}')['result']['variants']; out = {'variants': [{k: v.get(k) for k in ('id', 'name', 'size', 'color', 'price')} for v in vs], 'designs': {}}
    first = min(vs, key=lambda v: float(v['price']))['id']
    have, off = {}, 0
    for n, w in want.items():
        fn = f"DS Wrap {n} {w['name']} - 30x36 repeat.pdf"
        r = pf('/files', 'POST', {'type': 'default', 'url': w['pdf'], 'filename': fn, 'visible': True}); f = r.get('result') or {}
        out['designs'][n] = {'file_id': f.get('id'), 'filename': fn}; print('file', n, f.get('id'), f.get('status'), r.get('error', ''), flush=True)
    for n, w in want.items():
        ids = [v['id'] for v in vs] if n == '01' else [first]
        r = pf(f'/mockup-generator/create-task/{PF_PAPER}', 'POST', {'variant_ids': ids, 'format': 'jpg', 'width': 1500, 'files': [{'placement': 'front', 'image_url': w['jpg'],
            'position': {'area_width': 9075, 'area_height': 10800, 'width': 9075, 'height': 10800, 'top': 0, 'left': 0}}]})
        if 'result' not in r: print('mockup error', n, r.get('error'), flush=True); continue
        q = {}
        for _ in range(50):
            time.sleep(6); q = pf(f"/mockup-generator/task?task_key={r['result']['task_key']}").get('result') or {'status': 'pending'}
            if q['status'] != 'pending': break
        i = 0
        for m in q.get('mockups', []):
            for g, u in [('main', m['mockup_url'])] + [(f"{e.get('option_group')} {e.get('option') or e.get('title')}", e['url']) for e in m.get('extra', [])]:
                put(f"printful/{n}_{i}_{re.sub(r'[^A-Za-z0-9]+', '-', g)}_v{'-'.join(map(str, m['variant_ids']))}.jpg", fetch(u)); i += 1
        print('mockups', n, q.get('status'), i, flush=True)
    for n, d in out['designs'].items():                       # what Printful made of each file, once it has read it
        for _ in range(30):
            f = pf(f"/files/{d['file_id']}").get('result') or {}
            if f.get('status') != 'waiting': break
            time.sleep(6)
        d.update({k: f.get(k) for k in ('status', 'width', 'height', 'dpi', 'size', 'visible')})
        if f.get('preview_url'): put(f'printful/{n}_file-preview.png', fetch(f['preview_url']))
        print('checked', n, d['status'], d['width'], d['height'], d['dpi'], flush=True)
    return out


def printkk(want, put):
    import wrap_printkk as kk; kk.print = lambda *a, **k: None        # its upload lines name picture addresses, and this log is public
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    c, r = kk.call('GET', f'/api/v1/product/{KK_PAPER}')
    if c != 200: sys.exit(f'product {c} {str(r)[:300]}')
    put('printkk/product.json', json.dumps(r, indent=1).encode()); grp = r['data']['productPrintAreas'][0]; print('areas', [(g['isWhole'], [a['printAreaName'] for a in g['printAreas']]) for g in r['data']['productPrintAreas']])

    def existing(tg):
        c, r = kk.call('GET', '/api/v1/design/page', {'current': 1, 'size': 50, 'designTag': tg[1]})
        for d in ((r.get('data') or {}).get('records') or []) if isinstance(r, dict) else []:
            if set(tg) <= set(d.get('designTags') or []): return d['designCode']

    def one(n):
        w = want[n]; tg = [TAG, f'DS-WRAP-{n}']; nm = f"DS Wrap {n} {w['name']}"; code = existing(tg); size = None
        if not code:
            p = fetch(w['pdf']); a = p.index(b'\xff\xd8\xff'); im = Image.open(io.BytesIO(p[a:p.rindex(b'endstream')])).convert('RGB')
            im = im.crop((PAD, PAD, im.width - PAD, im.height - PAD)); img = None
            for side, ql in ((im.width, 93), (4425, 92), (3543, 92)):      # 300, 250, 200 dpi: smaller only if the slow link drops it
                j = im if side == im.width else im.resize((side, side), Image.LANCZOS); b = io.BytesIO(); j.save(b, 'JPEG', quality=ql, subsampling=0, dpi=(300, 300))
                img = kk.upload_raw(b.getvalue(), f'ds-wrap-{n}-{side}.jpg'); size = [side, len(b.getvalue())]
                if img: break
                print('upload too slow', n, side, flush=True)
            if not img: print('upload failed', n, flush=True); return n, None
            body = {'designTags': tg, 'isWhole': grp['isWhole'], 'productCode': KK_PAPER, 'productPrintAreas': [{'imageFillingMode': 'cover', 'imageId': img, 'printAreaCode': a['printAreaCode']} for a in grp['printAreas']]}
            r = task = None
            for _ in range(6):                    # look for the design before sending again: a timed-out create can still have made it
                try: c, r = kk.call('POST', '/api/v1/design', body, tries=1)
                except Exception as e: r = repr(e)
                task = r.get('data') if isinstance(r, dict) and r.get('code') == 200 else None
                if task: break
                time.sleep(25); code = existing(tg)
                if code: break
            if isinstance(task, dict): task = task.get('taskId')
            for _ in range(40 if task else 0):
                time.sleep(8); c, t = kk.call('GET', f'/api/v1/design/task/{task}'); d = (t.get('data') or {}) if isinstance(t, dict) else {}
                if d.get('designCode') or d.get('designTaskStatus') in ('completed', 'failed'): code = d.get('designCode'); break
            for _ in range(4):
                if code: break
                time.sleep(15); code = existing(tg)
            if not code: print('design not made', n, str(r)[:200], flush=True); return n, None
            kk.call('PUT', f'/api/v1/design/{code}', {'designName': nm})
        d = {}
        for _ in range(12):
            c, dd = kk.call('GET', f'/api/v1/design/{code}'); d = (dd.get('data') or {}) if isinstance(dd, dict) else {}
            if d.get('designImageUrls') and d.get('designName') == nm: break
            time.sleep(12)
        for i, u in enumerate(dict.fromkeys(u for u in [d.get('designMainImageUrl'), *(d.get('designImageUrls') or [])] if u)): put(f'printkk/{n}_{i}.jpg', fetch(u))
        print('design', n, code, d.get('designName') == nm, d.get('designStatus'), size, flush=True); return n, {'design_code': code, 'uploaded': size, 'detail': d}

    def safe(n):
        try: return one(n)
        except Exception as e: print('error', n, repr(e)[:200].split('http')[0], flush=True); return n, None
    with ThreadPoolExecutor(4) as ex: return dict(ex.map(safe, want))


def kkcheck(want, put):
    """Read-only: the art PrintKK holds, and PrintKK's own sample pictures of the paper."""
    import wrap_printkk as kk; kk.print = lambda *a, **k: None
    for q in ('/api/v1/image/page', '/api/v1/image', '/api/v1/image/list'):
        c, r = kk.call('GET', q, {'current': 1, 'size': 50}, tries=3); print('look', q, c, flush=True); put('kkcheck' + q.replace('/', '_') + '.json', json.dumps(r, indent=1).encode())
        rec = ((r.get('data') or {}).get('records') or []) if isinstance(r, dict) and isinstance(r.get('data'), dict) else []
        if rec: break
    for x in rec:
        name = str(x.get('fileName') or x.get('imageName') or x.get('name') or '')
        if 'ds-wrap' not in name: continue
        for k, v in x.items():
            if isinstance(v, str) and v.startswith('http'):
                try: put(f'kkcheck/{name}__{k}', fetch(v)); print('held', name, k, flush=True)
                except Exception as e: print('not fetched', name, k, type(e).__name__, flush=True)
    for u in ('', '-effect'):
        try: put(f'kkcheck/printkk-own{u}.png', fetch(f'https://images.printkk.com/product/gift-wrapping-paper-118in-y0yb0n{u}.png'))
        except Exception as e: print('own picture', u, type(e).__name__, flush=True)
    return {n: {'design_code': '-'} for n in want}


if __name__ == '__main__':
    c, a = sys.argv[1], sys.argv[2:]
    if c == 'pubkey': print('SEAL-PUBKEY', base64.b64encode(sealed.raw(sealed.private().public_key())).decode())
    elif c in ('printful', 'printkk', 'kkcheck'):
        want = {k: v for k, v in sealed.read(a[0]).items() if not a[2:] or k in a[2:]}; buf = io.BytesIO()
        with zipfile.ZipFile(buf, 'w', zipfile.ZIP_STORED) as z: res = {'printful': printful, 'printkk': printkk, 'kkcheck': kkcheck}[c](want, lambda n, b, L=threading.Lock(): (L.acquire(), z.writestr(n, b), L.release())); z.writestr(f'{c}.json', json.dumps(res, indent=1))
        open('wrap.bin', 'wb').write(lock(a[1], buf.getvalue()))
        ok = sum(1 for v in (res['designs'] if c == 'printful' else res).values() if v and (v.get('file_id') or v.get('design_code'))); print('done:', ok, 'of', len(want)); sys.exit(0 if ok == len(want) else 1)
    elif c == 'open':
        z = zipfile.ZipFile(io.BytesIO(unlock(X25519PrivateKey.from_private_bytes(open(a[1], 'rb').read()), open(a[0], 'rb').read()))); os.makedirs(a[2], exist_ok=True); z.extractall(a[2]); print(len(z.namelist()), 'files')
