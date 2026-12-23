"""17 Dec fixes from Eric's marked print:
- lift(path): a dark garment on the navy backdrop disappears in print; cut it out and set it on a lit
  version of the branded wallpaper (brighter navy centre) so the shirt reads.
- gaps(path): white slivers left between arm and torso on the rash guard side views -> backdrop navy."""
import os, sys, hashlib
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.environ.get('LIGHT_WORK', '/tmp/light_work'), 'fix17'); os.makedirs(OUT, exist_ok=True)
MARK = os.path.join(ROOT, 'ds_mark.png')
_S = None


def wallpaper(w, h, lit=False):
    y, x = np.mgrid[0:h, 0:w].astype(float)
    r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h * .45) / (h / 2)) ** 2) / 1.42
    c0 = np.array([92, 120, 166.]) if lit else np.array([30, 52, 90.])   # lit: a lighter navy pool behind the garment
    c1 = np.array([24, 44, 80.]) if lit else np.array([14, 26, 50.])
    bg = c0 + (c1 - c0) * np.clip(r, 0, 1)[..., None] ** (1.0 if lit else 1.3)
    k = w / 2000; m = Image.open(MARK).convert('RGBA'); mw = max(8, round(150 * k))
    m = m.resize((mw, round(m.height * mw / m.width)), Image.LANCZOS); al = np.asarray(m)[..., 3] / 255.
    lift = np.zeros((h, w))
    for row, yy in enumerate(np.arange(-m.height, h + m.height, 342 * k)):
        for xx in np.arange(-mw - (172.5 * k if row % 2 else 0), w + mw, 345 * k):
            x0, y0 = int(xx), int(yy); x1, y1 = max(x0, 0), max(y0, 0); x2, y2 = min(x0 + mw, w), min(y0 + m.height, h)
            if x2 > x1 and y2 > y1: lift[y1:y2, x1:x2] = np.maximum(lift[y1:y2, x1:x2], al[y1 - y0:y2 - y0, x1 - x0:x2 - x0])
    return np.clip(bg + lift[..., None] * np.array([12.5, 15, 20.5]), 0, 255)  # RGB


def _key(path, tag): return os.path.join(OUT, hashlib.md5(f'{path}{os.path.getmtime(path)}{tag}'.encode()).hexdigest()[:14] + '.jpg')


def is_dark(path):
    """Garment about as dark as the navy backdrop it sits on."""
    a = cv2.imread(path).astype(float); h, w = a.shape[:2]
    c = a[int(h * .3):int(h * .7), int(w * .35):int(w * .65)].mean((0, 1)); e = np.concatenate([a[:h // 12].reshape(-1, 3), a[:, :w // 12].reshape(-1, 3)]).mean(0)
    return c.mean() < e.mean() + 30 and c.mean() < 80


def _mask(a0):
    H0, W0 = a0.shape[:2]; k = 360 / W0 if W0 > 400 else 1
    a = cv2.resize(a0, (int(W0 * k), int(H0 * k)), interpolation=cv2.INTER_AREA) if k < 1 else a0
    mm = _mask_small(a)
    if mm is None or k == 1: return mm
    up = cv2.resize(mm.astype(np.float32), (W0, H0), interpolation=cv2.INTER_CUBIC)
    return (cv2.GaussianBlur(up, (0, 0), 1.2) > .5).astype(np.uint8)


def _mask_small(a):
    h, w = a.shape[:2]; best = None
    for r in ((.06, .03, .88, .95), (.08, .04, .84, .94), (.1, .02, .8, .96), (.04, .02, .92, .96)):
        m = np.zeros((h, w), np.uint8); bg = np.zeros((1, 65)); fg = np.zeros((1, 65))
        cv2.grabCut(a, m, (int(w * r[0]), int(h * r[1]), int(w * r[2]), int(h * r[3])), bg, fg, 5, cv2.GC_INIT_WITH_RECT)
        mm = ((m == 1) | (m == 3)).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(mm, 8)
        if n < 2: continue
        k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); mm = (lab == k).astype(np.uint8)
        cs, _ = cv2.findContours(mm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        hull = cv2.contourArea(cv2.convexHull(max(cs, key=cv2.contourArea)))
        sol = mm.sum() / max(hull, 1); frac = mm.sum() / (h * w)
        x, y, bw, bh = cv2.boundingRect(mm)
        rx, ry, rw, rh = int(w * r[0]), int(h * r[1]), int(w * r[2]), int(h * r[3])
        inside = x > rx + 2 and y > ry + 2 and x + bw < rx + rw - 2                    # a spill runs out to the box edge
        ok = 0.72 < sol and 0.10 < frac < 0.75 and inside
        if ok: return mm
        if best is None and 0.72 < sol < 0.97 and 0.15 < frac < 0.75: best = mm
    return best


def lift(path):
    out = _key(path, 'lift5')
    if os.path.exists(out): return out
    a = cv2.imread(path); h, w = a.shape[:2]
    mm = _mask(a)
    if mm is None: return path
    mm = cv2.morphologyEx(mm, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    al = cv2.GaussianBlur(mm.astype(float), (0, 0), 0.9)[..., None]
    wp = wallpaper(w, h, lit=True)[..., ::-1]
    sh = cv2.GaussianBlur(mm.astype(float), (0, 0), w / 55)[..., None]
    sh = np.roll(np.roll(sh, w // 70, 0), w // 140, 1)
    wp = wp * (1 - 0.38 * sh)
    o = a.astype(float) * al + wp * (1 - al)
    cv2.imwrite(out, o.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
    return out


def gaps(path):
    """White slivers left between arm and body on the side views -> the backdrop beside them (17 Dec, circled by Eric)."""
    out = _key(path, 'gaps3')
    if os.path.exists(out): return out
    import light as LT
    a = cv2.imread(path); h, w = a.shape[:2]
    rgb = a.astype(int)
    wht = ((rgb.min(2) > 205) & (rgb.max(2) - rgb.min(2) < 26)).astype(np.uint8)
    wl = LT.wall_like(a)
    n, lab, st, _ = cv2.connectedComponentsWithStats(wht, 8)
    fill = np.zeros((h, w), np.uint8)
    for i in range(1, n):
        x, y, ww, hh, area = st[i]
        if area > 30 and hh > 2.0 * ww: fill[lab == i] = 1                                   # tall thin sliver, not the flag
    if not fill.any(): return path
    fill = cv2.dilate(fill, np.ones((3, 3), np.uint8), iterations=2)
    near = cv2.dilate(fill, np.ones((5, 5), np.uint8), iterations=10).astype(bool) & wl & ~fill.astype(bool)
    col = np.median(a[near], 0) if near.sum() > 30 else np.median(a[wl], 0)
    b = a.copy(); b[fill.astype(bool)] = col
    m = cv2.GaussianBlur(fill.astype(np.float32), (0, 0), 0.8)[..., None]
    cv2.imwrite(out, (b * m + a * (1 - m)).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
    return out


def retouch(path, poly, sample):
    """Rebuild a short stretch of garment edge: fill poly (points as fractions of width, height) with the fabric
    sampled from the box `sample`. Used where a scrap of sleeve print is caught on the edge and bites a notch out of it."""
    out = _key(path, f'ret4{poly}{sample}')
    if os.path.exists(out): return out
    a = cv2.imread(path); h, w = a.shape[:2]
    pts = np.array([[round(x * w), round(y * h)] for x, y in poly], np.int32)
    x0, y0, x1, y1 = int(sample[0] * w), int(sample[1] * h), int(sample[2] * w), int(sample[3] * h)
    col = np.median(a[y0:y1, x0:x1].reshape(-1, 3), 0)
    m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [pts], 1, lineType=cv2.LINE_AA)
    mf = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.7)[..., None]
    cv2.imwrite(out, (col * mf + a * (1 - mf)).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
    return out


def low_contrast(path):
    """Garment colour close to the navy backdrop it sits on (true navy, french navy, black): it will sink into the page in print."""
    a = cv2.imread(path).astype(float); h, w = a.shape[:2]
    c = np.median(a[int(h * .3):int(h * .7), int(w * .35):int(w * .65)].reshape(-1, 3), 0)
    e = np.median(np.concatenate([a[:h // 14].reshape(-1, 3), a[:, :w // 14].reshape(-1, 3), a[:, -w // 14:].reshape(-1, 3)]), 0)
    return float(np.abs(c - e).sum()) < 78


def lit_all(items):
    """If any piece in a group would sink into the backdrop, set the whole group on the lit panel so the row stays even."""
    if not any(low_contrast(i['img']) for i in items): return items
    return [dict(i, img=lift(i['img'])) for i in items]
