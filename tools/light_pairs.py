#!/usr/bin/env python3
"""Light pictures of the tee and cap pairs with exact edges (28 Dec 2026, Eric: "tee cap pair render images are bad").

Cutting a dark cap off the navy ground by its colour left ragged edges. All 56 pairs share seven layouts, so the outline comes from the
palest tee and cap in each layout (tools/data/pair_outlines/, full size) and is used for every colour. pairs.json says which layout a photo
has, and where a faulty original takes its tee, its cap or its size from. Needs: pip install opencv-python-headless numpy pillow
"""
import json, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, 'data', 'pair_outlines')
sys.path.insert(0, os.path.join(HERE, 'light_cut'))
W, H = 2000, 1200
CAP_LEFT = 900                                      # the side-view cap lies right of this, over the tee
_mem = {}


def table():
    if 't' not in _mem: _mem['t'] = json.load(open(os.path.join(D, 'pairs.json')))
    return _mem['t']


def png(name):
    if name not in _mem: _mem[name] = cv2.imread(os.path.join(D, name + '.png'), 0)
    return _mem[name]


def wall(w=W, h=H):
    if (w, h) not in _mem:
        import light
        _mem[w, h] = light.light_wallpaper(w, h).astype(np.float32)
    return _mem[w, h]


def soft(m, s=1.1):
    """An outline of 0/255 as cover 0..1, with an edge about two pixels wide that sits a pixel inside the product."""
    g = cv2.GaussianBlur(m, (0, 0), 2.0).astype(np.float32) / 255      # also smooths single-pixel steps
    return np.clip((g - .62) * 2.6 / s + .5, 0, 1)


def bleed(a, m):
    """Carry the product's own colour out over its edge, so no navy is left in the soft pixels."""
    deep = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    _, lab = cv2.distanceTransformWithLabels(255 - deep, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(deep); n = np.zeros(lab.max() + 1, np.int64); n[lab[ys, xs]] = ys * a.shape[1] + xs
    return a.reshape(-1, 3)[n[lab]].astype(np.float32)


def original(stem, get):
    r = table()[stem]; a = get(stem)
    if 'box' in r:                                  # this original was set too small inside its own frame
        x0, y0, w, h = r['box']; M = np.float32([[W / w, 0, -x0 * W / w], [0, H / h, -y0 * H / h]])
        a = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return a


def make(stem, get):
    """get(stem) gives an original at full size. Returns the light picture, 2000 x 1200."""
    r = table()[stem]; m = png(r['layout']); a = original(stem, get)
    if 'tee' in r: a = original(r['tee'], get).copy()
    if 'cap' in r:
        c = soft(png('cap-side'))[..., None]; b = bleed(original(r['cap'], get), png('cap-side'))
        k = soft(cv2.erode(png('cap-side'), np.ones((9, 9), np.uint8)))[..., None]; src = original(r['cap'], get)
        a = (a * (1 - c) + (src * k + b * (1 - k)) * c).astype(np.uint8)
    return compose(a, opened(m, r['layout']))


def _opening(layout):
    f = os.path.join(HERE, 'data', 'openings', f'{layout}.png')
    if ('h', layout) not in _mem: _mem['h', layout] = cv2.imread(f, 0) if os.path.exists(f) else None
    return _mem['h', layout]


def opened(m, layout):
    """The outline with the see-through openings cut out (the arch above a cap's strap, a backpack handle), so the light ground shows there too
    (29 Dec 2026, Eric: "Cap back hole has dark background"). tools/data/openings/<layout>.png, white where you see through."""
    h = _opening(layout)
    if h is None: return m
    if h.shape != m.shape: h = ((cv2.resize(h, (m.shape[1], m.shape[0]), interpolation=cv2.INTER_CUBIC) > 127) * 255).astype(np.uint8)
    return cv2.bitwise_and(m, cv2.bitwise_not(h))


def patch(im, layout):
    """The light ground in the opening of a picture that is already light (for the few with no navy original)."""
    h = _opening(layout); h = h if h.shape == im.shape[:2] else ((cv2.resize(h, im.shape[1::-1], interpolation=cv2.INTER_CUBIC) > 127) * 255).astype(np.uint8)
    n = compose(im, cv2.bitwise_not(h)); k = (cv2.dilate(h, np.ones((13, 13), np.uint8)) > 0)[..., None]
    return np.where(k, n, im)


def compose(a, m):
    """The product inside outline m (0/255, same size as a), on the light ground with a soft shadow."""
    h, w = m.shape; k = max(w, h) / 2000
    A = soft(m)[..., None]; e = soft(cv2.erode(m, np.ones((9, 9), np.uint8)))[..., None]
    p = a * e + bleed(a, m) * (1 - e)
    s = cv2.resize(m, (w // 4, h // 4), interpolation=cv2.INTER_AREA); T = np.float32([[1, 0, 2 * k], [0, 1, 6 * k]])
    s = cv2.GaussianBlur(cv2.warpAffine(s, T, (w // 4, h // 4), borderMode=cv2.BORDER_REPLICATE), (0, 0), 7 * k); s = cv2.resize(s, (w, h), interpolation=cv2.INTER_CUBIC)[..., None] / 255.
    g = wall(w, h) * (1 - .17 * s * np.array([.85, .95, 1.0], np.float32))
    return np.clip(p * A + g * (1 - A), 0, 255).astype(np.uint8)


def shared():
    """photo name -> number of its outline in tools/data/outlines/ (one per photo layout: the average of every cut-out in that layout)."""
    if 's' not in _mem: _mem['s'] = json.load(open(os.path.join(HERE, 'data', 'outlines', 'photos.json')))
    return _mem['s']


def single(stem, a):
    """One garment or cap, cut with the outline all photos of its layout share."""
    n = shared()[stem]; key = ('o', n)
    if key not in _mem: _mem[key] = cv2.imread(os.path.join(HERE, 'data', 'outlines', f'{n}.png'), 0)
    h, w = a.shape[:2]; m = cv2.resize(_mem[key].astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    m = cv2.GaussianBlur(m, (0, 0), 1.2 * w / _mem[key].shape[1])
    return compose(a, opened(((m > 127) * 255).astype(np.uint8), n))
