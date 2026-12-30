#!/usr/bin/env python3
"""Full-size light versions of the shop's navy product photos (28 Dec 2026, Eric: "Swap them all").

The website already has an 800 px light copy of each photo (img/light/cdn/, many repaired by hand). make() takes the cut-out from that copy,
cleans its edge, and sets the full-size original on the light ground, so the shop loses no detail. tools/light_swap.py puts them on the listings.
Needs: pip install opencv-python-headless numpy
"""
import os, urllib.request
import cv2, numpy as np
cv2.setNumThreads(1)
CDN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'img', 'light', 'cdn')
FLAT = {'woven-pillow', 'woven-set', 'sticker', 'sticker-pack', 'hand-towel'}      # straight-edged things: the outline is made convex
WHITE = {'white-edge'}                                                              # a white sheet or white-edged sticker: cut along the white
LACE = {'coverup'}                                                                  # fine edges: kept as they are


def fetch(url):
    b = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
    return cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR)


def copy(stem): return cv2.imread(os.path.join(CDN, stem + '.webp'))


def outline(ns, d, typ):
    """Product outline at 800 px: 255 on the product. ns the navy photo, d light minus navy."""
    if typ in WHITE:
        w = cv2.morphologyEx((ns.min(2) > 170).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        q = max(cv2.findContours(w, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
        return cv2.fillConvexPoly(np.zeros(w.shape, np.uint8), cv2.convexHull(q), 255)
    k = np.clip(d.mean(2) / np.percentile(d.mean(2), 97), 0, 1)
    m = ((k < .5) * 255).astype(np.uint8)
    c, lab, st, _ = cv2.connectedComponentsWithStats(((ns.max(2) > 105) & (m == 0)).astype(np.uint8), connectivity=8)
    for i in range(1, c):                                    # clearly not the navy ground, so part of the product
        if st[i, 4] >= 30: m[lab == i] = 255
    if typ in LACE: return m
    if typ in FLAT:
        h = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); out = np.zeros_like(h)
        for q in cv2.findContours(h, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
            if cv2.contourArea(q) > 400: cv2.fillConvexPoly(out, cv2.convexHull(q), 255)
        if (out > 0).sum() < 1.06 * max((m > 0).sum(), 1): return out
    o = m; m = cv2.medianBlur(o, 9)
    for v in (0, 255):                                       # long thin parts are real (a gap by a sleeve, a cord): put them back
        c, lab, st, _ = cv2.connectedComponentsWithStats(((o == v) & (m != v)).astype(np.uint8), connectivity=8)
        for i in range(1, c):
            if max(st[i, 2], st[i, 3]) >= 22: m[lab == i] = v
    g = ns.max(2); f = ((m > 0) & (o > 0)).astype(np.float32)
    q = cv2.boxFilter(g * f, -1, (15, 15)) / np.maximum(cv2.boxFilter(f, -1, (15, 15)), 1e-3)
    m[(m > 0) & (o == 0) & (ns[..., 0] > ns[..., 2] + 12) & (ns[..., 2] < 60) & (q > 95) & (g < 100)] = 0   # navy left beside a light product
    return m


def make(n, l, typ):
    """n the full-size navy photo, l its 800 px light copy. Returns the full-size light photo, or None if the two don't match."""
    H, W = n.shape[:2]; h, w = l.shape[:2]; s = W / w
    if abs(H / W - h / w) > .01: return None
    ns = cv2.resize(n, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32); d = l.astype(np.float32) - ns
    m = outline(ns, d, typ); half = (w // 2, h // 2)
    bg = cv2.inpaint(cv2.resize(l, half, interpolation=cv2.INTER_AREA), cv2.dilate(cv2.resize(m, half, interpolation=cv2.INTER_NEAREST), np.ones((5, 5), np.uint8)), 3, cv2.INPAINT_TELEA)
    bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_CUBIC); lu = cv2.resize(l, (W, H), interpolation=cv2.INTER_CUBIC)
    a = cv2.GaussianBlur(cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), 1.6 * s).astype(np.float32) / 255
    A = np.clip((a - .5) * 2.2 * s + .5, 0, 1)[..., None]    # a clean edge, about a pixel soft
    far = cv2.resize(cv2.dilate(m, np.ones((13, 13), np.uint8)), (W, H), interpolation=cv2.INTER_LINEAR)[..., None] / 255.
    return np.clip(n * A + (bg * far + lu * (1 - far)) * (1 - A), 0, 255).astype(np.uint8)
