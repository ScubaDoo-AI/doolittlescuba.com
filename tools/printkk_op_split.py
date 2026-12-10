#!/usr/bin/env python3
"""PrintKK Off Shoulder Ruffle One-Piece (19CGMB) built by separate pieces: ruffle and body as different designs.
Print files for Eric's picks of 10 Dec 2026 (pick sheets 1-7): every circled direction of every set is its own design.

PrintKK's per-piece group: Front pleats, Back pleats (the ruffle, cut as a ring), Front, Back (the body), Left/Right sleeve
(arm bands under the ruffle). Each file is a square board; PrintKK fits it to the piece's 1200-unit board (contain).
Geometry measured in the design maker 10 Dec 2026 (see the project note "printkk-ruffle-one-piece-split-designs").

usage: printkk_op_split.py build <kits dir> <NN> <out dir> [letters]     e.g. build kit 14 "<set folder>" BF
       printkk_op_split.py picks                                         print the pick table
The his print is read from <kits>/swim-his/ds-swim-NN-his.jpg, else from <out dir>/DS-SWIM-NN_TR_back.jpg."""
import sys, os, json, numpy as np
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, '/home/claude/kk-sets/tools'):
    if p not in sys.path: sys.path.insert(0, p)
import printkk_swim3 as S

ART_BODY, ART_RUFFLE = 3.4, 2.6                         # 150-dpi art px per board unit (same motif size as the Surface drafts)
N_BODY, N_RUF = round(1200 * ART_BODY), round(1200 * ART_RUFFLE)       # 4080, 3120
RING = {'Front pleats': (597.5, 196.5, 396.8), 'Back pleats': (597.5, 154.3, 397.0)}   # ring centre x, y, outer radius (units)
STRIPES, STRIPE_W = (24, 36), 4.4                        # pinstripes: distance inside the hem edge, width (units)
MARK = (790, 800)                                        # DS mark centre on Front (units): wearer's left hip, front only
HIS_SCALE = .55
AREAS = ('Front pleats', 'Back pleats', 'Front', 'Back', 'Left sleeve', 'Right sleeve')
FOLDER = 'PrintKK Ruffle One-Piece Split'
VARIANT = {'A': 'All-Over', 'B': 'Pinstripe Ruffle', 'C': 'Accent Ruffle', 'D': 'Ghost Ruffle', 'E': 'His-Print Ruffle',
           'F': 'His Ghost Ruffle', 'G': 'Ghost Body', 'H': 'Solid Body'}
# which part goes on which piece (sleeves: ground colour in every direction)
PLAN = {'A': ('RUFFLE_HER', 'RUFFLE_HER', 'FRONT_HER', 'BACK_HER'),
        'B': ('RUFFLE-FRONT_PINSTRIPE', 'RUFFLE-BACK_PINSTRIPE', 'FRONT_HER', 'BACK_HER'),
        'C': ('SOLID_ACCENT', 'SOLID_ACCENT', 'FRONT_HER', 'BACK_HER'),
        'D': ('RUFFLE_HER-GHOST', 'RUFFLE_HER-GHOST', 'FRONT_HER', 'BACK_HER'),
        'E': ('RUFFLE_HIS', 'RUFFLE_HIS', 'FRONT_HER', 'BACK_HER'),
        'F': ('RUFFLE_HIS-GHOST', 'RUFFLE_HIS-GHOST', 'FRONT_HER', 'BACK_HER'),
        'G': ('RUFFLE_HER', 'RUFFLE_HER', 'FRONT_HER-GHOST', 'BACK_HER-GHOST'),
        'H': ('RUFFLE_HER', 'RUFFLE_HER', 'FRONT_SOLID', 'SOLID_GROUND')}
# Eric's pick sheets, 10 Dec 2026 (every circle = one design)
PICKS = {'01': 'D', '02': 'C', '03': 'B', '04': 'B', '05': 'F', '06': 'F', '07': 'C', '08': 'B', '09': 'H', '10': 'A', '11': 'F', '12': 'D',
         '13': 'C', '14': 'BF', '16': 'BH', '17': 'BG', '18': 'BCE', '19': 'CG', '20': 'CG', '21': 'F', '22': 'CF', '23': 'CF', '26': 'DF', '27': 'BF',
         '28': 'CF', '29': 'EF', '30': 'C', '31': 'CF', '35': 'CFG', '36': 'BCH', '38': 'CFH', '39': 'CFH', '41': 'CEF', '42': 'CF', '43': 'BCF', '44': 'BGH',
         '45': 'BC', '46': 'BC', '47': 'BF', '48': 'B', '49': 'BC'}


def set_kit(kits, n, setdir=None):
    meta = json.load(open(f'{kits}/swim/ds-swim-{n}.json')); mirror = bool(meta.get('nowrap'))
    tile = Image.open(f'{kits}/swim/ds-swim-{n}-tile.jpg').convert('RGB'); patch = Image.open(f'{kits}/swim/ds-swim-{n}-mark.png').convert('RGB')
    hp = f'{kits}/swim-his/ds-swim-{n}-his.jpg'
    if os.path.exists(hp): his = Image.open(hp).convert('RGB')
    else:
        his = Image.open(f'{setdir}/DS-SWIM-{n}_TR_back.jpg').convert('RGB')
        if n not in S.HIS_SCENE: his = his.crop((0, 0, 4500, 2400))             # one repeat of his print
    pa = np.asarray(patch, dtype=np.float32)
    pg = np.median(np.concatenate([pa[46:58, 46:-46].reshape(-1, 3), pa[-58:-46, 46:-46].reshape(-1, 3), pa[46:-46, 46:58].reshape(-1, 3)]), axis=0)
    # the print's own ground: the commonest colour of the tile; the mark patch's colour when no colour dominates
    s = np.asarray(tile.resize((246, 345)), dtype=np.int32); q = (s // 12).reshape(-1, 3); uq, cnt = np.unique(q, axis=0, return_counts=True)
    top = uq[cnt.argmax()]; near = np.abs(q - top).max(axis=1) <= 1; tg = s.reshape(-1, 3)[near].mean(axis=0).astype(np.float32)
    ground = tg if near.mean() >= .18 else pg.astype(np.float32)
    acc, lum = S.palette(tile, ground)
    return dict(n=n, meta=meta, mirror=mirror, tile=tile, patch=patch, his=his, ground=ground, patch_ground=pg, acc=acc, lum=lum, share=float(near.mean()))


def _fill(tile, N, ox, oy, mirror):
    px, py = tile.size
    if mirror: ox, oy = min(ox, max(0, px - N)), min(oy, max(0, py - N))
    return S.fill(tile, N, N, int(ox) % (2 * px if mirror else px), int(oy) % (2 * py if mirror else py), mirror)


def part(kit, name):
    """One print board (PIL RGB)."""
    n, tile, his, g, acc, lum, mir = kit['n'], kit['tile'], kit['his'], kit['ground'], kit['acc'], kit['lum'], kit['mirror']
    gk = S.GHOST_K.get(n, .26); hmir = n in S.HIS_SCENE; col = lambda c: tuple(int(round(v)) for v in c)
    half = lambda im: im.resize((im.size[0] // 2, im.size[1] // 2), Image.LANCZOS)
    grow = lambda im, k: im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.BICUBIC)
    mx, my = MARK[0] * ART_BODY, MARK[1] * ART_BODY

    def clean():                                                               # the mark alone on the print's ground
        cp = np.asarray(S.clean_patch(kit['patch'], kit['patch_ground']), dtype=np.float32).copy()
        cp[np.abs(cp - kit['patch_ground']).max(axis=2) < 3] = g
        return Image.fromarray(cp.astype(np.uint8))

    def stamp(im):
        p = clean(); im.paste(p, (round(mx - p.size[0] / 2), round(my - p.size[1] / 2))); return im
    if name == 'FRONT_HER': return S.phased(tile, kit['meta'], N_BODY, N_BODY, mx, my, kit['patch'], mir)
    if name == 'BACK_HER': return _fill(tile, N_BODY, 611, 947, mir)
    if name == 'RUFFLE_HER': return _fill(tile, N_RUF, 300, 500, mir)
    if name == 'SOLID_GROUND': return Image.new('RGB', (N_RUF, N_RUF), col(g))
    if name == 'SOLID_ACCENT': return Image.new('RGB', (N_RUF, N_RUF), col(acc))
    if name in ('RUFFLE-FRONT_PINSTRIPE', 'RUFFLE-BACK_PINSTRIPE'):
        cx, cy, R = RING['Front pleats' if 'FRONT' in name else 'Back pleats']; k = ART_RUFFLE * 2; m = Image.new('L', (N_RUF * 2, N_RUF * 2), 0); d = ImageDraw.Draw(m)
        for ins in STRIPES:
            r = (R - ins) * k
            d.ellipse((cx * k - r, cy * k - r, cx * k + r, cy * k + r), outline=255, width=round(STRIPE_W * k))
        im = Image.new('RGB', (N_RUF, N_RUF), col(g)); im.paste(Image.new('RGB', im.size, col(acc)), (0, 0), m.resize(im.size, Image.LANCZOS)); return im
    if name == 'RUFFLE_HER-GHOST': return _fill(grow(S.ghost_of(half(tile), g, lum, gk), 2.3), N_RUF, 460, 690, mir)
    if name == 'RUFFLE_HIS': return _fill(grow(his, HIS_SCALE), N_RUF, 80, 45, hmir)
    if name == 'RUFFLE_HIS-GHOST': return _fill(grow(S.ghost_of(half(his), g, lum, gk), 2.0), N_RUF, 150, 80, hmir)
    if name == 'FRONT_HER-GHOST': return stamp(_fill(grow(S.ghost_of(half(tile), g, lum, gk), 2.5), N_BODY, 300, 650, mir))
    if name == 'BACK_HER-GHOST': return _fill(grow(S.ghost_of(half(tile), g, lum, gk), 2.5), N_BODY, 1750, 2250, mir)
    if name == 'FRONT_SOLID': return stamp(Image.new('RGB', (N_BODY, N_BODY), col(g)))
    raise KeyError(name)


def build(kits, n, out, letters=None, folder=FOLDER):
    """Write the boards the set's picked directions need; returns {letter: {area: path}} and writes the same as json."""
    letters = letters or PICKS[n]; kit = set_kit(kits, n, out); d = f'{out}/{folder}'; os.makedirs(d, exist_ok=True); done = {}; res = {}
    def keep(name):
        if name not in done:
            im = part(kit, name); p = f'{d}/DS-KK2-SWIM-{n}_RUFFLE-ONE-PIECE_{name}_board{im.size[0]}.jpg'; im.save(p, quality=90, subsampling=0); done[name] = p
        return done[name]
    for L in letters:
        fp, bp, f, b = PLAN[L]; sl = keep('SOLID_GROUND')
        res[L] = {'Front pleats': keep(fp), 'Back pleats': keep(bp), 'Front': keep(f), 'Back': keep(b), 'Left sleeve': sl, 'Right sleeve': sl}
    info = {'set': n, 'ground': [int(round(v)) for v in kit['ground']], 'accent': [int(round(v)) for v in kit['acc']],
            'designs': {L: {'variant': VARIANT[L], 'areas': {a: os.path.basename(p) for a, p in res[L].items()}} for L in res}}
    json.dump(info, open(f'{d}/DS-KK2-SWIM-{n}_RUFFLE-ONE-PIECE_designs.json', 'w'), indent=1)
    return res


if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'build':
        r = build(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else None)
        print(sys.argv[3], {L: len(set(a.values())) for L, a in r.items()}, len({p for a in r.values() for p in a.values()}), 'files', flush=True)
    elif c == 'picks':
        print(sum(len(v) for v in PICKS.values()), 'designs in', len(PICKS), 'sets')
        for n, v in PICKS.items(): print(n, ' '.join(f'{L} {VARIANT[L]}' for L in v))
