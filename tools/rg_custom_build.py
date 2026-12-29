#!/usr/bin/env python3
"""Custom swim shirts: build the print files for every colour set x design x cut ahead of time (7 Dec 2026).

Eric: "Instead of holding the order can you build the print files ahead of time for this currently fixed number of designs?"

Why this is exact. Every Signature Series rash guard print file is hard-edged flat colour: a FRONT is exactly 2 colours
(body, chest ink) and a LEFT-SLEEVE exactly 4 (sleeve, lettering, and the two flag colours). So a design in another
colour set is a palette swap of the design's own file, pixel for pixel, with no resampling. The BACK and the RIGHT-SLEEVE
carry nothing of the site, so a pairing reuses the colour set's own files (already in Printful's library, by id).

  design D, tone T, cut C, in colour set S  =  FRONT(D,T,C) and LEFT-SLEEVE(D,T,C) recoloured to S's palette for T
                                               + BACK(S,T,C) and RIGHT-SLEEVE(S,T,C) as they are.

Palettes: tools/data/rg_palettes.json (read from the print files). Flag colours are never changed.
Sources: the 280 FRONT / LEFT-SLEEVE originals, each checked against Printful's md5 (tools/rg_index.py); the 28 men's
short sleeve LEFT-SLEEVE files are the corrected _v4-3 ones. They are not in this public repo.

  tools/rg_custom_build.py SRC_DIR OUT_DIR [--design BAL] [--sets BBT,VUN] [--cuts MLS] [--parts LEFT-SLEEVE] [--upload] [--index rg_index.json]
     writes OUT_DIR/DS-RGC-<LT|DK>_<SET>x<DESIGN>_<CUT>_<FRONT|LEFT-SLEEVE>.png and OUT_DIR/manifest_<DESIGN>.json
     --upload sends each file to Shopify Files (tools/aquatic_order.py upload) and records its URL in the manifest.
"""
import hashlib, json, os, re, sys
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAL = json.load(open(os.path.join(ROOT, 'tools', 'data', 'rg_palettes.json'), encoding='utf-8'))['sets']
BY_CODE = {v['code']: v for v in PAL.values()}
NAME = re.compile(r'^DS-RG-SIG-(LT|DK)_([A-Z0-9]+)_.*_(MLS|WLS|MSS|YTH|KID)_(FRONT|LEFT-SLEEVE)_')
TONE = {'LT': 'light', 'DK': 'dark'}
rgb = lambda h: (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


def swap(path, src_pal, dst_pal, part):
    """Palette swap: body/ink on a FRONT, sleeve/text on a LEFT-SLEEVE. Any other colour (the flag) is kept.
    Refuses a file whose colours are not exactly the ones expected."""
    im = Image.open(path); a = np.asarray(im.convert('RGB'))
    keys = ('body', 'ink') if part == 'FRONT' else ('sleeve', 'text')
    out = a.copy(); seen = 0
    for k in keys:
        m = (a == np.array(rgb(src_pal[k]), np.uint8)).all(-1); seen += int(m.sum())
        if not m.any(): raise SystemExit(f'{os.path.basename(path)}: colour {k} {src_pal[k]} not in the file')
        out[m] = rgb(dst_pal[k])
    rest = a.shape[0] * a.shape[1] - seen
    if part == 'FRONT' and rest: raise SystemExit(f'{os.path.basename(path)}: {rest} px are neither body nor ink')
    if part != 'FRONT' and rest > 0.01 * a.size / 3: raise SystemExit(f'{os.path.basename(path)}: too much besides sleeve, text and flag')
    return Image.fromarray(out, 'RGB'), im.info.get('dpi')


def upload_file(AO, path, label):
    """One print file to Shopify Files as a generic FILE (not IMAGE: Shopify resizes images above 20 megapixels, and these
    are up to 90). The stored file is downloaded again and must be byte-identical."""
    import time, urllib.request
    name = os.path.basename(path) + '.bin'; want = hashlib.md5(open(path, 'rb').read()).hexdigest()   # .bin: Shopify's CDN sends *.png to its image service, which does not serve generic files
    st = AO.shopify(AO.STAGE_M, {'input': [{'filename': name, 'mimeType': 'application/octet-stream', 'httpMethod': 'POST', 'resource': 'FILE',
                                           'fileSize': str(os.path.getsize(path))}]})['stagedUploadsCreate']
    if st['userErrors']: raise SystemExit(f'stagedUploadsCreate: {st["userErrors"]}')
    t = st['stagedTargets'][0]; body, ctype = AO.multipart([(x['name'], x['value']) for x in t['parameters']], path)
    code, r = AO.http('POST', t['url'], {'Content-Type': ctype}, raw=body)
    if code not in (200, 201, 204): raise SystemExit(f'staged upload {name}: {code} {r}')
    fc = AO.shopify(AO.FILE_M, {'files': [{'originalSource': t['resourceUrl'], 'contentType': 'FILE', 'filename': name, 'alt': label}]})['fileCreate']
    if fc['userErrors']: raise SystemExit(f'fileCreate {name}: {fc["userErrors"]}')
    fid = fc['files'][0]['id']
    for _ in range(60):
        n = AO.shopify('query($ids: [ID!]!) { nodes(ids: $ids) { ... on GenericFile { id fileStatus url } ... on MediaImage { id fileStatus } } }', {'ids': [fid]})['nodes'][0]
        if n and n['fileStatus'] == 'READY' and n.get('url'): break
        if n and n['fileStatus'] == 'FAILED': raise SystemExit(f'Shopify could not process {name}')
        time.sleep(2)
    else: raise SystemExit(f'{name}: not READY as a generic file after 2 minutes')
    got = None
    for i in range(12):          # the CDN can take some seconds to serve a new file
        try:
            got = hashlib.md5(urllib.request.urlopen(urllib.request.Request(n['url'], headers={'User-Agent': 'doolittlescuba-tools/1.0'}), timeout=300).read()).hexdigest(); break
        except Exception as e:
            err = e; time.sleep(5 + 3 * i)
    if got is None: raise SystemExit(f'{name}: stored, but could not be read back ({err})')
    if got != want: raise SystemExit(f'{name}: the stored file differs from the one built (md5)')
    return n['url']


def main():
    a = sys.argv[1:]
    def opt(k, d=None): return a[a.index(k) + 1] if k in a else d
    src, out = a[0], a[1]; os.makedirs(out, exist_ok=True)
    only = opt('--design'); sets = (opt('--sets') or ','.join(sorted(BY_CODE))).split(','); cuts = (opt('--cuts') or 'MLS,WLS,MSS,YTH,KID').split(',')
    parts = (opt('--parts') or 'FRONT,LEFT-SLEEVE').split(',')
    index = json.load(open(opt('--index'))) if opt('--index') else []
    own = {(o['code'], o['tone'], o['cut']): o for o in index}          # the colour set's own product: its back and right sleeve, variant ids
    files = {}
    for fn in sorted(os.listdir(src)):
        m = NAME.match(fn)
        if m: files[(m.group(2), m.group(1), m.group(3), m.group(4))] = os.path.join(src, fn)
    designs = [only] if only else sorted({k[0] for k in files})
    want = {(o['code'], 'LT' if o['tone'] == 'L' else 'DK', o['cut'], part): o['files'][t]['hash'] for o in index for t, part in (('default', 'FRONT'), ('sleeve_left', 'LEFT-SLEEVE'))}
    for k, p in files.items():      # every source must be the very file Printful prints
        if k[0] in designs and k[2] in cuts and k[3] in parts and k in want and hashlib.md5(open(p, 'rb').read()).hexdigest() != want[k]:
            raise SystemExit(f'{os.path.basename(p)}: not the file Printful has (md5 differs)')
    upload = None; AO_ = None; a_ = a; checked = []
    if '--upload' in a:
        sys.path.insert(0, os.path.join(ROOT, 'tools')); import aquatic_order as AO; AO_ = AO; upload = lambda q, label: upload_file(AO, q, label)
    for d in designs:
        man, n = [], 0
        for tn in ('LT', 'DK'):
            for cut in cuts:
                for part in parts:
                    p = files.get((d, tn, cut, part))
                    if not p: raise SystemExit(f'missing source {d} {tn} {cut} {part}')
                    for s in sets:
                        if s == d: continue
                        im, dpi = swap(p, BY_CODE[d][TONE[tn]], BY_CODE[s][TONE[tn]], part)
                        name = f'DS-RGC-{tn}_{s}x{d}_{cut}_{part}.png'; q = os.path.join(out, name)
                        im.save(q, dpi=dpi or (300, 300), compress_level=6); n += 1
                        e = dict(set=s, design=d, tone=TONE[tn], cut=cut, part=part, file=name, w=im.size[0], h=im.size[1],
                                 md5=hashlib.md5(open(q, 'rb').read()).hexdigest(), source=os.path.basename(p))
                        o = own.get((s, 'L' if tn == 'LT' else 'D', cut))
                        if o: e.update(back_id=o['files']['back']['id'], right_id=o['files']['sleeve_right']['id'], product_id=o['product_id'], variants=o['variants'])
                        if upload:
                            e['url'] = upload(q, f'Custom swim shirt print file · {s} x {d} · {cut} · {part}'); os.remove(q)
                        if upload and '--printful-check' in a_ and not checked:
                            r = AO_.printful('POST', '/v2/files', {'role': 'printfile', 'url': e['url'], 'filename': name, 'visible': False})
                            print('printful /v2/files ->', json.dumps(r)[:900], flush=True); checked.append(1)
                            import time
                            for _ in range(10):
                                time.sleep(6); g = AO_.printful('GET', f"/v2/files/{r['data']['id']}"); print('   status', json.dumps(g)[:600], flush=True)
                                if g['data'].get('status') not in ('waiting', 'pending', None): break
                        man.append(e)
        json.dump(man, open(os.path.join(out, f'manifest_{d}.json'), 'w'), indent=0)
        print(d, n, 'files', flush=True)


if __name__ == '__main__':
    main()
