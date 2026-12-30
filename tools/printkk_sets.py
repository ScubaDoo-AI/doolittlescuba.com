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
import os, sys, json, glob, io, time, gc, math
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
Image.MAX_IMAGE_PIXELS = None

# PrintKK lays every print area on a square board and puts an uploaded image centred on that board, scaled to fit it
# ("contain") or to fill it ("cover"). The pattern piece sits somewhere on the board, often off centre, so the file to
# send is the whole board with the art drawn where the piece is. Measured in the design maker on 7 Dec 2026:
# board = x 94..957, y 264..1126 (864 units); per area: recommended px (W, H) and the piece's box on the board.
BOARD = (94, 264, 864)
SUN = {'Front': ((6259, 8807), (246, 298, 803, 1084)), 'Back': ((6259, 8821), (248, 299, 804, 1084)),
       'Left sleeve': ((4348, 7677), (520, 332, 956, 1105)), 'Right sleeve': ((4348, 7677), (95, 333, 531, 1105)),
       'Placket': ((4322, 992), (395, 282, 656, 342))}
LEG = {'Left leg': ((4192, 7874), (278, 265, 773, 1126)), 'Right leg': ((4192, 7874), (278, 265, 773, 1126))}
BIK = {'Left front': ((4748, 9366), (474, 479, 761, 1047)), 'Right front': ((4748, 9366), (290, 479, 577, 1047)),
       'Left back': ((8858, 9779), (94, 487, 632, 1080)), 'Right back': ((8858, 9779), (419, 487, 957, 1080)),
       'Front': ((5586, 2905), (357, 343, 695, 518)), 'Back': ((13417, 3318), (118, 310, 933, 510))}
DRESS = {'Right Cup': ((4901, 3857), (270, 270, 733, 633)), 'Left Cup': ((4901, 3857), (318, 270, 781, 633)),
         'Front waist': ((4901, 1441), (305, 573, 746, 701)), 'Front Skirt': ((5905, 3480), (96, 616, 954, 1121)),
         'Shorts - Front': ((5846, 5318), (272, 657, 778, 1119)), 'Shorts - Back': ((5846, 4823), (273, 658, 778, 1075)),
         'Back Left': ((834, 590), (259, 438, 420, 551)), 'Back Right': ((834, 590), (631, 438, 792, 551)),
         'Left straps': ((1371, 354), (406, 461, 751, 548)), 'Right straps': ((1371, 354), (300, 461, 645, 548)),
         'Back waist': ((4901, 1532), (317, 572, 733, 701)), 'Back Skirt': ((5905, 3488), (96, 616, 954, 1121))}


def piece_box(box, n):
    """The piece's box on an n x n board image → (x, y, w, h) in px."""
    k = n / BOARD[2]; x0, y0, x1, y1 = box
    return (x0 - BOARD[0]) * k, (y0 - BOARD[1]) * k, (x1 - x0 + 1) * k, (y1 - y0 + 1) * k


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


def panel(n, ground, box, items=()):
    """An n x n board in the ground colour + items [(crop, src_bg, width or None, height or None, cx, cy)], recoloured
    to the ground. Width, height, cx and cy are fractions of the piece (its box on the board)."""
    out = Image.new('RGB', (n, n), tuple(int(v) for v in ground)); px, py, pw, ph = piece_box(box, n)
    for crop, sbg, tw, th, cx, cy in items:
        k = min(tw * pw / crop.shape[1] if tw else 9e9, th * ph / crop.shape[0] if th else 9e9)
        im = Image.fromarray(crop.astype(np.uint8))
        im = im.resize((max(1, round(crop.shape[1] * k)), max(1, round(crop.shape[0] * k))), Image.LANCZOS)
        c = np.clip(np.asarray(im, dtype=np.int16) - sbg + ground, 0, 255).astype(np.uint8)
        x, y = round(px + cx * pw - c.shape[1] / 2), round(py + cy * ph - c.shape[0] / 2)
        assert x >= px and y >= py and x + c.shape[1] <= px + pw and y + c.shape[0] <= py + ph, ('art off piece', n, c.shape, x, y)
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


SHARK_SCALE = 1.0          # leggings: size of the hip shark signature against the v3 size (size trials)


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
        def put(kind, spec, n, items_by_area, grounds, ver='2'):
            areas, flat = {}, []
            for a, (sz, box) in spec.items():
                items = items_by_area.get(a, ()); m = n if items else 400                # a plain area: a small board, stretched by PrintKK
                p = f'{out}/{set_name} Set/PrintKK {kind}/DS-KK{ver}-SIG-{tone}_{code}_{site}_{slug(kind)}_{slug(a)}_board{m}.png'
                if os.environ.get('KK_ONLY') and kind not in os.environ['KK_ONLY']:      # regenerate one garment only
                    areas[a] = p
                    if not items: flat.append(a)
                    continue
                save(panel(m, grounds.get(a, body), box, items), p); areas[a] = p; gc.collect()
                if not items: flat.append(a)
            return areas, flat
        fb, bb, ls, rs = s['FRONT'], s['BACK'], s['LEFT-SLEEVE'], s['RIGHT-SLEEVE']
        sun = put('Sun Shirt', SUN, 7500, {                                              # as the rash guard: plate on the chest, block on the upper back
            'Front': [(fb[0], fb[1], fb[0].shape[1] * .75 / 6259, None, .5, fb[2][1])],
            'Back': [(bb[0], bb[1], bb[0].shape[1] * .75 / 6259, None, .5, bb[2][1])],
            'Left sleeve': [(ls[0], ls[1], None, ls[0].shape[0] * .71 / 7677, .53, .50)],
            'Right sleeve': [(rs[0], rs[1], None, rs[0].shape[0] * .71 / 7677, .47, max(rs[2][1], .36))],
        }, {'Left sleeve': slv, 'Right sleeve': slv, 'Placket': slv})
        mk, shark = mark_of(bb[0], bb[1]), o['RIGHT-SLEEVE']                             # the other set's shark is drawn for this ground
        # Leggings v3 (Eric, 8 Dec): shark signature on the left outer hip (the shirt's shark is on the right sleeve);
        # DS mark about 1 in wide on the right front, about 1 in under the waistband. No site text.
        # On the Right leg piece the outer side is the centre line and the front is to its right; 1 in is taken as 4.7 % of the piece's width.
        leg = put('Leggings', LEG, 7500, {
            'Left leg': [(shark[0], shark[1], .16 * SHARK_SCALE, .0667 * SHARK_SCALE, .47, .19)],   # v4: 2/3 of the v3 size (Eric, 8 Dec)
            'Right leg': [(mk, bb[1], .047, None, .75, .135)]}, {}, ver='4' if SHARK_SCALE == 1 else '4s%d' % round(SHARK_SCALE * 100))
        bik = put('Biker Shorts', BIK, 6000, {                                           # on the side pocket panels, below the pocket; no site text
            'Left back': [(mk, bb[1], .15, None, .15, .78)],
            'Right back': [(shark[0], shark[1], .22, .12, .85, .78)]}, {})
        for kind, prod, (areas, flat) in (('Sun Shirt', 'MSSQ6E', sun), ('Leggings', 'MFXFSW', leg), ('Biker Shorts', '4JREE0', bik)):
            v = '4' if kind == 'Leggings' else '2'
            res.append({'key': f'SIG{v}-{tone}-{code}-{slug(kind)}', 'product': prod, 'fill': 'contain',
                        'name': f'{kind} DS-SIG-{code} {site.replace("_", " ")} {set_name}',
                        'tags': [f'DS-SIG-{code}', slug(kind).lower(), set_name.lower(), 'womens-set', 'v' + v],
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


HEM = ([0, .045, .14, .19, .335, .5], [.69, .75, .85, .89, .966, 1.0])   # front skirt hem: x from a side seam -> y, as fractions of the piece box (design maker outline)


def gen_swim(kit, n, out, name=''):
    """Each area's board, the pattern laid over the piece at the one-piece's motif size (150 dpi art, 300 dpi template)."""
    meta = json.load(open(f'{kit}/ds-swim-{n}.json')); px, py = meta['period']; x0, y0, x1, y1 = meta['mark']
    tile = Image.open(f'{kit}/ds-swim-{n}-tile.jpg').convert('RGB'); patch = Image.open(f'{kit}/ds-swim-{n}-mark.png').convert('RGB')
    ground = tuple(int(v) for v in np.asarray(tile.resize((8, 8))).reshape(-1, 3).mean(axis=0))
    areas = {}
    for i, (a, ((W, H), box)) in enumerate(DRESS.items()):
        N = round(BOARD[2] / (box[2] - box[0] + 1) * W / 2)                         # board px at half the template's resolution
        bx, by, bw, bh = piece_box(box, N); m = round(.04 * max(bw, bh)) + 12
        rx, ry, rw, rh = max(0, round(bx - m)), max(0, round(by - m)), round(bw + 2 * m), round(bh + 2 * m)
        rw, rh = min(rw, N - rx), min(rh, N - ry)
        if a == 'Front Skirt':                                                      # phase so the mark patch lands on its own spot in the repeat
            tx, ty = round(bx + .70 * bw - (x1 - x0) / 2) - rx, round(by + .60 * bh - (y1 - y0) / 2) - ry; ox, oy = (x0 - tx) % px, (y0 - ty) % py
        else: ox, oy = (i * 611) % px, (i * 947) % py
        if meta.get('nowrap'): ox, oy = max(0, min(ox, px - rw)), max(0, min(oy, py - rh))
        reg = Image.new('RGB', (rw, rh), ground)
        for yy in range(-oy, rh, py):
            for xx in range(-ox, rw, px): reg.paste(tile, (xx, yy))
        if a == 'Front Skirt':                                                      # v4 (Eric, 8 Dec): the mark sits level along the hem, which curves up toward the side seams
            under = np.asarray(reg.crop((tx, ty, tx + x1 - x0, ty + y1 - y0)), dtype=np.int16)
            df = np.asarray(Image.fromarray(np.abs(np.asarray(patch, dtype=np.int16) - under).max(axis=2).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)))
            mk = df > 14; mk[:, mk.sum(axis=0) < 6] = False; mk[mk.sum(axis=1) < 6] = False
            rows_, cols_ = np.maximum.accumulate(mk, axis=1) & np.maximum.accumulate(mk[:, ::-1], axis=1)[:, ::-1], np.maximum.accumulate(mk, axis=0) & np.maximum.accumulate(mk[::-1], axis=0)[::-1]
            hull = rows_ | cols_; yy_, xx_ = np.where(hull); al = Image.fromarray((hull * 255).astype(np.uint8))
            if hull.sum() > .8 * (yy_.max() - yy_.min() + 1) * (xx_.max() - xx_.min() + 1):   # a badge behind the mark: cut it as a clean rounded square
                al = Image.new('L', al.size, 0); w_ = min(xx_.max() - xx_.min(), yy_.max() - yy_.min())
                ImageDraw.Draw(al).rounded_rectangle((int(xx_.min()) + 4, int(yy_.min()) + 4, int(xx_.max()) - 4, int(yy_.max()) - 4), radius=round(.115 * w_), fill=255)
            al = al.filter(ImageFilter.GaussianBlur(1.2))
            ys_, xs_ = np.where(np.asarray(al) > 128); mh = ys_.max() - ys_.min() + 1; cx_, cy_ = (xs_.min() + xs_.max()) / 2, (ys_.min() + ys_.max()) / 2
            fc, e_ = .70, .02; g = lambda f: float(np.interp(min(f, 1 - f), HEM[0], HEM[1])) * bh
            ang = math.atan2(g(fc + e_) - g(fc - e_), 2 * e_ * bw)                    # the hem's slope at the mark (image y runs down)
            rgba = patch.convert('RGBA'); rgba.putalpha(al)
            big = Image.new('RGBA', (3 * (x1 - x0), 3 * (y1 - y0)), (0, 0, 0, 0)); big.paste(rgba, (round(1.5 * (x1 - x0) - cx_), round(1.5 * (y1 - y0) - cy_)))
            big = big.rotate(-math.degrees(ang), resample=Image.BICUBIC)               # centred on the mark, so it turns about its own middle
            d_ = .03 * bh + mh / 2; hx, hy = bx + fc * bw, by + g(fc)                    # mark centre: off the hem along its normal
            mx, my = hx + math.sin(ang) * d_, hy - math.cos(ang) * d_
            reg.paste(big, (round(mx - big.size[0] / 2) - rx, round(my - big.size[1] / 2) - ry), big)
        im = Image.new('RGB', (N, N), ground); im.paste(reg, (rx, ry))
        p = f'{out}/DS-KK5-SWIM-{n}_SWIM-DRESS_{slug(a)}_board{N}.jpg'
        os.makedirs(out, exist_ok=True); im.save(p, quality=90); areas[a] = p
    return {'key': f'SWIM5-{n}-DRESS', 'product': '35SGJT', 'fill': 'contain', 'name': f'Swim Dress DS-SWIM-{n} {name}'.strip(),
            'tags': [f'DS-SWIM-{n}', 'swim-dress', 'womens-set', 'v5'], 'areas': areas}


def gen_swim3(n, out, pick=None):
    """The PrintKK swim trio for one His & Hers set (9 Dec 2026): 19CGMB ruffle one-piece, WJMRN long sleeve two piece,
    VCKPQ1 coverup. pick: build the coverup in another direction than the set's own (set 29 is offered both ways)."""
    import shutil, printkk_swim3 as S3
    os.makedirs(out, exist_ok=True); shutil.copy(f'printkk-kits/swim-his/ds-swim-{n}-his.jpg', f'{out}/DS-SWIM-{n}_TR_back.jpg')
    if pick: os.environ['COVER_PICK'] = pick
    try: S3.run('printkk-kits/swim', n, out, out + '/proof')
    finally: os.environ.pop('COVER_PICK', None)
    files = json.load(open(f'{out}/proof/swim3-{n}.json'))['files']; res = {}
    for kind, prod, k in (('Ruffle One-Piece', '19CGMB', 'OP'), ('Long Sleeve Two Piece', 'WJMRN', 'TWO'), ('Coverup', 'VCKPQ1', 'COV')):
        res[f'SWIM3-{n}-{k}'] = {'key': f'SWIM3-{n}-{k}', 'product': prod, 'fill': 'contain', 'name': f'{kind} DS-SWIM-{n}',
                                 'tags': [f'DS-SWIM-{n}', {'OP': 'ruffle-one-piece', 'TWO': 'ls-two-piece', 'COV': 'coverup'}[k], 'womens-set', 'swim3'],      # PrintKK: a tag is at most 20 characters
                                 'areas': {a.split('|')[1]: p for a, p in files.items() if a.startswith(kind + '|')}}
    return res


STATE = 'tools/data/printkk_sets.json'


def fetch_panels(want, limit, out='/tmp/kk/panels'):
    """want = {files: {path: [bundle, offset, length, md5]}, urls: {bundle: url}, designs: [...]}. Each bundle is a PDF whose
    pages are the panel JPGs, byte for byte. Unpacks what the designs still to build need → a manifest for build()."""
    import hashlib, urllib.request
    from concurrent.futures import ThreadPoolExecutor
    st = json.load(open(STATE)) if os.path.exists(STATE) else {'designs': {}}
    todo = [d for d in want['designs'] if not st['designs'].get(d['key'], {}).get('design_code')][:limit]
    by = {}
    for p in sorted({p for d in todo for p in d['areas'].values()}): by.setdefault(want['files'][p][0], []).append(p)

    def one(b):
        for k in range(5):
            try:
                raw = urllib.request.urlopen(want['urls'][b], timeout=300).read(); break
            except Exception:
                if k == 4: raise
                time.sleep(5 * (k + 1))
        for p in by[b]:
            _, o, n, h = want['files'][p]; j = raw[o:o + n]
            assert hashlib.md5(j).hexdigest() == h, ('panel does not match', p)
            f = f'{out}/{p}'; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'wb').write(j)
    with ThreadPoolExecutor(8) as ex: list(ex.map(one, by))
    man = [dict(d, areas={a: f'{out}/{p}' for a, p in d['areas'].items()}) for d in todo]
    json.dump(man, open('/tmp/kk/manifest.json', 'w')); print('panels ready:', sum(map(len, by.values())), 'for', len(man), 'designs', flush=True)
    return '/tmp/kk/manifest.json'


def gen_ops(n, out):
    """Ruffle one-piece built by piece, ruffle and body as separate designs (tools/printkk_op_split.py): one design per picked direction."""
    import printkk_op_split as G
    res = G.build('printkk-kits', n, out); slug = lambda v: v.lower().replace(' ', '-')
    return {f'SWIM3-{n}-OPS-{L}': {'key': f'SWIM3-{n}-OPS-{L}', 'product': '19CGMB', 'fill': 'contain', 'name': f'Ruffle One-Piece DS-SWIM-{n} {G.VARIANT[L]}',
                                   'tags': [f'DS-SWIM-{n}', 'ruffle-one-piece', slug(G.VARIANT[L]), 'womens-set', 'op-split'], 'areas': a} for L, a in res.items()}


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
        cache[prod] = [(g['isWhole'], {a['printAreaName']: a['printAreaCode'] for a in g['printAreas']}) for g in r['data']['productPrintAreas']]   # every print-area group (19CGMB: per-piece and whole 'Surface')

    def keep():
        with lock: json.dump(st, open(STATE, 'w'), indent=1)

    def one(m):
        if time.time() > t_end or m['product'] not in cache: return
        grp = next((g for g in cache[m['product']] if set(g[1]) == set(m['areas'])), None)           # the group whose areas are exactly this design's
        if not grp: say('area mismatch', m['key'], sorted(m['areas']), [sorted(g[1]) for g in cache[m['product']]]); return
        whole, codes = grp
        pa = []
        for a, path in m['areas'].items():
            flat = a in m.get('flat', ())
            raw = open(path, 'rb').read()
            h = hashlib.md5(raw).hexdigest()
            img = st['images'].get(h) or kk.upload_raw(raw, os.path.basename(path)[-50:])
            if not img: say('upload failed', m['key'], a); return
            with lock: st['images'][h] = img
            pa.append({'imageFillingMode': 'cover' if flat else m['fill'], 'imageId': img, 'printAreaCode': codes[a]})
        keep()
        found = existing(kk, m) if {'rb21', 'rb22', 'pat23', 'rb30', 'rb31', 'rb31b', 'rb31c'} & set(m['tags']) else None                      # made by an earlier run whose create timed out or whose list was not saved
        if found: say('already in PrintKK', m['key'], found)
        body = {'designTags': m['tags'][:10], 'isWhole': whole, 'productCode': m['product'], 'productPrintAreas': pa}
        c, r, task = 200, {}, None
        for i in range(8):                                                         # one send at a time, looking for the design before sending again: a refused
            if found: break                                                         # or timed-out create can still have made it (two Keyhole copies, 22 Dec 2026)
            try: c, r = kk.call('POST', '/api/v1/design', body, tries=1)
            except Exception as e: c, r = 0, repr(e)
            task = r.get('data') if isinstance(r, dict) and r.get('code') == 200 else None
            if task: break
            time.sleep(25); found = existing(kk, m)
        if isinstance(task, dict): task = task.get('taskId')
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
        import sealed; want = sealed.read(sys.argv[2]); lim = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
        if isinstance(want, dict):             # finished panels (22 Dec 2026): no kits, the boards come from the CDN
            build(fetch_panels(want, lim), lim); sys.exit()
        st = json.load(open(STATE)) if os.path.exists(STATE) else {'designs': {}}
        todo = [w for w in want if not st['designs'].get(w['key'], {}).get('design_code')][:lim]; man, got = [], {}
        for w in todo:
            src = w['src']
            if 'shark' in w:                   # a size trial of the leggings' hip signature
                globals()['SHARK_SCALE'] = w['shark']; src = w['src'] + '@%s' % w['shark']
                got[src] = {e['key']: e for e in gen_sig('printkk-kits/sig', w['src'][4:], '/tmp/kk/' + src)}; globals()['SHARK_SCALE'] = 1.0
            if src not in got and src.startswith('ops-'):          # ruffle one-piece by piece, Eric's picks of 10 Dec 2026
                got[src] = gen_ops(src[4:6], '/tmp/kk/' + src)
            if src not in got and src.startswith('swim3-'):       # ruffle one-piece, long sleeve two piece, coverup (tools/printkk_swim3.py)
                got[src] = gen_swim3(src[6:8], '/tmp/kk/' + src.replace('@', '_'), src[9:] or None)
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
