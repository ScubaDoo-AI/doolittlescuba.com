#!/usr/bin/env python3
"""Move a product photo from one plain ground (cream, white, grey, navy) to the light one, keeping its real edges (28 Dec 2026, Eric: "All images
on generic backgrounds, not scenes, should match").

The outline of a layout comes from many photos of it. In the band around that outline every pixel is a mix of product and old ground; the old
ground is known, so the share of each is worked out and only the ground is replaced."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2, numpy as np
import light_pairs as P

el = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)


def shadow(m, k):
    """The soft shadow all light photos have."""
    h, w = m.shape; s = cv2.resize(m, (w // 4, h // 4), interpolation=cv2.INTER_AREA); T = np.float32([[1, 0, 2 * k], [0, 1, 6 * k]])
    s = cv2.GaussianBlur(cv2.warpAffine(s, T, (w // 4, h // 4), borderMode=cv2.BORDER_REPLICATE), (0, 0), 7 * k)
    return .17 * cv2.resize(s, (w, h), interpolation=cv2.INTER_CUBIC)[..., None] / 255


def cream(m):
    """The ground of tools/swim_photos.py in light mode, its brown shadow included."""
    import swim_photos as W
    h, w = m.shape; q = cv2.GaussianBlur(cv2.resize(m, (500, 500), interpolation=cv2.INTER_AREA), (0, 0), 7.5)
    s = cv2.warpAffine(cv2.resize(q, (2000, 2000)), np.float32([[1, 0, 12], [0, 1, 24]]), (2000, 2000))[..., None] / 255. * .31
    g = np.array(W.ground('light'))[..., ::-1].astype(np.float32); g = g * (1 - s) + np.array([50, 72, 92], np.float32) * s
    return g if (w, h) == (2000, 2000) else cv2.resize(g, (w, h), interpolation=cv2.INTER_AREA)


def move(a, m, old, r=3):
    """Photo a, outline m (0/255), its old ground (picture or one colour) -> the photo on the light ground."""
    a = a.astype(np.float32); h, w = m.shape; k = max(w, h) / 2000; b = (m > 127).astype(np.uint8); r = max(1, round(r * k)); old = np.broadcast_to(np.asarray(old, np.float32), a.shape)
    core = cv2.erode(b, el(r), borderValue=1); out = 1 - cv2.dilate(b, el(r)); thin = b & (1 - cv2.dilate(core, el(r + 2)))          # thin = strings and hair: no core near by
    F = P.bleed(a, (core | thin) * 255); d = F - old; n = (d * d).sum(2)
    A = np.clip(((a - old) * d).sum(2) / np.maximum(n, 1), 0, 1); S = P.soft(m); A = np.where(n < 900, S, A)                         # product as pale as its ground: trust the outline
    A = np.where(core > 0, 1, np.where(out > 0, 0, A)); A = np.where(thin > 0, np.maximum(A, S), A)[..., None].astype(np.float32)
    F = np.where((core | thin)[..., None] > 0, a, F); g = P.wall(w, h) * (1 - shadow(m, k) * np.array([.85, .95, 1.0], np.float32))
    return np.clip(F * A + g * (1 - A), 0, 255).astype(np.uint8)


D = os.path.join(P.HERE, 'data', 'grounds'); _m = {}


def layer(name, w, h, i=cv2.INTER_CUBIC):
    if name not in _m: _m[name] = cv2.imread(os.path.join(D, name + '.png'), 0)
    a = _m[name]
    if a is None: raise RuntimeError('no outline ' + name)
    return a if a.shape == (h, w) else np.clip(cv2.resize(a, (w, h), interpolation=i), 0, 255)


def white(a, k):
    """A photo on white or pale grey. Its ground (weight in grounds/k.png) is divided out and the light one put under it, soft shadows kept."""
    import json
    h, w = a.shape[:2]; W = layer(k, w, h).astype(np.float32) / 255; p = a.astype(np.float32); c = 255.
    if os.path.exists(os.path.join(D, k + '_c.png')): c = layer(k + '_c', w, h, cv2.INTER_NEAREST).astype(np.float32); c = cv2.GaussianBlur(c, (0, 0), .6)[..., None]
    e = cv2.dilate((W > .5).astype(np.uint8), el(round(26 * w / 1200))) > 0; lo, hi = a.min(2), a.max(2)                         # a photo set a pixel or two off its layout: plain ground beside the outline is ground too
    if k != 'close': W = np.maximum(W, cv2.GaussianBlur((e & (np.abs(lo - (c[..., 0] if isinstance(c, np.ndarray) else c)) <= 3) & (hi - lo <= 2)).astype(np.float32), (0, 0), .6))
    B = P.wall(w, h); o = p * (1 - W[..., None]) + np.minimum(p / c, 1) * B * W[..., None]
    box = json.load(open(os.path.join(D, 'boxes.json'))).get(k)
    if box:                                         # a white panel on navy: the navy frame goes as well
        s = w / 1200; x0, y0, x1, y1 = [round(v * s) for v in box]; q = np.zeros((h, w), np.float32); q[y0 + 3:y1 - 3, x0 + 3:x1 - 3] = 1; q = cv2.GaussianBlur(q, (0, 0), .8)[..., None]; o = o * q + B * (1 - q)
    return np.clip(o, 0, 255).astype(np.uint8)


def make(a, how):
    """how = 'cream:layout', 'white:layout', 'navy:layout' or 'card:d|l'."""
    k, name = how.split(':'); h, w = a.shape[:2]
    if k == 'white': return white(a, name)
    if k == 'card': return card(a, name)
    m = ((layer(name, w, h) > 127) * 255).astype(np.uint8)
    return move(a, m, cream(m)) if k == 'cream' else P.compose(a.copy(), m)


def build(stem, how, get):
    """The light photo for one name in tools/data/light_match.json; get() gives the photo now on the listing."""
    k, name = how.split(':')
    if k == 'file': return cv2.imread(os.path.join(D, 'ready', stem + '.jpg'))                                     # a real scene that had been cut out: the original again
    if k == 'plain':                                                                                              # flat cream, outline shared with tools/data/outlines/
        a = get(); h, w = a.shape[:2]; m = cv2.imread(os.path.join(P.HERE, 'data', 'outlines', name + '.png'), 0); m = ((cv2.resize(m, (w, h), interpolation=cv2.INTER_CUBIC) > 127) * 255).astype(np.uint8)
        return move(a, m, a[3, 3].astype(np.float32))
    return make(get(), how)


def card(a, k):
    """A drawn "make it yours" card: shirts kept, lettering redrawn in navy and red, the rest is the light ground. k = d (dark card), l (cream panel on navy)."""
    h, w = a.shape[:2]; p = a.astype(np.float32); m = ((layer('card' + k, w, h) > 127) * 255).astype(np.uint8)
    old = np.array([49, 27, 15] if k == 'd' else [234, 241, 244], np.float32); top = np.array([240, 244, 244] if k == 'd' else [77, 40, 21], np.float32)
    d = p - old; ink = np.clip(np.abs(d).max(2) / np.abs(top - old).max(), 0, 1); warm = cv2.GaussianBlur((p[..., 2] - p[..., 0]).clip(0), (0, 0), 3); ink[np.abs(d).max(2) < 14] = 0
    zone = np.zeros((h, w), np.float32); zone[round(.075 * h):round(.923 * h), round(.075 * w):round(.925 * w)] = 1
    if k == 'd': zone[:] = 1
    sub = np.zeros((h, w), bool); sub[round((.115 if k == 'd' else .16) * h):round((.16 if k == 'd' else .21) * h)] = True      # the second line is red
    ink = np.where(sub, np.clip(ink * 1.25, 0, 1), ink) * zone * (cv2.dilate(m, el(4)) == 0); ink = ink[..., None]
    col = np.where(sub[..., None], np.array([45, 30, 190], np.float32), np.array([68, 38, 17], np.float32))
    S = P.soft(m)[..., None]; g = P.wall(w, h) * (1 - shadow(m, w / 2000)); f = np.where(cv2.erode(m, el(2))[..., None] > 0, p, P.bleed(a, m))
    return np.clip(f * S + (g * (1 - ink) + col * ink) * (1 - S), 0, 255).astype(np.uint8)
