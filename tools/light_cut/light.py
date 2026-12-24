"""17 Dec, Eric: "Create a light background image for every product".
The shop's pictures are products set on the navy DS wallpaper. to_light() lifts the product off that
backdrop and sets it on a light version of the same wallpaper (near-white, faint DS lattice, soft shadow).

How the product is found:
- key:  every pixel is tested against the wallpaper's own colour range (a thin slab of navies measured from
        the borders of ~150 shop pictures); wallpaper reachable from the picture's edge is background.
- gc:   when the product is itself navy the key eats into it, so a GrabCut outline carries the body of the
        garment and the key only trims its edge.
Edges are cleaned of the old navy (colour pulled from just inside the product) before the new backdrop goes in.
White-studio pictures are multiplied onto the light wallpaper (keeps their own shadows). Photographs are left alone."""
import glob, os, re, hashlib, json
import numpy as np, cv2
from PIL import Image
import fix17 as FX

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.environ.get('LIGHT_WORK', '/tmp/light_work'), 'light'); os.makedirs(OUT, exist_ok=True)
MARK = FX.MARK
N = np.array([-.322, .846, -.423], np.float32)          # normal of the wallpaper's colour plane (RGB)
LOG = os.path.join(OUT, '_log.json')
_log = json.load(open(LOG)) if os.path.exists(LOG) else {}
MODES = os.path.join(OUT, '_modes.json')                 # finished picture -> how it was cut, so a picture taken from the cache is still logged correctly
_modes = json.load(open(MODES)) if os.path.exists(MODES) else {}
BBOXF = os.path.join(OUT, '_bbox.json')                  # finished picture -> the product's box (x0, y0, x1, y1) from its own cut, for the tile crop
_bbox = json.load(open(BBOXF)) if os.path.exists(BBOXF) else {}
USED = {}                                               # source -> finished picture, for this run only (the log above also remembers pictures from earlier editions)
FORCE = {}                                              # basename -> 'key' | 'gc' | 'keep' | 'rect', set after looking at the sheets
VER = 'L31'                                             # L20, 17 Dec: Eric, 'Rerender all images better' -> auto_cut (hue for pieces with no blue cloth, wallpaper difference for the rest)
AUTO_HUE = True


def light_wallpaper(w, h):
    """BGR float. Near-white pool in the middle, cool pale edge, DS lattice a shade darker."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h * .45) / (h / 2)) ** 2) / 1.42
    c0, c1 = np.array([253, 253, 252], np.float32), np.array([240, 232, 224], np.float32)      # BGR
    bg = c0 + (c1 - c0) * np.clip(r, 0, 1)[..., None] ** 1.5
    k = max(w, h) / 2000 if w >= h else w / 2000
    k = w / 2000
    m = Image.open(MARK).convert('RGBA'); mw = max(8, round(150 * k))
    m = m.resize((mw, max(4, round(m.height * mw / m.width))), Image.LANCZOS); al = np.asarray(m)[..., 3] / 255.
    mk = np.zeros((h, w), np.float32)
    for row, yy in enumerate(np.arange(-m.height, h + m.height, 342 * k)):
        for xx in np.arange(-mw - (172.5 * k if row % 2 else 0), w + mw, 345 * k):
            x0, y0 = int(xx), int(yy); x1, y1 = max(x0, 0), max(y0, 0); x2, y2 = min(x0 + mw, w), min(y0 + m.height, h)
            if x2 > x1 and y2 > y1: mk[y1:y2, x1:x2] = np.maximum(mk[y1:y2, x1:x2], al[y1 - y0:y2 - y0, x1 - x0:x2 - x0])
    return bg - mk[..., None] * np.array([7, 10, 12], np.float32)


def wall_like(a):
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(np.int32)
    H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    d = a[..., ::-1].astype(np.float32) @ N
    smax = 207 - 0.24 * np.clip(V - 46, 0, 200)
    return (H >= 104) & (H <= 115) & (S >= 136) & (S <= smax) & (V >= 16) & (V <= 128) & (d > -7.2) & (d < -0.2)


def _flat_wl(a, tol=22):
    """Picture on one flat colour (brand navy, studio white), even when the model runs off the edge:
    -> (map of pixels in that colour, the colour) or None."""
    h, w = a.shape[:2]; b = max(2, w // 50)
    ring = np.concatenate([a[:b].reshape(-1, 3), a[-b:].reshape(-1, 3), a[:, :b].reshape(-1, 3), a[:, -b:].reshape(-1, 3)]).astype(np.int32)
    q = (ring // 16); code = q[:, 0] * 256 + q[:, 1] * 16 + q[:, 2]
    vals, cnt = np.unique(code, return_counts=True); top = vals[np.argmax(cnt)]
    c = np.median(ring[code == top], 0)
    d = np.abs(ring - c).sum(1)
    if (d < tol + 8).mean() < .40: return None
    tol = float(np.clip(np.percentile(d[d < tol + 8], 97) + 4, 9, tol))      # a truly flat backdrop allows a tight match, so near-navy cloth is not taken for it
    return np.abs(a.astype(np.int32) - c).sum(2) < tol, c


def _hullfill(mask):
    pts = cv2.findNonZero(mask.astype(np.uint8))
    if pts is None or len(pts) < 30: return 0.0
    return float(mask.sum()) / max(cv2.contourArea(cv2.convexHull(pts)), 1.0)


def klass(a):
    h, w = a.shape[:2]; b = max(3, w // 40)
    ring = np.concatenate([a[:b].reshape(-1, 3), a[-b:].reshape(-1, 3), a[:, :b].reshape(-1, 3), a[:, -b:].reshape(-1, 3)])
    wl = wall_like(ring.reshape(-1, 1, 3)).mean(); white = (ring.min(1) > 232).mean()
    return 'wall' if wl > .5 else ('white' if white > .85 else 'photo')


def _marks(a, wl):
    """Where the wallpaper's own DS lattice shows: wall-coloured pixels a little brighter than the wall around them."""
    h, w = a.shape[:2]; k = max(15, (w // 12) | 1)
    V = cv2.cvtColor(a, cv2.COLOR_BGR2HSV)[..., 2].astype(np.float32); f = wl.astype(np.float32)
    base = cv2.blur(V * f, (k, k)) / np.maximum(cv2.blur(f, (k, k)), 1e-3)
    return wl & (V - base > 4.5), V


def _key(a, wl0=None):
    h, w = a.shape[:2]
    wl = cv2.medianBlur((wall_like(a) if wl0 is None else wl0).astype(np.uint8) * 255, 3) > 127
    n, lab = cv2.connectedComponents(wl.astype(np.uint8), connectivity=4)
    bl = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); bl = bl[bl > 0]
    bg = np.isin(lab, bl)
    marks, V = _marks(a, wl)
    dbg = marks[bg].mean() if bg.sum() > 500 else 0.0
    # enclosed wallpaper (a gap between arm and body, the inside of a strap loop): as bright as the backdrop beside it;
    # a big enclosed patch must also show the lattice, or it is navy cloth
    if bg.sum() > 200:
        ys, xs = np.nonzero(bg); sel = np.random.RandomState(0).choice(len(ys), min(len(ys), 20000), replace=False)
        X = np.stack([np.ones(len(sel)), xs[sel] / w, ys[sel] / h, (xs[sel] / w) ** 2, (ys[sel] / h) ** 2, xs[sel] * ys[sel] / (w * h)], 1)
        co, *_ = np.linalg.lstsq(X, V[ys[sel], xs[sel]], rcond=None)
        yy, xx = np.mgrid[0:h, 0:w]; Vx = co[0] + co[1] * xx / w + co[2] * yy / h + co[3] * (xx / w) ** 2 + co[4] * (yy / h) ** 2 + co[5] * xx * yy / (w * h)
        pk = wl & ~bg
        m, pl, st, _ = cv2.connectedComponentsWithStats(pk.astype(np.uint8), 4)
        cell = 0.0295 * w * h
        for i in range(1, m):
            ar = st[i, cv2.CC_STAT_AREA]
            if ar < 0.00025 * h * w: continue
            sel = pl == i; v = np.median(V[sel]); ve = np.median(Vx[sel])
            if not (0.5 * ve <= v <= 1.12 * ve + 8): continue
            if ar > 0.5 * cell and marks[sel].mean() < 0.4 * dbg: continue
            bg |= sel
    fg = ~bg
    # the old drop shadow: very dark navy just outside the product, too dark to read as wallpaper. Small dark-blue
    # patches that touch the background go with it; a navy garment's own shade is a large patch and stays.
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(np.int32)
    shd = fg & (hsv[..., 2] < 44) & (hsv[..., 1] >= 70) & (hsv[..., 0] >= 96) & (hsv[..., 0] <= 126)
    if shd.any() and shd.sum() < .025 * max(fg.sum(), 1):          # not when the garment itself is that dark a navy
        m, sl, st, _ = cv2.connectedComponentsWithStats(shd.astype(np.uint8), 8)
        edge = cv2.dilate(bg.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2) > 0
        for i in range(1, m):
            if st[i, cv2.CC_STAT_AREA] < 0.003 * h * w and edge[sl == i].any(): fg[sl == i] = False
    m, fl, st, _ = cv2.connectedComponentsWithStats(fg.astype(np.uint8), 8)
    if m > 2:                                            # drop specks well away from the product
        big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); keep = np.zeros(m, bool); keep[big] = True
        near = cv2.dilate((fl == big).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=max(4, w // 40)).astype(bool)
        for i in range(1, m):
            if st[i, cv2.CC_STAT_AREA] > 0.004 * h * w or (st[i, cv2.CC_STAT_AREA] > 12 and near[fl == i].any()): keep[i] = True
        fg = keep[fl]
    return fg, wl, marks, dbg


def sticker_mask(a):
    """Die-cut sticker on a plain navy card: everything inside its white outline."""
    h, w = a.shape[:2]
    wht = ((a.min(2) > 205) & (a.max(2).astype(int) - a.min(2) < 40)).astype(np.uint8)
    wht = cv2.morphologyEx(wht, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    cs, _ = cv2.findContours(wht, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not cs: return None
    c = max(cs, key=lambda c: cv2.boundingRect(c)[2] * cv2.boundingRect(c)[3])
    m = np.zeros((h, w), np.uint8); cv2.drawContours(m, [c], -1, 1, -1)
    return m


def _gc_seeded(a, fg):
    """GrabCut started from what the key is sure of: its product pixels are product, far outside their hull is wallpaper."""
    H0, W0 = a.shape[:2]; k = 360 / W0 if W0 > 400 else 1.0
    s = cv2.resize(a, (int(W0 * k), int(H0 * k)), interpolation=cv2.INTER_AREA) if k < 1 else a
    f = cv2.resize(fg.astype(np.uint8), (s.shape[1], s.shape[0]), interpolation=cv2.INTER_NEAREST)
    h, w = f.shape
    pts = cv2.findNonZero(f)
    if pts is None or len(pts) < 50: return None
    hull = np.zeros((h, w), np.uint8); cv2.fillConvexPoly(hull, cv2.convexHull(pts), 1)
    far = cv2.dilate(hull, np.ones((3, 3), np.uint8), iterations=max(4, int(w * .05)))
    m = np.full((h, w), cv2.GC_BGD, np.uint8)
    m[far > 0] = cv2.GC_PR_BGD; m[hull > 0] = cv2.GC_PR_FGD; m[cv2.erode(f, np.ones((3, 3), np.uint8)) > 0] = cv2.GC_FGD
    cv2.setRNGSeed(7)                                    # GrabCut seeds its colour models at random: fix the seed so a picture cuts the same way every run
    try: cv2.grabCut(s, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
    except cv2.error: return None
    G = ((m == 1) | (m == 3)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(G, 8)
    keep = [i for i in range(1, n) if (f[lab == i]).any() and st[i, cv2.CC_STAT_AREA] > 0.002 * h * w]
    G = np.isin(lab, keep).astype(np.float32)
    if k < 1: G = cv2.GaussianBlur(cv2.resize(G, (W0, H0), interpolation=cv2.INTER_CUBIC), (0, 0), 1.2)
    return G > .5


RAG = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))


def pair_mask(a, pockets=True, kfg=None):
    """Cut by hue, for pieces with no blue cloth on the navy wallpaper: anything blue with real saturation is backdrop
    or its drop shadow, at any brightness. A bright blue (the dive flag) is never backdrop.
    pockets=True  tee-and-cap pair pictures: a dark blue patch shut in between the two is the shadow pocket, and goes.
    kfg given     one garment ('hue'): a shut-in blue patch goes only where the wallpaper key (kfg = its foreground) also
                  calls most of it backdrop, i.e. a gap between arm and body; a navy print on the cloth stays."""
    h, w = a.shape[:2]
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(np.int32); H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    blue = (H >= 98) & (H <= 127) & (S >= 92) & (V <= 142)      # the wallpaper never gets brighter than this; a flag's blue does, and stays even on a sleeve edge
    nb = (V < 22) & (a[..., 0].astype(np.int32) >= a[..., 2].astype(np.int32) + 3)       # near-black, leaning blue: the heart of a drop shadow
    if kfg is None or nb[kfg.astype(bool)].mean() < .08: blue |= nb                       # ...unless the piece itself is black (a black cap would be nibbled)
    blue = cv2.medianBlur(blue.astype(np.uint8) * 255, 3) > 127
    n, lab = cv2.connectedComponents(blue.astype(np.uint8), connectivity=4)
    bl = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); bl = bl[bl > 0]
    bg = np.isin(lab, bl)
    m, pl, st, _ = cv2.connectedComponentsWithStats((blue & ~bg).astype(np.uint8), 4)
    for i in range(1, m):
        ar = st[i, cv2.CC_STAT_AREA]
        if ar < 0.0002 * h * w: continue
        sel = pl == i
        if kfg is not None:
            if (~kfg[sel]).mean() >= .35: bg |= sel
        elif pockets and np.median(V[sel]) < 105: bg |= sel
    fg = cv2.morphologyEx((~bg).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    m, fl, st, _ = cv2.connectedComponentsWithStats(fg, 8)
    if m > 2: fg = np.isin(fl, [i for i in range(1, m) if st[i, cv2.CC_STAT_AREA] > 0.004 * h * w]).astype(np.uint8)
    return fg


def blue_share(a, fg):
    """How much of what the key calls product is backdrop-blue. Near zero for a piece with no blue cloth."""
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(np.int32); H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    blue = (H >= 98) & (H <= 127) & (S >= 92) & (V <= 142)
    return float((blue & fg.astype(bool)).sum()) / max(int(fg.sum()), 1)


def auto_cut(a, wl0=None, W=None):
    """The cut for a picture on the navy wallpaper when nothing is forced.
    1. A piece with no blue cloth: by hue. Everything blue is backdrop or shadow, so no navy is left under a brim, inside a
       visor or along a sleeve.
    2. A piece with blue in it: by difference from the known wallpaper (wd.py), which separates navy cloth from navy
       wallpaper. The older key/GrabCut cut is kept only as a check: if the two disagree on size by more than a tenth,
       the older one stands."""
    import wd as WD
    h, w = a.shape[:2]
    old, omode = cut(a, None, wl0)                        # wl0 / W: the same two cuts for a picture on one flat navy instead of the wallpaper
    r = max(5, round(w * .025)) | 1
    core = cv2.erode(old, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r)))
    share = blue_share(a, core) if core.sum() > 200 else 1.0
    if share < .06 and w >= 1.5 * h:                     # a tee and a cap set side by side: the shadow pocket between them goes too
        m = pair_mask(a)
        if .05 < m.mean() < .9 and m.sum() > .93 * old.sum(): return m, 'pair'
    if share < .06:
        m = pair_mask(a, kfg=_key(a, wl0)[0])
        V = cv2.cvtColor(a, cv2.COLOR_BGR2HSV)[..., 2]
        lost = (old > 0) & (m == 0) & (V >= 62)           # what the hue cut takes away should be shadow; mid-bright blue is part of the piece (pool water on a towel)
        if .05 < m.mean() < .9 and m.sum() > .8 * old.sum() and lost.sum() < .012 * old.sum(): return m, 'hue'
    m = WD.wd_mask(a, W=W, old=old)
    ratio = float(m.sum()) / max(int(old.sum()), 1)
    if .9 <= ratio <= 1.35 and .03 < m.mean() < .95:      # smaller than the old cut by a tenth: the new one ate cloth the colour of the wallpaper. Larger: the old one had bites out of it.
        if share < .3:                                   # mostly not blue: any dark blue left on its rim is shadow (the dotted line under a brim). Peel it.
            hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(np.int32)
            dark = (hsv[..., 0] >= 98) & (hsv[..., 0] <= 127) & (hsv[..., 1] >= 80) & (hsv[..., 2] < 75)
            bgm = (m == 0).astype(np.uint8); k3 = np.ones((3, 3), np.uint8)
            for _ in range(8):
                peel = (cv2.dilate(bgm, k3) > 0) & (m > 0) & dark
                if not peel.any(): break
                m[peel] = 0; bgm[peel] = 1
            m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
        return m, 'wd'
    # the two cuts disagree on size. A navy piece the older cut chewed into comes out more ragged than the new one: take the cleaner of the two.
    def rag(x):
        A = max(int(x.sum()), 1)
        return (1 - cv2.morphologyEx(x, cv2.MORPH_OPEN, RAG).sum() / A) + (cv2.morphologyEx(x, cv2.MORPH_CLOSE, RAG).sum() / A - 1)
    if ratio > 1.1 and .03 < m.mean() < .95 and rag(m) < .6 * rag(old) and _hullfill(m) >= _hullfill(old): return m, 'wd'
    return old, omode


def trim_flat(path, square=True):
    """A flat piece of art shown inside a margin of its own edge colour (a navy-bordered towel on navy): no cut can find that
    edge, so trim the margin to the art's outermost detail and show the piece as the rectangle it is, laid on a square of the
    light backdrop so a tile shows all of it. -> path of the new picture."""
    a = cv2.imread(path)
    if a is None: return path
    out = os.path.join(OUT, 'trim_' + hashlib.md5(f'{path}{os.path.getmtime(path)}{square}v2'.encode()).hexdigest()[:12] + '.jpg')
    if os.path.exists(out): return out
    bg = np.median(a[:8, :8].reshape(-1, 3), 0); d = np.abs(a.astype(np.int32) - bg).sum(2) > 24
    ys, xs = np.nonzero(d)
    if not len(ys): return path
    pad = max(2, round(a.shape[1] * .012))                # the art's own navy edge beyond its border, a few pixels of it
    y0, y1, x0, x1 = max(0, ys.min() - pad), min(a.shape[0], ys.max() + 1 + pad), max(0, xs.min() - pad), min(a.shape[1], xs.max() + 1 + pad)
    t = a[y0:y1, x0:x1]
    if square:
        h, w = t.shape[:2]; S = round(max(h, w) * 1.09); c = np.zeros((S, S, 3), np.uint8); m = np.zeros((S, S), np.uint8)
        oy, ox = (S - h) // 2, (S - w) // 2; c[oy:oy + h, ox:ox + w] = t; m[oy:oy + h, ox:ox + w] = 1
        al = m.astype(np.float32)[..., None]; wp = light_wallpaper(S, S)
        sd = cv2.GaussianBlur(m.astype(np.float32), (0, 0), max(3, S / 42)); sd = np.roll(np.roll(sd, max(2, S // 60), 0), max(1, S // 120), 1)[..., None]
        wp = wp * (1 - .17 * sd * np.array([.85, .95, 1.0], np.float32))
        t = (c.astype(np.float32) * al + wp * (1 - al)).clip(0, 255).astype(np.uint8)
    cv2.imwrite(out, t, [cv2.IMWRITE_JPEG_QUALITY, 95]); return out


def white_level(a):
    """Studio white of a white-background picture (pure on some mockups, a shade off on others), per channel."""
    b = max(4, a.shape[1] // 40)
    ring = np.concatenate([a[:b].reshape(-1, 3), a[-b:].reshape(-1, 3), a[:, :b].reshape(-1, 3), a[:, -b:].reshape(-1, 3)]).astype(np.float32)
    return np.maximum(np.median(ring, 0), 200.)


def cut(a, force=None, wl0=None):
    """-> (mask uint8 0/1, mode). mode: key | gc | sticker"""
    h, w = a.shape[:2]
    if force == 'box':                                   # a flat towel whose art runs navy to its edge: the towel is a rectangle, so cut the rectangle
        m, _ = auto_cut(a); o, _ = cut(a)
        n, lab, st, _ = cv2.connectedComponentsWithStats(((m > 0) | (o > 0)).astype(np.uint8), 8)
        if n > 1:
            i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); x, y, bw, bh = st[i, :4]
            out = np.zeros((h, w), np.uint8); out[y + 1:y + bh - 1, x + 1:x + bw - 1] = 1; return out, 'box'
    if isinstance(force, str) and force.startswith('tpl:'):      # same mockup template as another picture that cuts cleanly: use that picture's outline
        d = cv2.imread(force[4:])
        if d is not None:
            dm, _ = auto_cut(d)
            return cv2.resize(dm, (w, h), interpolation=cv2.INTER_NEAREST), 'tpl'
    if isinstance(force, str) and force.startswith('pairT:'):
        # 17 Dec, all fourteen site pairs: a tee-and-cap picture laid out like the one named (the tee sits in the same place in every
        # one; the cap shifts a little). A light or coloured cap is cut by hue, as before, and the inside of the shared outline is then
        # filled back in, so navy stitching on the cap is not read as backdrop. A black, navy or blue cap cannot be told from the navy
        # backdrop by hue at all: that picture takes the shared outline whole.
        d = cv2.imread(force[6:]); own = pair_mask(a).astype(np.uint8)
        if d is not None:
            T = cv2.resize(pair_mask(d).astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST)
            r = max(3, round(.012 * w)); Te = cv2.erode(T, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
            hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(np.int32); H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
            capz = np.zeros((h, w), bool); capz[int(.42 * h):, int(.58 * w):] = True; ci = Te.astype(bool) & capz
            wall = (H >= 98) & (H <= 127) & (S >= 92) & (V <= 142)
            if ci.any() and (np.median(V[ci]) < 48 or wall[ci].mean() > .5): return T, 'tpl'
            return (own | Te).astype(np.uint8), 'pair'
        if .05 < own.mean() < .9: return own, 'pair'
    if force in ('pair', 'hue'):                         # 'hue': one garment with no blue cloth, cut by hue; arm gaps by agreement with the wallpaper key
        m = pair_mask(a, kfg=_key(a, wl0)[0]) if force == 'hue' else pair_mask(a)
        if .05 < m.mean() < .9: return m, force
    if force == 'sticker':
        m = sticker_mask(a)
        if m is not None and .03 < m.mean() < .9: return m, 'sticker'
    fg, wl, marks, dbg = _key(a, wl0)
    f = fg.astype(np.uint8); A = max(int(f.sum()), 1)
    # A product that is not navy keys out with a clean edge. A navy one comes out ragged, eaten into by the key.
    ragged = (1 - cv2.morphologyEx(f, cv2.MORPH_OPEN, RAG).sum() / A) + (cv2.morphologyEx(f, cv2.MORPH_CLOSE, RAG).sum() / A - 1)
    if force == 'key' or (force is None and ragged < .016): return f, 'key'
    if force == 'rect':
        G = FX._mask(a); G = G.astype(bool) if G is not None else None
    else:
        G = _gc_seeded(a, fg)
    if G is None: return f, 'key'
    # on a model shot the key is right everywhere but the navy garment (it already clears the gaps between arm and body),
    # so GrabCut only gets a say inside the hull of the ragged patch: the trunks or suit themselves
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV)
    skin = fg & (hsv[..., 0] >= 3) & (hsv[..., 0] <= 16) & (hsv[..., 1] >= 55) & (hsv[..., 1] <= 190) & (hsv[..., 2] >= 95)
    model_shot = skin.mean() > .06
    if force is None:
        rag = (((cv2.morphologyEx(f, cv2.MORPH_CLOSE, RAG) > 0) & ~fg) | (fg & ~(cv2.morphologyEx(f, cv2.MORPH_OPEN, RAG) > 0))).astype(np.uint8)
        cl = cv2.dilate(rag, np.ones((3, 3), np.uint8), iterations=max(3, w // 90))
        n, lab, st, _ = cv2.connectedComponentsWithStats(cl, 8)
        zone = np.zeros((h, w), np.uint8)
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] > 0.01 * h * w:
                pts = cv2.findNonZero(((lab == i) & (rag > 0)).astype(np.uint8))
                if pts is not None and len(pts) > 20: cv2.fillConvexPoly(zone, cv2.convexHull(pts), 1)
        part = model_shot
        if part and zone.any(): G = G & (zone > 0)
        else: part = False
    else: part = False
    Gd = cv2.dilate(G.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=max(3, w // 60)).astype(bool)
    Ge = cv2.erode(G.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=3).astype(bool)
    out = ((G | (fg & Gd)) & ~(~fg & ~Ge)) | (fg if part else False)
    out = cv2.morphologyEx(out.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(out.astype(np.uint8), 8)
    if n > 2:
        big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); out = np.isin(lab, [i for i in range(1, n) if i == big or st[i, cv2.CC_STAT_AREA] > 0.004 * h * w])
    return out.astype(np.uint8), 'gc'


def compose(a, mask, shadow=.17, flat=None):
    """Product (mask) from a onto the light wallpaper, old navy cleaned from the edge."""
    h, w = a.shape[:2]; mask = mask.astype(np.uint8)
    core = cv2.erode(mask, np.ones((3, 3), np.uint8), iterations=2)
    af = a.astype(np.float32)
    if core.sum() > 50:
        dist, lab = cv2.distanceTransformWithLabels(1 - core, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        ys, xs = np.nonzero(core); lut = np.zeros((lab.max() + 1, 3), np.float32); lut[lab[ys, xs]] = af[ys, xs]
        near = lut[lab]
        band = (dist > 0) & (dist <= 4.5)
        wl = wall_like(a)
        # only where the edge pixel is darker/bluer than the product just inside it (i.e. carries the old backdrop)
        tint = band & ((af.sum(2) < near.sum(2) - 12) | wl)
        af[tint] = near[tint]
    al = cv2.GaussianBlur(cv2.erode(mask, np.ones((3, 3), np.uint8), iterations=1).astype(np.float32), (0, 0), 0.8)[..., None]
    wp = light_wallpaper(w, h) if flat is None else np.broadcast_to(np.array(flat[::-1], np.float32), (h, w, 3)).copy()
    if flat is not None: shadow = shadow * .6
    if shadow:
        sd = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), max(3, w / 42))
        dy, dx = max(2, w // 60), max(1, w // 120)          # shifted, not rolled round: a model who runs off the foot of the picture left a grey strip along the top
        sd = cv2.warpAffine(sd, np.float32([[1, 0, dx], [0, 1, dy]]), (w, h), borderMode=cv2.BORDER_REPLICATE)[..., None]
        wp = wp * (1 - shadow * sd * np.array([.85, .95, 1.0], np.float32))
    return (af * al + wp * (1 - al)).clip(0, 255).astype(np.uint8)


MASKS = {}                                              # basename -> PNG of an outline to use instead of the picture's own cut (a shared template outline)

FAMLOG = []
FAMDIR = os.path.join(ROOT, 'tpl')                      # outlines shared by pictures off one mockup template, built by families.py
_fam = None


def fam_ver():
    fs = sorted(glob.glob(os.path.join(FAMDIR, 'fam_*.png')))
    return f'{len(fs)}:{max([os.path.getmtime(f) for f in fs], default=0):.0f}'


def fam_match(mask, mode, a=None):
    """The template outline this cut belongs to, or None. A cut by hue is already clean, so it only takes a template it
    agrees with almost exactly; a navy or black piece's cut is the ragged one, so it takes the template on a looser match."""
    global _fam
    if _fam is None:
        _fam = []
        for f in sorted(glob.glob(os.path.join(FAMDIR, 'fam_*.png'))):
            t = cv2.imread(f, 0)
            if t is not None: _fam.append(((cv2.resize(t, (192, max(8, round(192 * t.shape[0] / t.shape[1]))), interpolation=cv2.INTER_AREA) > 127).astype(np.uint8), t, f))
    if not _fam or mode not in ('hue', 'wd', 'key', 'gc'): return None
    h, w = mask.shape
    s = (cv2.resize(mask, (192, max(8, round(192 * h / w))), interpolation=cv2.INTER_AREA) > 0).astype(np.uint8)
    best, bi = None, 0
    for ts, t, f in _fam:
        if ts.shape != s.shape: continue
        i = float((ts & s).sum()) / max(int((ts | s).sum()), 1)
        if i > bi: best, bi = t, i
    if best is None or bi < (.985 if mode == 'hue' else .955): return None
    tm = (cv2.resize(best, (w, h), interpolation=cv2.INTER_LINEAR) > 127).astype(np.uint8)
    extra = np.zeros((h, w), np.uint8)
    if a is not None:
        # something thin that hangs off the piece (the ring on a golf towel) is not in the outline. Find whatever starts at the
        # outline, reaches well clear of it and is plainly not wallpaper; to_light() lays it over the finished picture.
        import wd as WD
        th, _, n = WD.theta(a)
        T = .07 + 1.0 / np.maximum(n, 6)
        rim = cv2.dilate(tm, np.ones((5, 5), np.uint8))                    # the piece's own soft edge is not an attachment
        weak = ((th > .9 * T) & (n > 40) & (rim == 0)).astype(np.uint8); strong = (th > np.maximum(.2, 2.5 * T)) & (n > 70) & (rim == 0)
        near = cv2.dilate(tm, np.ones((11, 11), np.uint8)); far = cv2.dilate(tm, np.ones((21, 21), np.uint8))
        k, lab, st, _ = cv2.connectedComponentsWithStats(weak, 8)
        for i in range(1, k):
            if st[i, cv2.CC_STAT_AREA] < 40 or st[i, cv2.CC_STAT_AREA] > .01 * h * w: continue
            sel = lab == i
            if strong[sel].any() and (near[sel] > 0).any() and (far[sel] == 0).any(): extra[sel] = 1; FAMLOG.append(int(sel.sum()))
    return tm, extra


def lay_thin(res, a, extra, tm):
    """A thin attachment (extra) from picture a onto the finished light picture res. Each of its pixels is part metal, part
    navy backdrop; the navy share is taken out and the light backdrop let through in its place."""
    import wd as WD
    th, k, n = WD.theta(a)
    W = WD.wall_model(a.shape); af = a.astype(np.float32)
    zone = cv2.dilate(extra, np.ones((5, 5), np.uint8)) & (1 - cv2.dilate(tm, np.ones((3, 3), np.uint8)))
    ring = cv2.dilate(extra, np.ones((25, 25), np.uint8)).astype(bool) & (th < .04) & (tm == 0)
    kb = float(np.median(k[ring])) if ring.sum() > 50 else float(np.median(k[th < .04]))
    B = kb * W
    px = af[extra > 0]; lum = px.sum(1)
    F = np.median(px[lum >= np.percentile(lum, 70)], 0)          # the attachment's own colour: its brighter pixels
    d = F - B; al = ((af - B) * d).sum(2) / np.maximum((d * d).sum(2), 1e-3)
    al = np.clip(al * 1.15, 0, 1) * zone
    al = al[..., None]
    fg = np.clip(B + (af - B) / np.maximum(al, .4), 0, 255)       # the pixel with its navy share removed
    return (fg * al + res.astype(np.float32) * (1 - al)).clip(0, 255).astype(np.uint8)


def premask(path):
    """The automatic cut of a picture on the navy wallpaper or on flat navy: (mask, mode), or (None, class) for a photograph
    or a white studio shot. Kept on disk, so a first pass over a family of pictures and the later render share the work."""
    key = hashlib.md5(f'{path}{os.path.getmtime(path)}{VER}pm'.encode()).hexdigest()[:14]
    f = os.path.join(OUT, 'pm_' + key + '.npz')
    if os.path.exists(f):
        z = np.load(f, allow_pickle=False); m = z['m']; mode = str(z['mode'])
        return (m if m.size > 1 else None), mode
    a = cv2.imread(path)
    if a is None: return None, 'none'
    k = klass(a); fb = _flat_wl(a) if k != 'wall' else None; m = None; mode = k
    if fb is not None:
        wl0, med = fb
        if med.min() <= 225:
            m, mode = auto_cut(a, wl0, np.broadcast_to(med.astype(np.float32), a.shape).copy()); mode = 'flat-' + mode
        else: mode = 'white'
    elif k == 'wall': m, mode = auto_cut(a)
    np.savez_compressed(f, m=(m if m is not None else np.zeros(1, np.uint8)), mode=mode)
    return m, mode


def to_light(path, force=None, flat=None):
    """Light-background version of a catalog picture. Returns its path (the original for photographs).
    flat=(r, g, b): set the product on that flat colour instead of the light wallpaper (small tiles that sit straight on the page)."""
    base = os.path.basename(path); force = force or FORCE.get(base)
    tpl = MASKS.get(base)
    key = hashlib.md5(f'{path}{os.path.getmtime(path)}{VER}{force}{flat}{tpl}{os.path.getmtime(tpl) if tpl else ""}{fam_ver()}'.encode()).hexdigest()[:14]
    out = os.path.join(OUT, key + '.jpg')
    if os.path.exists(out):
        if key in _modes: _log[path] = dict(k=_modes[key][0], mode=_modes[key][1], out=out)
        USED[path] = out; return out
    a = cv2.imread(path)
    if a is None: return path
    # a white studio shot that was moved onto the navy wallpaper for the navy catalog: go back to the studio shot itself
    orig = re.sub(r'_(brand|navy)\.jpg$', '.jpg', path); a_is_path = True
    if force is None and orig != path and os.path.exists(orig):
        o = cv2.imread(orig)
        if o is not None and klass(o) == 'white': a = o; a_is_path = False
    k = klass(a)
    if force == 'keep':
        _log[path] = dict(k=k, mode='keep'); return path
    fb = _flat_wl(a) if k != 'wall' else None
    if fb is not None:
        wl0, med = fb
        if med.min() > 225:                            # studio white: multiply keeps the picture's own soft shadow
            wp = light_wallpaper(a.shape[1], a.shape[0]) if flat is None else np.array(flat[::-1], np.float32)
            res = (a.astype(np.float32) / white_level(a) * wp).clip(0, 255).astype(np.uint8); mode = 'mult'
        else:
            if tpl: mask, mode = (cv2.resize(cv2.imread(tpl, 0), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_NEAREST) > 127).astype(np.uint8), 'tpl'
            elif force is None: mask, mode = premask(path) if a_is_path else auto_cut(a, wl0, np.broadcast_to(med.astype(np.float32), a.shape).copy())
            else: mask, mode = cut(a, force, wl0)
            mode = mode.replace('flat-', '')
            if mode == 'gc' and _hullfill(mask) < .5:          # a navy garment on flat navy that came out in pieces: second try, then leave it be
                m2, _ = cut(a, 'rect', wl0)
                if _hullfill(m2) >= .5 and .05 < m2.mean() < .9: mask = m2
                else:
                    _log[path] = dict(k='flat', mode='fail-keep'); return path
            frac = mask.mean(); mode = 'flat-' + mode
            if frac < .02 or frac > .985:
                _log[path] = dict(k='flat', mode='fail', frac=float(frac)); return path
            res = compose(a, mask, flat=flat); _bbox[key] = _box(mask)
    elif k == 'photo':
        _log[path] = dict(k=k, mode='keep'); return path
    elif k == 'white':
        wp = light_wallpaper(a.shape[1], a.shape[0]) if flat is None else np.array(flat[::-1], np.float32)
        res = (a.astype(np.float32) / white_level(a) * wp).clip(0, 255).astype(np.uint8); mode = 'mult'
    else:
        if tpl: mask, mode = (cv2.resize(cv2.imread(tpl, 0), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_NEAREST) > 127).astype(np.uint8), 'tpl'
        elif force is None: mask, mode = premask(path) if a_is_path else auto_cut(a)
        else: mask, mode = cut(a, force)
        if mode == 'gc' and force is None and _hullfill(mask) < .4:
            m2, _ = cut(a, 'rect')
            if _hullfill(m2) >= .5 and .05 < m2.mean() < .9: mask = m2
        thin = None
        if not tpl and force in (None, 'hue'):
            fm = fam_match(mask, mode, a)
            if fm is not None:
                mask, mode = fm[0], mode + '+fam'
                if fm[1].any(): thin = fm[1]
        frac = mask.mean()
        if frac < .02 or frac > .97:
            _log[path] = dict(k=k, mode='fail', frac=float(frac)); return path
        res = compose(a, mask, flat=flat); _bbox[key] = _box(mask if thin is None else (mask | thin))
        if thin is not None: res = lay_thin(res, a, thin, mask)
    cv2.imwrite(out, res, [cv2.IMWRITE_JPEG_QUALITY, 93])
    _log[path] = dict(k=k, mode=mode, out=out); _modes[key] = [k, mode]; USED[path] = out
    return out


def _box(mask):
    x, y, w, h = cv2.boundingRect(mask.astype(np.uint8)); return [int(x), int(y), int(x + w), int(y + h)]


def bbox_of(out):
    """The product's box in a finished light picture, from the cut that made it (None for pictures that were not cut).
    A threshold guess fails on a model photo: the body runs off the frame, so the frame's edge is not backdrop."""
    return _bbox.get(os.path.basename(out)[:-4])


def save_log():
    json.dump(_log, open(LOG, 'w')); json.dump(_modes, open(MODES, 'w')); json.dump(USED, open(os.path.join(OUT, '_used.json'), 'w')); json.dump(_bbox, open(BBOXF, 'w'))
