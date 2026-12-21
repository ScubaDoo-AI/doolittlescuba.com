#!/usr/bin/env python3
"""PrintKK women's swim trio (9 Dec 2026) for the 41 His & Hers "hers" prints, from the swim kits (tile + mark patch):
  19CGMB Off Shoulder Ruffle One-Piece   one Surface file at the piece's own shape (contain)
  WJMRN  Long Sleeve Two Piece           7 square boards, her repeat, DS mark at the wearer's left hip of the Front rise
  VCKPQ1 Swimsuit Coverup                3 square boards: a companion, not a copy - ghosted large-scale motif on the
                                         suit's ground colour, pinstripes in the print's accent, the suit print as a hem border
usage: kk_swim3.py <kit dir> <NN> <out dir> <proof dir>
Piece boxes are in PrintKK's 1200-unit board (the transparent hole of each area's mockup image, read 9 Dec 2026)."""
import sys, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
Image.MAX_IMAGE_PIXELS = None
TWO = {'Front': (285, 13, 914, 577), 'Placket': (313, 3, 885, 85), 'Right sleeve': (253, 3, 777, 929), 'Left sleeve': (422, 3, 946, 929),
       'Back': (287, 4, 912, 578), 'Back rise': (258, 581, 941, 1165), 'Front rise': (267, 583, 931, 1200)}
COV = {'Right front': (57, 40, 616, 1111), 'Left front': (583, 40, 1142, 1111), 'Back': (1, 42, 1199, 1155)}
N_TWO, N_COV = 3320, {'Right front': 4860, 'Left front': 4860, 'Back': 4680}
OP = (2393, 3632); OP_MARK = (.765, .70)          # mark centre as a fraction of the piece: wearer's left, above the leg opening
RISE_MARK = (812, 758)                            # board units: wearer's left hip of the Front rise
COV_MARK = (968, 812); BAND = 871                 # coverup: mark centre on the Left front; hem border height in px (5.8 in)
GHOST = 1.6
# outlines for the proof only: rows of (y, left, right) in board units
SH = {'OP': [(0,.036,.962),(.14,0,1),(.2,.004,.996),(.3,.04,.94),(.4,.145,.86),(.5,.152,.845),(.56,.173,.826),(.64,.15,.85),(.76,.107,.891),(.80,.18,.82),(.88,.305,.69),(.96,.42,.6),(1,.415,.583)],
 'Front': [(13,488,711),(98,403,796),(182,357,842),(267,304,895),(295,287,912),(380,303,896),(492,317,882),(577,321,878)],
 'Right sleeve': [(3,471,475),(49,438,586),(142,389,627),(235,325,694),(281,266,756),(327,262,769),(512,299,732),(744,339,692),(929,362,668)],
 'Left sleeve': [(3,724,728),(49,613,761),(142,572,810),(235,505,874),(281,443,933),(327,430,937),(512,467,900),(744,507,860),(929,531,837)],
 'Front rise': [(583,323,876),(707,295,904),(831,267,931),(862,346,854),(893,417,782),(955,488,712),(1048,526,673),(1172,530,669)],
 'Back rise': [(581,323,876),(727,287,912),(844,258,941),(873,306,893),(931,373,826),(1019,447,752),(1107,504,695),(1165,534,665)],
 'Right front': [(40,422,422),(85,299,470),(174,58,545),(263,76,596),(352,91,616),(709,140,616),(1090,170,616),(1111,171,593)],
 'Left front': [(40,777,777),(85,729,900),(174,654,1141),(263,603,1123),(352,583,1108),(709,583,1059),(1090,583,1029),(1111,606,1028)],
 'Back': [(42,416,417),(88,286,915),(181,21,1181),(228,6,1193),(599,63,1137),(1155,118,1082)]}
slug = lambda s: s.replace(' ', '-').upper()


def fill(tile, w, h, ox, oy, mirror):
    """A w x h sheet of the repeat, starting at (ox, oy) of the tile. mirror: flip alternate tiles (a scene that does not wrap)."""
    px, py = tile.size; out = Image.new('RGB', (w, h))
    fl = {} 
    j0 = (oy // py); y = -(oy % py); j = j0
    while y < h:
        i = (ox // px); x = -(ox % px)
        while x < w:
            k = ((i % 2), (j % 2)) if mirror else (0, 0)
            if k not in fl:
                t = tile
                if k[0]: t = t.transpose(Image.FLIP_LEFT_RIGHT)
                if k[1]: t = t.transpose(Image.FLIP_TOP_BOTTOM)
                fl[k] = t
            out.paste(fl[k], (x, y)); x += px; i += 1
        y += py; j += 1
    return out


def phased(tile, meta, w, h, cx, cy, patch, mirror):
    """The repeat over w x h with the mark patch centred at (cx, cy), the repeat phased so the patch lands on its own spot."""
    px, py = tile.size; x0, y0, x1, y1 = meta['mark']; pw, ph = x1 - x0, y1 - y0
    tx, ty = round(cx - pw / 2), round(cy - ph / 2); ox, oy = x0 - tx, y0 - ty
    if mirror:
        ok = 0 <= ox <= px - w and 0 <= oy <= py - h
        ox, oy = max(0, min(ox, max(0, px - w))), max(0, min(oy, max(0, py - h)))
    else: ox, oy = ox % px, oy % py; ok = True
    im = fill(tile, w, h, ox, oy, mirror)
    al = Image.new('L', (pw, ph), 0); ImageDraw.Draw(al).rounded_rectangle((6, 6, pw - 7, ph - 7), radius=28, fill=255)
    im.paste(patch, (tx, ty), al.filter(ImageFilter.GaussianBlur(3 if ok else 1.2)))
    return im


def palette(tile, ground):
    s = np.asarray(tile.resize((123, 172)).quantize(10, method=Image.Quantize.MEDIANCUT).convert('RGB'), dtype=np.float32).reshape(-1, 3)
    cols, cnt = np.unique(s, axis=0, return_counts=True); best, acc = -1, None
    for c, n in zip(cols, cnt):
        mx, mn = c.max(), c.min(); sat = (mx - mn) / (mx + 1); d = np.abs(c - ground).max()
        if d <= 70 or abs(float(c @ [.299, .587, .114]) - float(ground @ [.299, .587, .114])) < 55: continue          # the stripe must read against the ground
        sc = (sat + .15) * (mx / 255 + .2) * (n / len(s)) ** .25
        if sc > best: best, acc = sc, c
    lum = float(ground @ [.299, .587, .114])
    if acc is None: acc = np.array([255, 255, 255.]) if lum < 140 else np.array([16, 42, 84.])
    return acc, lum


COVER_PICKS = {'01': 'A', '02': '6G', '03': '6G', '04': '6G', '05': '6G', '06': '6G', '07': '6G', '08': '6G', '09': '6', '10': '6G', '11': 'A',
               '12': '6G', '13': '6G', '14': '6G', '16': '6G', '17': '6G', '18': '6G', '19': '6G', '20': '6G', '21': '6', '22': '6G', '23': '6G',
               '26': '6G', '27': '6G', '28': '6G', '29': '6G', '30': '6G', '31': '6G', '35': '6G', '36': '6G', '38': '6G', '39': '6G', '41': '6',
               '42': '6G', '43': '6G', '44': '6G', '45': '6G', '46': '6G', '47': '6', '48': '6G', '49': '6G'}      # Eric's pick sheets v2, 9 Dec 2026 (29: 6 and 6G both circled)
GHOST_K = {'04': .34, '29': .34}
SLEEVE_MARK, SLEEVE_K = (1078, 305), .5                           # wearer's left sleeve, board units; patch scaled so the mark is about 1 in
HIS_SCENE = {'03', '28', '41', '46', '48'}   # 21 Dec rebuild: 41, 46, 48 his are cover-fit scenes too                                                   # his print is a single scene (cover-fit on the trunks)                                     # dark-on-dark sets read faint at the standard .26


def ghost_of(src, ground, lum, strength=.26):
    """Tone-on-tone ghost of any print on the given ground; whites lift further so inner detail survives."""
    a = np.asarray(src, dtype=np.float32); q = (a[::4, ::4] // 24).reshape(-1, 3); u, c = np.unique(q, axis=0, return_counts=True); own = u[c.argmax()] * 24 + 12
    d = np.abs(a - own).max(axis=2) / 255; al = np.clip((d - .10) / .40, 0, 1); del d
    L = a @ np.array([.299, .587, .114], dtype=np.float32); hi = np.clip((L - 170) / 60, 0, 1); del a, L
    k = al * strength + hi * al * .16
    tone = np.array([255, 255, 255.], dtype=np.float32) if lum < 150 else (ground * .45).astype(np.float32)
    return Image.fromarray((ground + k[..., None] * (tone - ground)).astype(np.uint8))


def clean_patch(patch, ground, inset=.17):
    """The kit's mark patch is cut from the suit file, so its corners carry scraps of the print. Rebuild it: a solid
    ground square with only the mark's own pixels (taken from the centre, where nothing but the mark sits)."""
    a = np.asarray(patch, dtype=np.int16); h, w, _ = a.shape; g = np.array(ground, dtype=np.int16)
    out = np.empty_like(a); out[:] = g
    y0, y1, x0, x1 = round(h * inset), round(h * (1 - inset)), round(w * inset), round(w * (1 - inset))
    core = a[y0:y1, x0:x1]; m = np.abs(core - g).max(axis=2) > 38
    sub = out[y0:y1, x0:x1]; sub[m] = core[m]
    return Image.fromarray(out.astype(np.uint8))


def run(kit, n, out, proof):
    meta = json.load(open(f'{kit}/ds-swim-{n}.json')); mirror = bool(meta.get('nowrap'))
    tile = Image.open(f'{kit}/ds-swim-{n}-tile.jpg').convert('RGB'); patch = Image.open(f'{kit}/ds-swim-{n}-mark.png').convert('RGB')
    pa = np.asarray(patch, dtype=np.float32); ground = np.median(np.concatenate([pa[46:58, 46:-46].reshape(-1, 3), pa[-58:-46, 46:-46].reshape(-1, 3), pa[46:-46, 46:58].reshape(-1, 3)]), axis=0)   # inside the solid patch, clear of the print around it
    acc, lum = palette(tile, ground); files = {}; pv = {}; cpatch = clean_patch(patch, ground)
    def keep(im, kind, name, a):
        sub = os.environ.get('COVER_SUB', '') if kind == 'Coverup' else ''
        p = f'{out}/PrintKK {kind}{sub}/DS-KK1-SWIM-{n}_{slug(kind)}_{slug(a)}_{name}.jpg'
        os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p, quality=90, subsampling=0); files[f'{kind}|{a}'] = p
    # --- one-piece
    im = phased(tile, meta, OP[0], OP[1], OP_MARK[0] * OP[0], OP_MARK[1] * OP[1], patch, mirror)
    keep(im, 'Ruffle One-Piece', f'{OP[0]}x{OP[1]}', 'Surface'); pv['OP'] = im.resize((OP[0] // 8, OP[1] // 8), Image.LANCZOS)
    # --- two piece
    k = N_TWO / 1200
    for i, (a, (x0, y0, x1, y1)) in enumerate(TWO.items()):
        rx, ry, rw, rh = 0, 0, N_TWO, N_TWO            # v2 (9 Dec, PrintKK mockup check): fill the whole board; the measured boxes were narrower than the real pieces
        if a == 'Front rise': reg = phased(tile, meta, rw, rh, RISE_MARK[0] * k - rx, RISE_MARK[1] * k - ry, patch, mirror)
        else:
            ox, oy = (i * 611) % tile.size[0], (i * 947) % tile.size[1]
            if mirror: ox, oy = min(ox, max(0, tile.size[0] - rw)), min(oy, max(0, tile.size[1] - rh))
            reg = fill(tile, rw, rh, ox, oy, mirror)
        im = Image.new('RGB', (N_TWO, N_TWO), tuple(int(v) for v in ground)); im.paste(reg, (rx, ry))
        keep(im, 'Long Sleeve Two Piece', f'board{N_TWO}', a); pv[a] = im.resize((600, 600), Image.LANCZOS)
    # --- coverup: ghost of the print at 1.6x on the ground, accent pinstripes, the print as a hem border
    # v3 (Eric's pick sheets, 9 Dec): body per set = A ghost of her print, 6 his print, 6G his print ghosted like A
    pick = os.environ.get('COVER_PICK') or COVER_PICKS.get(n, 'A'); cmirror = mirror
    if pick == 'A':
        big = tile.resize((round(tile.size[0] * GHOST / 2), round(tile.size[1] * GHOST / 2)), Image.BICUBIC)       # built at half size, enlarged: a soft ghost
        d = np.abs(np.asarray(big, dtype=np.float32) - ground).max(axis=2) / 255
        al = np.clip((d - .10) / .40, 0, 1); tone = np.array([255, 255, 255.]) if lum < 150 else ground * .45
        g = ground + (al * .26)[..., None] * (tone - ground)
        ghost = Image.fromarray(g.astype(np.uint8)).resize((big.size[0] * 2, big.size[1] * 2), Image.BICUBIC); del big, d, al, g
    else:
        his = Image.open(f'{out}/DS-SWIM-{n}_TR_back.jpg').convert('RGB')
        if n in HIS_SCENE: cmirror = True                                 # his print is one scene, not a repeat: use the whole sheet, mirrored at its edges
        else: cmirror = False                                            # 21 Dec rebuild: the kit holds exactly one repeat of his print
        if pick == '6': ghost = his
        else:
            hb = his.resize((round(his.size[0] * GHOST / 2), round(his.size[1] * GHOST / 2)), Image.BICUBIC)
            gh = ghost_of(hb, ground, lum, GHOST_K.get(n, .26)); ghost = gh.resize((hb.size[0] * 2, hb.size[1] * 2), Image.BICUBIC); del hb, gh
    for i, (a, (x0, y0, x1, y1)) in enumerate(COV.items()):
        N = N_COV[a]; k = N / 1200; m = 60
        rx, ry = max(0, round(x0 * k) - m), max(0, round(y0 * k) - m); rw, rh = min(N - rx, round((x1 - x0) * k) + 2 * m), min(N - ry, round((y1 - y0) * k) + 2 * m)
        reg = fill(ghost, rw, rh, (i * 1511) % ghost.size[0], (i * 977) % ghost.size[1], cmirror)
        hem = round(y1 * k) - ry; top = hem - BAND; dr = ImageDraw.Draw(reg); ac = tuple(int(v) for v in acc); gr = tuple(int(v) for v in ground)
        border = fill(tile, rw, rh - top, (i * 733) % tile.size[0], 0 if mirror else (tile.size[1] - BAND) % tile.size[1], mirror); reg.paste(border, (0, top))
        dr.rectangle((0, top - 78, rw, top), fill=gr); dr.rectangle((0, top - 20, rw, top - 1), fill=ac); dr.rectangle((0, top - 52, rw, top - 44), fill=ac)
        if a == 'Left front':
            pw, ph = patch.size; cx, cy = COV_MARK[0] * k - rx, top - 78 - 70 - ph / 2
            if pick == '6': cy = top + BAND / 2                          # his print is not her ground: the mark (on her ground patch) sits in her hem border
        if a == 'Left front':                                            # v4 (Eric, 9 Dec): DS mark on one sleeve, the wearer's left; centre read off PrintKK's mockup with a dot grid
            sp = cpatch.resize((round(patch.size[0] * SLEEVE_K), round(patch.size[1] * SLEEVE_K)), Image.LANCZOS); sw, sh = sp.size
            sm = Image.new('L', (sw, sh), 0); ImageDraw.Draw(sm).rounded_rectangle((5, 5, sw - 6, sh - 6), radius=round(24 * SLEEVE_K), fill=255)
            reg.paste(sp, (round(SLEEVE_MARK[0] * k - rx - sw / 2), round(SLEEVE_MARK[1] * k - ry - sh / 2)), sm.filter(ImageFilter.GaussianBlur(3)))
            ma = Image.new('L', (pw, ph), 0); ImageDraw.Draw(ma).rounded_rectangle((8, 8, pw - 9, ph - 9), radius=40, fill=255)
            reg.paste(cpatch, (round(cx - pw / 2), round(cy - ph / 2)), ma.filter(ImageFilter.GaussianBlur(5)))
        im = Image.new('RGB', (N, N), gr); im.paste(reg, (rx, ry))
        keep(im, 'Coverup', f'board{N}', a); pv[a] = im.resize((600, 600), Image.LANCZOS)
    # --- proof strip: the pieces as PrintKK cuts them
    def cut(a, img, sc=1.0):
        w, h = img.size; rows = SH[a]; f = (w, h) if a == 'OP' else (w / 1200, h / 1200)
        pts = [(r[1] * f[0], r[0] * f[1]) for r in rows] + [(r[2] * f[0], r[0] * f[1]) for r in rows[::-1]]
        mk = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(mk).polygon([(x * 2, y * 2) for x, y in pts], fill=255); mk = mk.resize((w, h), Image.LANCZOS)
        o = Image.new('RGBA', (w, h), (0, 0, 0, 0)); o.paste(img, (0, 0), mk); return o.crop(mk.getbbox())
    S = Image.new('RGB', (2300, 520), (16, 42, 84)); x = 20
    for a, hgt in (('OP', 470), ('Front', 250), ('Right sleeve', 380), ('Front rise', 250), ('Right front', 470), ('Left front', 470), ('Back', 470)):
        c = cut(a, pv[a]); c = c.resize((max(1, round(c.size[0] * hgt / c.size[1])), hgt), Image.LANCZOS)
        if a == 'Front':                                               # top over bottom
            r = cut('Front rise', pv['Front rise']); r = r.resize((round(r.size[0] * 215 / r.size[1]), 215), Image.LANCZOS)
            S.paste(c, (x, 20), c); S.paste(r, (x + (c.size[0] - r.size[0]) // 2, 285), r); x += c.size[0] + 14; continue
        if a == 'Front rise': continue
        S.paste(c, (x, 25 if hgt >= 470 else 20), c); x += c.size[0] + (60 if a in ('OP', 'Right sleeve') else 16)
    os.makedirs(proof, exist_ok=True); S.crop((0, 0, x + 10, 520)).save(f'{proof}/swim3-{n}.jpg', quality=88)
    json.dump({'n': n, 'ground': [int(v) for v in ground], 'accent': [int(v) for v in acc], 'files': files}, open(f'{proof}/swim3-{n}.json', 'w'))
    print(n, 'ok', [int(v) for v in ground], [int(v) for v in acc], flush=True)


if __name__ == '__main__': run(*sys.argv[1:5])
