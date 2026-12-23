#!/usr/bin/env python3
"""New listing photos for the His & Hers swim pieces, made from the final print files (Eric, 22 Dec 2026: "Be ready to
replace all swimsuit images to match print files").

  swim_photos.py build MOCKUPS OUT         MOCKUPS = unzipped artifacts of the Swim mockups runs. Writes OUT/<handle>/<file>.jpg
                                           and OUT/plan.json. Reads the store, changes nothing.
  swim_photos.py kk OUT                    the same for the PrintKK pieces in tools/kk_swim.json (PrintKK's own mockups)
  swim_photos.py apply OUT [NN ...]        puts a built folder live: each photo replaces the old one in place (same file, position
                                           and alt), missing light ones are added at the end, and PrintKK listings get their new
                                           design code. The old photos are saved to OUT/backup first.

The ground of a mockup is the same for every design (only the print changes), so one matte per view is taken from all designs
together. That keeps white art and white lining. The crops are the ones the live photos use (12 Dec 2026), measured from them."""
import glob, io, json, os, re, sys, time, uuid, urllib.request
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cv2, numpy as np
from PIL import Image, ImageFilter
import dark_bg as D

W, M = 'Women-s__', 'Men-s__'
# Printful product -> [(view, mockup file, crop x, y, size)]
VIEWS = {
    272: [('front', 'front__main', 272, 600, 1400), ('flat-front', 'Flat__Front', 0, 0, 2000), ('flat-back', 'Flat__Back', 0, 0, 2000),
          ('back', 'back__main', 296, 600, 1400), ('side', 'Women-s-2__Right', 321, 600, 1400)],
    870: [('front', W + 'Front', 265, 600, 1400), ('flat-front', 'top-front__main', 0, 0, 2000), ('flat-back', 'Flat__Back', 0, 0, 2000),
          ('back', W + 'Back', 346, 601, 1400)],
    667: [('front', W + 'Front', 276, 419, 1300), ('flat-front', 'top__main', 0, 0, 2000), ('flat-back', 'Flat__Back', 0, 0, 2000),
          ('back', 'bottom__main', 310, 419, 1300), ('side', W + 'Left-Front', 385, 419, 1300)],
    468: [('front', W + 'Front', 280, 600, 1400), ('flat-front', 'top-front__main', 0, 0, 2000), ('flat-back', 'top-back__main', 0, 0, 2000),
          ('back', W + 'Back', 315, 600, 1400), ('side', W + 'Right-Front', 310, 600, 1400)],
    571: [('front', M + 'Front', 306, 308, 1280), ('flat-front', 'front__main', 0, 0, 2000), ('flat-back', 'back__main', 0, 0, 2000),
          ('back', M + 'Back', 352, 320, 1280), ('side', M + 'Right-Front', 398, 310, 1280)],
    1483: [('flat-front', 'front__main', 0, 0, 2000), ('flat-back', 'Flat__Back', 0, 0, 2000)],
}
STRANDS = {(272, 'front'): [(1304, 955), (1300, 990), (1308, 1030), (1315, 1065), (1316, 1090), (1318, 1115), (1323, 1140), (1324, 1160), (1324, 1190), (1321, 1220), (1317, 1245),
                             (1258, 1245), (1256, 1190), (1259, 1120), (1264, 1085), (1270, 1045), (1278, 1020), (1285, 985), (1290, 935), (1298, 935)]}   # hair between arm and body
SHADOWED = {1483}                      # mockups that carry their own soft grey shadow on the ground
ALT = {'front': 'worn (on body), front', 'back': 'worn (on body), back', 'side': 'worn (on body), side', 'flat-front': 'front', 'flat-back': 'back'}


def full(a):
    """Mockups made smaller than 2000 px (to fit Printful's daily allowance) are brought to the size VIEWS is measured in."""
    return a if a.shape[0] == 2000 else cv2.resize(a, (2000, 2000), interpolation=cv2.INTER_CUBIC)


def stats(paths):
    """Darkest, mean and lightest of every pixel's lowest channel, over all designs of one view."""
    mn = mx = total = None
    for p in paths:
        lo = full(cv2.imread(p)).min(2)
        mn = lo if mn is None else np.minimum(mn, lo); mx = lo if mx is None else np.maximum(mx, lo)
        total = lo.astype(np.uint32) if total is None else total + lo
    return mn, (total / len(paths)).astype(np.float32), mx


def parts(white, mean, least, light):
    """White areas joined to the edge, or inner gaps of at least `least` pixels that are as white as the ground."""
    n, lab, st, _ = cv2.connectedComponentsWithStats(white.astype(np.uint8), connectivity=4)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    avg = np.bincount(lab.ravel(), weights=mean.ravel(), minlength=n) / np.maximum(1, st[:, 4])
    keep = np.zeros(n, bool)
    for i in range(1, n): keep[i] = i in edge or (st[i, 4] >= least and avg[i] >= light)
    return keep[lab]


def matte(paths, shadowed=False, worn=False, strands=None):
    """0 on the ground, 255 on the product. Ground = near white in every sample; lining is greyer (about 240) and stays."""
    if shadowed:
        white, total = None, 0
        for p in paths:
            a = full(cv2.imread(p)); lo, hi = a.min(2), a.max(2); w = (lo >= 150) & (hi - lo <= 9)
            white = w if white is None else white & w; total = total + lo.astype(np.uint32)
        return hard(parts(white, total / len(paths), 250, 251))
    return soft(*stats(paths), strands) if worn else flat(*stats(paths))


def hard(g):
    g = cv2.dilate(g.astype(np.uint8), np.ones((3, 3), np.uint8))
    return 255 - cv2.GaussianBlur(g * 255, (0, 0), .9)


def flat(mn, mean, mx): return hard(parts(mean >= 250, mean, 250, 251))


def soft(mn, mean, mx, strands=None):
    """Worn views: real part-cover at the rim, so skin and print have no steps. `strands` = the outline
    of a place where loose hair hangs over the ground."""
    g = parts(mean >= 251, mean, 8, 252)   # the mean: a mockup's JPEG specks beside bright art are not product
    n, lab, st, _ = cv2.connectedComponentsWithStats((~g).astype(np.uint8), connectivity=8)
    g |= (st[:, 4] < 400)[lab]   # specks lying loose on the ground
    near = lambda m, r: cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)) > 0
    F = np.minimum(cv2.erode(mean, np.ones((9, 9), np.uint8)), 225)
    rim = np.clip((254 - mean) / (254 - F) * 1.06, 0, 1)
    a = np.where(g, 0, np.where(near(g, 4), rim, 1))
    if strands:   # loose hair over the ground: the darker the strand, the more it covers
        z = np.zeros(mean.shape, np.uint8); cv2.fillPoly(z, [np.array(strands)], 255); z = cv2.GaussianBlur(z, (0, 0), 1.2) / 255
        a = a * (1 - z) + np.clip((253 - mean) / 190, 0, 1) * z
    return (a * 255).astype(np.uint8)


GROUND = {}
def ground(mode):
    if mode not in GROUND:
        old = D.BG, D.TILE, D.POOL
        if mode == 'light': D.BG, D.TILE, D.POOL = (238, 234, 223), (228, 219, 207), (247, 244, 238)
        GROUND[mode] = D.wallpaper(2000, 2000).convert('RGB'); D.BG, D.TILE, D.POOL = old
    return GROUND[mode]


def compose(im, alpha, box, mode):
    x, y, s = box; c = (x, y, x + s, y + s); A = Image.fromarray(alpha)
    if s != 2000: im, A = (v.crop(c).resize((2000, 2000), Image.LANCZOS) for v in (im, A))
    out = ground(mode).copy()
    q = A.resize((500, 500)).filter(ImageFilter.GaussianBlur(7.5)).resize((2000, 2000), Image.BILINEAR)
    sh = Image.new('L', (2000, 2000), 0); sh.paste(q, (12, 24)); sh = sh.point(lambda v: int(v * (.59 if mode == 'navy' else .31)))
    out.paste((0, 0, 0) if mode == 'navy' else (92, 72, 50), (0, 0), sh)
    F = np.asarray(im).astype(np.float32); a = np.asarray(A).astype(np.float32)[..., None] / 255   # take the white out of the soft rim
    F = np.where((a > .02) & (a < .98), np.clip((F - 255 * (1 - a)) / np.maximum(a, .35), 0, 255), F).astype(np.uint8)
    return Image.composite(Image.fromarray(F), out, A)


PRODUCTS = '''query($q: String!, $a: String) { products(first: 50, after: $a, query: $q) { pageInfo { hasNextPage endCursor }
  nodes { id handle title tags media(first: 20) { nodes { id alt ... on MediaImage { image { url } } } } } } }'''


def store(tag):
    from store_seo_audit import gql
    out, a = [], None
    while True:
        d = gql(PRODUCTS, {'q': f"tag:'{tag}'", 'a': a})['products']; out += d['nodes']
        if not d['pageInfo']['hasNextPage']: return out
        a = d['pageInfo']['endCursor']


fname = lambda m: (m.get('image') or {}).get('url', '').split('?')[0].rsplit('/', 1)[-1]


def view_of(name, alt):
    """Which view a live photo shows, from its file name (made by the 12 Dec and 19 Dec jobs, or by Printful)."""
    light = '_light' in name
    m = re.search(r'_(flat-front|flat-back|front|back|side)_light', name) or re.search(r'---on-body-(front|back|side)', name)
    if m: return m.group(1), light
    m = re.search(r'-(front|back)-[0-9a-f]{8,}', name)
    return ('flat-' + m.group(1) if m else None), light


def render(job):
    src, al, box, outs = job; im = Image.fromarray(full(cv2.imread(src))[..., ::-1]); al = np.load(al)
    for mode, dst in outs:
        os.makedirs(os.path.dirname(dst), exist_ok=True); compose(im, al, box, mode).save(dst, 'JPEG', quality=90, optimize=True)


def build(mock, out):
    os.makedirs(out, exist_ok=True); index = {}
    for f in sorted(glob.glob(f'{mock}/**/index.json', recursive=True)):   # a later run (higher id) wins
        for t, v in json.load(open(f)).items(): index[t] = dict(v, dir=os.path.join(os.path.dirname(f), ''.join(c if c.isalnum() else '-' for c in t).strip('-')))
    live = store('series:swim-pairs'); bad = []; plan = {}; jobs = []; mats = {}
    print('mockups', len(index), 'listings', len(live))
    for pid, views in VIEWS.items():
        for role, f, *_ in views:
            ps = [f'{v["dir"]}/{f}.jpg' for v in index.values() if v['product'] == pid]
            ps = [p for p in ps if os.path.exists(p)]
            if not ps: continue
            m = f'/tmp/matte-{pid}-{role}.npy'; np.save(m, matte(ps, pid in SHADOWED, not role.startswith('flat'), STRANDS.get((pid, role)))); mats[pid, role] = m
    for p in live:
        v = index.get(p['title'])
        if not v: bad.append(f'{p["handle"]}: no mockups'); continue
        have = {}
        for m in p['media']['nodes']:
            r = view_of(fname(m), m.get('alt'))
            if r[0] is None or r in have: bad.append(f'{p["handle"]}: photo not recognised or double: {fname(m)}')
            else: have[r] = m
        rows = []; base = re.sub(r'[^A-Za-z0-9]+', '-', p['title']).strip('-')
        for role, f, x, y, s in VIEWS[v['product']]:
            src = f'{v["dir"]}/{f}.jpg'
            if not os.path.exists(src): bad.append(f'{p["handle"]}: mockup {f} missing'); continue
            outs = []
            for mode in ('navy', 'light'):
                m = have.pop((role, mode == 'light'), None)
                if mode == 'navy' and not m: bad.append(f'{p["handle"]}: no live {role} photo')
                name = f'{base}_{role}_{mode}.jpg'; outs.append((mode, f'{out}/{p["handle"]}/{name}'))
                rows.append({'file': name, 'replaces': m and m['id'], 'old': m and m['image']['url'],
                             'alt': m['alt'] if m and m.get('alt') != 'Product mockup' and m else f'{p["title"]}, {ALT[role]}' + (', light background' if mode == 'light' else '')})
            jobs.append((src, mats[v['product'], role], (x, y, s), outs))
        for r in have.values(): bad.append(f'{p["handle"]}: live photo with no new version: {fname(r)}')
        plan[p['handle']] = {'id': p['id'], 'set': next((t[4:] for t in p['tags'] if t.startswith('set:')), ''), 'photos': rows}
    with ProcessPoolExecutor() as ex: list(ex.map(render, jobs, chunksize=4))
    finish(plan, bad, out)


def finish(plan, bad, out):
    json.dump(plan, open(f'{out}/plan.json', 'w'), indent=1); n = [r for p in plan.values() for r in p['photos']]
    print(json.dumps({'listings': len(plan), 'photos': len(n), 'replace': sum(bool(r['replaces']) for r in n), 'add': sum(not r['replaces'] for r in n), 'problems': len(bad)}))
    for b in bad: print('  !', b)
    json.dump(bad, open(f'{out}/problems.json', 'w'), indent=1)


def kk(out):
    import kk_swim_shopify as K
    live = {p['handle']: p for p in store('series:swim-kk')}; plan, bad = {}, []; os.makedirs(out, exist_ok=True)
    def one(e):
        p = live.get(e['handle'])
        if not p: return bad.append(f'{e["handle"]}: not in the store')
        try: files = K.images(e)
        except Exception as x: return bad.append(f'{e["key"]}: {x}')
        have = {re.sub(r'_[0-9a-f-]{36}(?=\.)', '', fname(m)): m for m in p['media']['nodes']}; rows = []; os.makedirs(f'{out}/{e["handle"]}', exist_ok=True)
        for name, alt, b, _ in files:
            m = have.pop(name, None); open(f'{out}/{e["handle"]}/{name}', 'wb').write(b)
            if not m: bad.append(f'{e["handle"]}: no live photo named {name}')
            rows.append({'file': name, 'replaces': m and m['id'], 'old': m and m['image']['url'], 'alt': m and m.get('alt') or alt})
        for m in have.values(): bad.append(f'{e["handle"]}: live photo with no new version: {fname(m)}')
        plan[e['handle']] = {'id': p['id'], 'set': e['n'], 'design': e['design'], 'photos': rows}
    with ThreadPoolExecutor(5) as ex: list(ex.map(one, K.ITEMS))
    finish(plan, bad, out)


META = 'mutation($m: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $m) { userErrors { field message } } }'
ADD = '''mutation($id: ID!, $m: [CreateMediaInput!]!) { productUpdate(product: {id: $id}, media: $m) { product { id } userErrors { field message } } }'''


def apply(out, only):
    from store_seo_audit import gql
    import kk_swim_shopify as K
    plan = json.load(open(f'{out}/plan.json')); report = {}
    if json.load(open(f'{out}/problems.json')) and os.environ.get('ACCEPT_PROBLEMS') != '1': sys.exit('the build listed problems; nothing changed')
    os.makedirs(f'{out}/backup', exist_ok=True); fail = 0
    for h, p in plan.items():
        if only and p['set'] not in only: continue
        try:
            for r in p['photos']:                                    # every old photo is saved before anything changes
                if r['old']: open(f'{out}/backup/{r["replaces"].rsplit("/", 1)[1]}_{r["old"].split("?")[0].rsplit("/", 1)[1]}', 'wb').write(K.fetch(r['old']))
            src = K.stage([(r['file'], r['alt'], open(f'{out}/{h}/{r["file"]}', 'rb').read(), None) for r in p['photos']])
            up = [{'id': r['replaces'], 'originalSource': s, 'alt': r['alt']} for r, s in zip(p['photos'], src) if r['replaces']]
            e = gql(D.UPD_M, {'files': up})['fileUpdate']['userErrors'] if up else []
            new = [{'originalSource': s, 'alt': r['alt'], 'mediaContentType': 'IMAGE'} for r, s in zip(p['photos'], src) if not r['replaces']]
            if new and not e: e = gql(ADD, {'id': p['id'], 'm': new})['productUpdate']['userErrors']
            if p.get('design') and not e:
                e = gql(META, {'m': [{'ownerId': p['id'], 'namespace': 'doolittle', 'key': 'printkk_design', 'type': 'single_line_text_field', 'value': p['design']}]})['metafieldsSet']['userErrors']
            report[h] = str(e) if e else 'ok'
        except Exception as x: report[h] = repr(x)[:300]
        if report[h] != 'ok': fail += 1
        print(h, report[h], flush=True)
        json.dump(report, open(f'{out}/report.json', 'w'), indent=1)
    print(json.dumps({'done': len(report) - fail, 'failed': fail})); sys.exit(1 if fail else 0)


if __name__ == '__main__':
    a = sys.argv[1:]
    {'build': lambda: build(a[1], a[2]), 'kk': lambda: kk(a[1]), 'apply': lambda: apply(a[1], a[2:])}[a[0]]()
