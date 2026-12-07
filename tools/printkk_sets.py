#!/usr/bin/env python3
"""PrintKK women's sets (7 Dec 2026): print files for four PrintKK blanks, and the job that saves them as designs.

  Signature Series (14 sites x Light/Dark), from the women's long sleeve rash guard panels:
    MSSQ6E Women's Long-Sleeve Sun Shirts   Front, Back, Left sleeve, Right sleeve, Placket
    MFXFSW Women's Leggings                 Left leg (site flag, name, coordinates), Right leg (DS mark)
    4JREE0 Women's Biker Shorts w/ Pockets  Right front (site art), Left front (DS mark), 4 plain panels
  His & Hers Swim, her pattern (41):
    35SGJT Cutout Swim Dress                12 panels cut from the one-piece's repeat; DS mark on the front skirt

  kit-sig <site folder> <kit folder>       (PC) the art of one site's WLS panels, both sets
  gen-sig <kit folder> <CODE> <out folder> panels for one site, both sets, from its kit
  kit-swim <DS-SWIM folder> <kit folder>   (PC) repeat tile + mark patch + meta for one pattern
  gen-swim <kit folder> <NN> <out folder>  panels for one pattern from its kit
  build <manifest.json> [N]                (CI, PRINTKK_WRITE=1) create the designs; state in tools/data/printkk_sets.json
"""
import os, sys, json, glob, io, time, gc
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

SUN = {'Front': (6259, 8807), 'Back': (6259, 8821), 'Left sleeve': (4348, 7677), 'Right sleeve': (4348, 7677), 'Placket': (4322, 992)}
LEG = {'Left leg': (4192, 7874), 'Right leg': (4192, 7874)}
BIK = {'Left front': (4748, 9366), 'Right front': (4748, 9366), 'Left back': (8858, 9779), 'Right back': (8858, 9779),
       'Front': (5586, 2905), 'Back': (13417, 3318)}
DRESS = {'Right Cup': (4901, 3857), 'Left Cup': (4901, 3857), 'Front waist': (4901, 1441), 'Front Skirt': (5905, 3480),
         'Shorts - Front': (5846, 5318), 'Shorts - Back': (5846, 4823), 'Back Left': (834, 590), 'Back Right': (834, 590),
         'Left straps': (1371, 354), 'Right straps': (1371, 354), 'Back waist': (4901, 1532), 'Back Skirt': (5905, 3488)}
slug = lambda s: s.replace(' - ', '-').replace(' ', '-').upper()


def art(im, pad=14, thr=26):
    """→ (crop RGB array int16, bg colour, (cx, cy) relative centre, bbox). The art is whatever differs from the flat ground.
    Works in bands: a rash guard panel is 8400 x 10800."""
    if im.mode != 'RGB': im = im.convert('RGB')
    W, H = im.size; full = np.asarray(im)                                           # uint8 view, no copy
    bg = full[6, 6].astype(np.int16)
    xs0, xs1, ys0, ys1 = W, -1, H, -1
    for y in range(0, H, 400):
        m = np.abs(full[y:y + 400].astype(np.int16) - bg).max(axis=2) > thr
        r = np.where(m.any(axis=1))[0]
        if len(r):
            c = np.where(m.any(axis=0))[0]
            xs0, xs1, ys0, ys1 = min(xs0, c[0]), max(xs1, c[-1]), min(ys0, y + r[0]), max(ys1, y + r[-1])
        del m
    if xs1 < 0: return None, bg, (0.5, 0.5), None
    x0, x1, y0, y1 = max(0, xs0 - pad), min(W, xs1 + pad + 1), max(0, ys0 - pad), min(H, ys1 + pad + 1)
    crop = full[y0:y1, x0:x1].astype(np.int16); del full; im.close(); gc.collect()
    return crop, bg, ((x0 + x1) / 2 / W, (y0 + y1) / 2 / H), (int(x0), int(y0), int(x1), int(y1))


def mark_of(block, bg, gap=40, thr=26):
    """The DS mark = the part of the chest block above its first empty band (the wordmark sits below it)."""
    rows = (np.abs(block - bg).max(axis=2) > thr).any(axis=1)
    started, run = False, 0
    for y, r in enumerate(rows):
        if r: started, run = True, 0
        elif started:
            run += 1
            if run >= gap:
                top = block[:y - run + 15]
                cols = np.where((np.abs(top - bg).max(axis=2) > thr).any(axis=0))[0]
                return top[:, max(0, cols[0] - 14):cols[-1] + 15]
    return block


def panel(size, ground, items=()):
    """Flat ground + items [(crop, src_bg, target width px or None, target height px or None, cx, cy)], recoloured to the ground."""
    W, H = size; out = Image.new('RGB', (W, H), tuple(int(v) for v in ground))
    for crop, sbg, tw, th, cx, cy in items:
        k = (tw / crop.shape[1]) if tw else (th / crop.shape[0])
        im = Image.fromarray(crop.astype(np.uint8))
        im = im.resize((max(1, round(crop.shape[1] * k)), max(1, round(crop.shape[0] * k))), Image.LANCZOS)
        c = np.clip(np.asarray(im, dtype=np.int16) - sbg + ground, 0, 255).astype(np.uint8)
        x, y = round(cx * W - c.shape[1] / 2), round(cy * H - c.shape[0] / 2)
        assert x >= 0 and y >= 0 and x + c.shape[1] <= W and y + c.shape[0] <= H, ('art off panel', size, c.shape, x, y)
        out.paste(Image.fromarray(c), (x, y))
    return out


def save(im, path):
    os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path, 'PNG', compress_level=6)


def kit_sig(site_dir, kit):
    """(PC) The art of one site's women's long sleeve panels, both sets → small PNG crops + meta, so CI can rebuild the panels."""
    os.makedirs(kit, exist_ok=True); meta = {}
    for st, tone in (('Light Set', 'LT'), ('Dark Set', 'DK')):
        for p in ('FRONT', 'BACK', 'LEFT-SLEEVE', 'RIGHT-SLEEVE'):
            v = glob.glob(f'{site_dir}/{st}/WLS/*_WLS_{p}_*.png'); assert len(v) == 1, (site_dir, st, p, v)
            crop, bg, rel, box = art(Image.open(v[0]))
            stem = os.path.basename(v[0]).split('_WLS_')[0]; code = stem.split('_')[1]          # DS-RG-SIG-DK_BAL_Bali
            fn = f'sig-{code.lower()}-{tone.lower()}-{p.lower()}.png'
            Image.fromarray(crop.astype(np.uint8)).save(f'{kit}/{fn}', 'PNG', compress_level=9)
            meta.setdefault(tone, {})[p] = {'file': fn, 'bg': [int(x) for x in bg], 'rel': [float(rel[0]), float(rel[1])], 'box': list(box)}
        meta[tone]['stem'] = stem
    json.dump(meta, open(f'{kit}/sig-{code.lower()}.json', 'w'), indent=1); print(code, 'kit ok', flush=True); return code


def gen_sig(kit, code, out):
    """→ list of {key, product, name, tags, areas:{area: file}} for both sets of one site, built from its kit."""
    meta = json.load(open(f'{kit}/sig-{code.lower()}.json')); S = {}
    for tone in ('LT', 'DK'):
        S[tone] = {p: (np.asarray(Image.open(f"{kit}/{m['file']}").convert('RGB'), dtype=np.int16), np.array(m['bg'], dtype=np.int16), m['rel'], m['box'])
                   for p, m in meta[tone].items() if p != 'stem'}
        S[tone]['stem'] = meta[tone]['stem']
    res = []
    for tone, other in (('LT', 'DK'), ('DK', 'LT')):
        s, o = S[tone], S[other]
        body, slv = s['FRONT'][1], s['LEFT-SLEEVE'][1]
        _, code, site = s['stem'].split('_', 2); set_name = {'LT': 'Light', 'DK': 'Dark'}[tone]
        hexs = lambda c: '%02x%02x%02x' % tuple(int(v) for v in c)
        def put(kind, sizes, items_by_area, grounds):
            areas = {}
            for a, sz in sizes.items():
                p = f'{out}/{set_name} Set/PrintKK {kind}/DS-KK-SIG-{tone}_{code}_{site}_{slug(kind)}_{slug(a)}_{sz[0]}x{sz[1]}.png'
                save(panel(sz, grounds.get(a, body), items_by_area.get(a, ())), p); areas[a] = p; gc.collect()
            return areas, [a for a in sizes if not items_by_area.get(a)]
        fb, bb, ls, rs = s['FRONT'], s['BACK'], s['LEFT-SLEEVE'], s['RIGHT-SLEEVE']
        sun = put('Sun Shirt', SUN, {
            'Front': [(fb[0], fb[1], round(fb[0].shape[1] * .75), None, .5, fb[2][1])],
            'Back': [(bb[0], bb[1], round(bb[0].shape[1] * .75), None, .5, bb[2][1])],
            'Left sleeve': [(ls[0], ls[1], None, round(ls[0].shape[0] * .71), .53, .50)],
            'Right sleeve': [(rs[0], rs[1], None, round(rs[0].shape[0] * .71), .47, max(rs[2][1], .36))],
        }, {'Left sleeve': slv, 'Right sleeve': slv, 'Placket': slv})
        site_art, mk = o['LEFT-SLEEVE'], mark_of(bb[0], bb[1])   # rash guards: plate on the chest, DS block on the upper back
        leg = put('Leggings', LEG, {
            'Left leg': [(site_art[0], site_art[1], None, round(LEG['Left leg'][1] * .36), .47, .34)],
            'Right leg': [(mk, bb[1], round(LEG['Right leg'][0] * .15), None, .53, .86)]}, {})
        bik = put('Biker Shorts', BIK, {
            'Right front': [(site_art[0], site_art[1], None, round(BIK['Right front'][1] * .34), .50, .42)],
            'Left front': [(mk, bb[1], round(BIK['Left front'][0] * .20), None, .63, .76)]}, {})
        for kind, prod, (areas, flat) in (('Sun Shirt', 'MSSQ6E', sun), ('Leggings', 'MFXFSW', leg), ('Biker Shorts', '4JREE0', bik)):
            res.append({'key': f'SIG-{tone}-{code}-{slug(kind)}', 'product': prod, 'fill': 'contain',
                        'name': f'{kind} DS-SIG-{code} {site.replace("_", " ")} {set_name}',
                        'tags': [f'DS-SIG-{code}', slug(kind).lower(), set_name.lower(), 'womens-set'],
                        'body': hexs(body), 'sleeve': hexs(slv), 'areas': areas, 'flat': flat})
    return res


def period(a, guess, axis, span=12):
    best = None
    for s in range(guess - span, guess + span + 1):
        d = np.abs(a[:, s:s + 600] - a[:, :600]).mean() if axis == 0 else np.abs(a[s:s + 600] - a[:600]).mean()
        if best is None or d < best[0]: best = (d, s)
    return best[1], best[0]


def kit_swim(d, kit):
    n = os.path.basename(d)[8:10]
    b = Image.open(f'{d}/DS-SWIM-{n}_OP_back.jpg').convert('RGB'); f = Image.open(f'{d}/DS-SWIM-{n}_OP_front.jpg').convert('RGB')
    a, fa = np.asarray(b, dtype=np.int16), np.asarray(f, dtype=np.int16)
    (px, dx), (py, dy) = period(a[:1200], 2460, 0), period(a[:, :1200], 3450, 1)
    nowrap = dx > 3 or dy > 3                                                       # no clean repeat (DS-SWIM-45): use the whole sheet, never wrap
    if nowrap: px, py = b.size
    m = np.abs(a - fa).max(axis=2) > 45
    m[:, :1800] = False; m[:2600] = False                                           # the mark is lower right; ignore JPEG speckle elsewhere
    ys = np.where(m.sum(axis=1) > 3)[0]; xs = np.where(m.sum(axis=0) > 3)[0]
    x0, x1, y0, y1 = xs[0] - 30, xs[-1] + 31, ys[0] - 30, ys[-1] + 31
    os.makedirs(kit, exist_ok=True)
    b.crop((0, 0, px, py)).save(f'{kit}/ds-swim-{n}-tile.jpg', quality=92)
    f.crop((x0, y0, x1, y1)).save(f'{kit}/ds-swim-{n}-mark.png')
    meta = {'n': n, 'period': [int(px), int(py)], 'nowrap': bool(nowrap), 'mark': [int(x0), int(y0), int(x1), int(y1)]}
    json.dump(meta, open(f'{kit}/ds-swim-{n}.json', 'w')); print(meta, flush=True); return meta


def gen_swim(kit, n, out, name=''):
    meta = json.load(open(f'{kit}/ds-swim-{n}.json')); px, py = meta['period']; x0, y0, x1, y1 = meta['mark']
    tile = Image.open(f'{kit}/ds-swim-{n}-tile.jpg').convert('RGB'); patch = Image.open(f'{kit}/ds-swim-{n}-mark.png').convert('RGB')
    areas = {}
    for i, (a, (W, H)) in enumerate(DRESS.items()):
        w, h = -(-W // 2), -(-H // 2)                                               # the repeat is 150 dpi art; the template is 300
        if a == 'Front Skirt':                                                      # phase so the patch lands on its own spot in the repeat
            tx, ty = round(.70 * w - (x1 - x0) / 2), round(.60 * h - (y1 - y0) / 2); ox, oy = (x0 - tx) % px, (y0 - ty) % py
        else: ox, oy = (i * 611) % px, (i * 947) % py
        if meta.get('nowrap'): ox, oy = min(ox, px - w), min(oy, py - h)
        im = Image.new('RGB', (w, h))
        for yy in range(-oy, h, py):
            for xx in range(-ox, w, px): im.paste(tile, (xx, yy))
        if a == 'Front Skirt': im.paste(patch, (tx, ty))
        p = f'{out}/DS-KK-SWIM-{n}_SWIM-DRESS_{slug(a)}_{w}x{h}.jpg'
        os.makedirs(out, exist_ok=True); im.save(p, quality=92); areas[a] = p
    return {'key': f'SWIM-{n}-DRESS', 'product': '35SGJT', 'fill': 'cover', 'name': f'Swim Dress DS-SWIM-{n} {name}'.strip(),
            'tags': [f'DS-SWIM-{n}', 'swim-dress', 'womens-set'], 'areas': areas}


STATE = 'tools/data/printkk_sets.json'


def build(manifest, limit=1000, minutes=320, workers=12):
    """Designs are built several at a time: PrintKK's API answers slowly and drops about one call in three."""
    import printkk as kk, threading, hashlib
    from concurrent.futures import ThreadPoolExecutor
    man = json.load(open(manifest)); st = json.load(open(STATE)) if os.path.exists(STATE) else {'designs': {}, 'images': {}}
    st.setdefault('images', {}); lock = threading.Lock(); t0 = time.time(); t_end = t0 + minutes * 60; cache = {}
    say = lambda *a: print(f'[{int(time.time() - t0):5d}s]', *a, flush=True)
    todo = [m for m in man if not st['designs'].get(m['key'], {}).get('design_code')][:limit]
    say('to build:', len(todo), 'of', len(man))
    for prod in sorted({m['product'] for m in todo}):
        c, r = kk.call('GET', f'/api/v1/product/{prod}')
        if c != 200: say('product fail', prod, c, str(r)[:200]); continue
        g = r['data']['productPrintAreas'][0]; cache[prod] = (g['isWhole'], {a['printAreaName']: a['printAreaCode'] for a in g['printAreas']})

    def keep():
        with lock: json.dump(st, open(STATE, 'w'), indent=1)

    def one(m):
        if time.time() > t_end or m['product'] not in cache: return
        whole, codes = cache[m['product']]
        if set(m['areas']) != set(codes): say('area mismatch', m['key'], sorted(set(codes) ^ set(m['areas']))); return
        pa = []
        for a, path in m['areas'].items():
            flat = a in m.get('flat', ())
            if flat:                                                                # a plain ground: send it small and let PrintKK stretch it
                im = Image.open(path); im = im.resize((max(8, im.size[0] // 10), max(8, im.size[1] // 10)), Image.NEAREST)
                buf = io.BytesIO(); im.save(buf, 'PNG'); raw = buf.getvalue()
            else: raw = open(path, 'rb').read()
            h = hashlib.md5(raw).hexdigest()
            img = st['images'].get(h) or kk.upload_raw(raw, os.path.basename(path)[-50:])
            if not img: say('upload failed', m['key'], a); return
            with lock: st['images'][h] = img
            pa.append({'imageFillingMode': 'cover' if flat else m['fill'], 'imageId': img, 'printAreaCode': codes[a]})
        keep()
        c, r = kk.call('POST', '/api/v1/design', {'designTags': m['tags'][:10], 'isWhole': whole, 'productCode': m['product'], 'productPrintAreas': pa})
        task = r.get('data') if isinstance(r, dict) and r.get('code') == 200 else None
        if isinstance(task, dict): task = task.get('taskId')
        found = None
        if task:
            for i in range(40):
                time.sleep(8); c, t = kk.call('GET', f'/api/v1/design/task/{task}')
                d = (t.get('data') or {}) if isinstance(t, dict) else {}
                if d.get('designCode') or d.get('designTaskStatus') in ('completed', 'failed'): break
            found = d.get('designCode')
        for i in range(4):                                                         # a timed-out create can still have made the design
            if found: break
            time.sleep(15); found = existing(kk, m)
        if not found: say('design not made', m['key'], c, str(r)[:300]); return
        c, dd = kk.call('GET', f'/api/v1/design/{found}'); d = (dd.get('data') or {}) if isinstance(dd, dict) else {}
        kk.call('PUT', f'/api/v1/design/{found}', {'designName': m['name'][:100]})
        with lock:
            st['designs'][m['key']] = {'design_code': found, 'name': m['name'], 'product': m['product'],
                                       'image': d.get('designMainImageUrl'), 'images': d.get('designImageUrls')}
        say('built', m['key'], found, d.get('designMainImageUrl')); keep()

    def safe(m):
        try: one(m)
        except Exception as e: say('error', m['key'], repr(e)[:300])
    with ThreadPoolExecutor(max_workers=workers) as ex: list(ex.map(safe, todo))
    keep(); say('designs in state:', sum(1 for v in st['designs'].values() if v.get('design_code')), 'of', len(man))


def existing(kk, m):
    c, r = kk.call('GET', '/api/v1/design/page', {'current': 1, 'size': 50, 'designTag': m['tags'][0]})
    for d in ((r.get('data') or {}).get('records') or []) if isinstance(r, dict) else []:
        if set(m['tags']) <= set(d.get('designTags') or []): return d['designCode']
    return None


if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'kit-sig': kit_sig(sys.argv[2], sys.argv[3])
    elif c == 'gen-sig': print(json.dumps(gen_sig(sys.argv[2], sys.argv[3], sys.argv[4])))
    elif c == 'kit-swim': kit_swim(sys.argv[2], sys.argv[3])
    elif c == 'gen-swim': print(json.dumps(gen_swim(sys.argv[2], sys.argv[3], sys.argv[4], ' '.join(sys.argv[5:]))))
    elif c == 'ci':                        # ci <manifest> [N]: rebuild the panels from the kits in the repo, then build
        if os.environ.get('PRINTKK_WRITE') != '1': sys.exit('ci needs the PrintKK build job (writes to PrintKK)')
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        want = json.load(open(sys.argv[2])); lim = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
        st = json.load(open(STATE)) if os.path.exists(STATE) else {'designs': {}}
        todo = [w for w in want if not st['designs'].get(w['key'], {}).get('design_code')][:lim]; man, got = [], {}
        for w in todo:
            src = w['src']
            if src not in got:
                got[src] = ({e['key']: e for e in gen_sig('printkk-kits/sig', src[4:], '/tmp/kk/' + src)} if src.startswith('sig-')
                            else {(e := gen_swim('printkk-kits/swim', src[5:], '/tmp/kk/' + src))['key']: e})
            e = dict(got[src][w.get('gen', w['key'])]); e['name'] = w['name']; e['key'] = w['key']        # 'gen' + 'fill'/'tags': a variant of a built design
            e.update({k: w[k] for k in ('fill', 'tags') if k in w}); man.append(e)
        json.dump(man, open('/tmp/kk/manifest.json', 'w')); build('/tmp/kk/manifest.json', lim)
    elif c == 'build':
        if os.environ.get('PRINTKK_WRITE') != '1': sys.exit('build needs the PrintKK build job (writes to PrintKK)')
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        build(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1000)
