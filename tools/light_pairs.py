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


def wall():
    if 'w' not in _mem:
        import light
        _mem['w'] = light.light_wallpaper(W, H).astype(np.float32)
    return _mem['w']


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
    A = soft(m)[..., None]; e = soft(cv2.erode(m, np.ones((9, 9), np.uint8)))[..., None]
    p = a * e + bleed(a, m) * (1 - e)
    s = cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA); T = np.float32([[1, 0, 2], [0, 1, 6]])
    s = cv2.GaussianBlur(cv2.warpAffine(s, T, (W // 4, H // 4)), (0, 0), 7); s = cv2.resize(s, (W, H), interpolation=cv2.INTER_CUBIC)[..., None] / 255.
    g = wall() * (1 - .17 * s * np.array([.85, .95, 1.0], np.float32))
    return np.clip(p * A + g * (1 - A), 0, 255).astype(np.uint8)
