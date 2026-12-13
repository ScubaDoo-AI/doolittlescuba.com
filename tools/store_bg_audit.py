#!/usr/bin/env python3
"""Whole-store image audit (Eric, 13 Dec 2026: "Check the entire store and replace non scenic product backgrounds or
branded backgrounds with branded backgrounds, check for white spots btw arms and torso, wrists and hips.")

For every product image (ACTIVE and DRAFT products, tools/dark_bg.py inventory):
  1. not yet on the branded wallpaper → tools/dark_bg.py transform() as before: a plain ground (white or one flat
     colour) is cut out and placed on the wallpaper; a scenic photo / close-up that fills the frame is left alone.
  2. then, on swim listings (the only ones with photos of people), the WHITE-GAP check: a near-white patch
     that does not touch the picture's edge, is flat (studio background, not fabric), and is mostly ringed by skin is a
     gap the edge flood could not reach (between arm and torso, wrist and hip, between the legs). It is filled with the
     wallpaper at the same place.
Outputs in <out>/: report.json (one row per image: method, gaps found and their size), sheets/ (before | after pairs,
24 per sheet, for every image that changes), backups/ (originals of changed images, --apply only).
--apply replaces each changed image in place (fileUpdate: same file, products, position, alt), like dark_bg.py.
"""
import argparse, io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import label, binary_dilation, binary_erosion
import dark_bg as D


def skin(rgb):
    """Skin tones only: red ink and red print (g well under half of r) do not count."""
    r, g, b = (rgb[..., i].astype(int) for i in range(3))
    return (r > 95) & (r > g) & (g > b) & (r - g > 10) & (r - b > 25) & (g > 0.48 * r) & (b > 0.3 * r) & (r - b < 140)


def gaps(im):
    """→ (mask of white gaps, list of their sizes as share of the image)"""
    rgb = np.array(im.convert('RGB')); H, W = rgb.shape[:2]
    mn = rgb.min(2).astype(int)
    lab, n = label(mn >= 236)
    if n == 0: return None, []
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    sizes = np.bincount(lab.ravel())
    sk = skin(rgb)
    # only pictures of a person: skin makes up a real part of the picture (a hand or an arm at least)
    if sk.mean() < 0.03: return None, []
    keep, shares = np.zeros((H, W), bool), []
    lum = rgb.mean(2)
    for i in np.where(sizes >= max(150, int(W * H * 0.00012)))[0]:
        if i == 0 or i in edge: continue
        m = lab == i
        if lum[m].std() > 4.5: continue                          # textured: a white panel of fabric, not background
        ys, xs = np.where(m); sub = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        if binary_erosion(np.pad(sub, 2), iterations=2).sum() < 0.1 * sub.sum(): continue   # thin: lettering or a line
        ring = binary_dilation(m, iterations=max(3, W // 300)) & ~m
        if ring.sum() == 0 or sk[ring].mean() < 0.6: continue   # not ringed by skin: leave it (garment detail)
        keep |= m; shares.append(round(float(m.sum()) / (W * H), 5))
    return (keep if shares else None), shares


def floating_text(im):
    """True when the white-keyed picture has lettering floating on the white ground (a feature graphic such as
    "Zipper + Buckle / Double protection"): many small dark separate pieces. On navy that text would vanish, so the
    picture is kept whole as a card."""
    keyed, _ = D.white_key(im)
    m = np.array(keyed.split()[-1]) > 128
    lab, n = label(m)
    if n < 12: return False
    sizes = np.bincount(lab.ravel()); W, H = im.size
    small = [i for i in range(1, n + 1) if 20 <= sizes[i] <= W * H * 0.0015]
    if len(small) < 12: return False
    lum = np.array(im.convert('L'))
    dark = sum(1 for i in small if lum[lab == i].mean() < 110)
    return dark >= 12


def navy_ground(im):
    """True when the picture already sits on a dark navy ground (a supplier mockup on our navy, e.g. the woven blankets):
    it is branded already, so it is not cut out again."""
    rgb = im.convert('RGB'); w, h = rgb.size
    pts = [(int(w * f / 20), y) for f in range(1, 20) for y in (1, h - 2)] + [(x, int(h * f / 20)) for f in range(1, 20) for x in (1, w - 2)]
    px = [rgb.getpixel(q) for q in pts]
    navy = sum(1 for r, g, b in px if b > r + 8 and (r + g + b) / 3 < 90)
    return navy >= 0.85 * len(px)


def sides_on_wallpaper(im):
    """True when the left and right edges are the branded wallpaper: an on-body photo that runs off the top and bottom
    (treated as full-frame by dark_bg) but is already on the brand background. Scenic photos fail this."""
    rgb = im.convert('RGB'); w, h = rgb.size
    pts = [(x, int(h * f / 20)) for f in range(1, 20) for x in (2, w - 3)]
    near = lambda p, c: max(abs(p[i] - c[i]) for i in range(3)) <= 14
    return sum(1 for q in pts if near(rgb.getpixel(q), D.BG) or near(rgb.getpixel(q), D.TILE)) >= 0.85 * len(pts)


def fill_gaps(im, mask):
    w, h = im.size
    wall = D.wallpaper(w, h)
    m = Image.fromarray((binary_dilation(mask, iterations=2) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))
    out = im.convert('RGB').copy(); out.paste(wall, (0, 0), m)
    return out


def sheet(pairs, path):
    T = 300; cols = 4; rows = (len(pairs) + cols - 1) // cols
    s = Image.new('RGB', (cols * (2 * T + 20), rows * (T + 30)), 'white'); d = ImageDraw.Draw(s)
    for k, (a, b, cap) in enumerate(pairs):
        x, y = (k % cols) * (2 * T + 20), (k // cols) * (T + 30)
        s.paste(a.convert('RGB').resize((T, T)), (x, y + 24)); s.paste(b.convert('RGB').resize((T, T)), (x + T, y + 24))
        d.text((x + 2, y + 6), cap[:80], fill=(0, 0, 0))
    s.save(path, quality=82)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true'); ap.add_argument('--shard', default='0/1')
    ap.add_argument('--out', default='bg-audit-out'); ap.add_argument('--only', default='')
    a = ap.parse_args()
    for d in ('sheets', 'backups'): os.makedirs(os.path.join(a.out, d), exist_ok=True)
    ao = D.AO(); rows = D.inventory(ao)
    if a.only: rows = [r for r in rows if r['product'] in set(a.only.split(','))]
    k, n = (int(x) for x in a.shard.split('/')); rows = [r for j, r in enumerate(rows) if j % n == k]
    print(len(rows), 'images in this shard', '(apply)' if a.apply else '(dry run)', flush=True)
    report, pairs, batch, sheet_no = [], [], [], 0

    def flush():
        if not batch: return
        try:
            D.replace(ao, batch)
            for mid, *_ in batch: next(r for r in report if r['id'] == mid)['replaced'] = True
        except Exception as e:
            for mid, *_ in batch: next(r for r in report if r['id'] == mid)['error'] = str(e)[:300]
            print('  batch failed:', e, flush=True)
        batch.clear()

    for i, row in enumerate(rows):
        rec = {'id': row['id'], 'product': row['product'], 'status': row['status'], 'url': row['url']}; report.append(rec)
        try:
            raw = D.fetch(row['url']); im = Image.open(io.BytesIO(raw)); im.load()
            new, how = (None, 'navy-ground') if navy_ground(im) else D.transform(im, row['tags'])
            if how == 'keyed' and floating_text(im): new, how = D.card(im, *im.size), 'card-text'
            rec['method'] = how
            sticker = 'sticker' in row['tags'] or 'stickers' in row['tags']
            people = 'swim' in row['tags']                      # the only listings with worn (on-body) photos
            base = None if (how.startswith('card') or sticker or not people) else (new if new is not None else (im if (how in ('already', 'navy-ground') or (how == 'skip-fullbleed' and sides_on_wallpaper(im))) else None))
            if base is not None:
                mask, shares = gaps(base)
                if shares:
                    rec['gaps'] = shares; new = fill_gaps(base, mask)
            if new is None: continue
            rec['change'] = True
            nid = row['id'].rsplit('/', 1)[-1]
            pairs.append((im, new, f'{row["product"]} [{rec["method"]}{" +gaps" if rec.get("gaps") else ""}]'))
            if len(pairs) == 24:
                sheet(pairs, os.path.join(a.out, 'sheets', f'{k:02d}-{sheet_no:03d}.jpg')); sheet_no += 1; pairs.clear()
            if a.apply:
                e, fmt, mime = D.ext_of(row['url'])
                open(os.path.join(a.out, 'backups', nid + e), 'wb').write(raw)
                batch.append((row['id'], os.path.basename(row['url'].split('?')[0]), D.save(new, fmt), mime))
                if len(batch) >= 10: flush()
        except Exception as ex:
            rec['error'] = str(ex)[:300]
        if i % 100 == 0: print(f'{i + 1}/{len(rows)}', row['product'], rec.get('method'), flush=True)
    flush()
    if pairs: sheet(pairs, os.path.join(a.out, 'sheets', f'{k:02d}-{sheet_no:03d}.jpg'))
    json.dump(report, open(os.path.join(a.out, f'report-{k:02d}.json'), 'w'), indent=1)
    from collections import Counter
    print('methods:', dict(Counter(r.get('method', 'error') for r in report)),
          '| changes:', sum(1 for r in report if r.get('change')), '| with gaps:', sum(1 for r in report if r.get('gaps')),
          '| replaced:', sum(1 for r in report if r.get('replaced')), '| errors:', sum(1 for r in report if r.get('error')))


if __name__ == '__main__':
    main()
