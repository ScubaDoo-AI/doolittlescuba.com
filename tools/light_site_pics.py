#!/usr/bin/env python3
"""Light copies of the website's own pictures that stood on plain white or navy (28 Dec 2026, Eric: "All images on generic backgrounds, not
scenes, should match"): luggage cover art, hand towels, design drawings on white and four headers. Pictures that fill their frame (towel art,
drawings on a shirt colour, blankets) and real scenes stay. Then run tools/light_site.py, last.

  light_site_pics.py [lc|towels|white]      Needs: pip install opencv-python-headless numpy pillow"""
import glob, json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2, numpy as np
import light_ground as L, light_pairs as P
ROOT = os.path.dirname(P.HERE); MAP = os.path.join(P.HERE, 'data', 'light_images.json'); new = {}
rd = lambda p: cv2.imread(os.path.join(ROOT, p), 1)


def save(p, a):
    o = p.replace('img/', 'img/light/', 1); f = os.path.join(ROOT, o); os.makedirs(os.path.dirname(f), exist_ok=True)
    cv2.imwrite(f, a, [cv2.IMWRITE_WEBP_QUALITY, 84]); new['/' + o] = '/' + p


def on_white(a, tol=6):
    """White joined to the edge of the picture goes light; white inside a product stays."""
    h, w = a.shape[:2]; q = (a.min(2) >= 255 - tol).astype(np.uint8); q = cv2.copyMakeBorder(q, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=1)
    _, l = cv2.connectedComponents(q, connectivity=4); g = (l == l[0, 0])[1:-1, 1:-1].astype(np.uint8)
    W = cv2.GaussianBlur(cv2.dilate(g, L.el(1)).astype(np.float32), (0, 0), .6)[..., None]
    return np.clip(a * (1 - W) + a / 255. * P.wall(w, h) * W, 0, 255).astype(np.uint8)


def art(a):
    """A black drawing on white: the paper goes light everywhere."""
    h, w = a.shape[:2]; return np.clip(a / 255. * P.wall(w, h), 0, 255).astype(np.uint8)


def lc():
    for f in sorted(glob.glob(os.path.join(ROOT, 'img/lc/*-front-back*.webp'))):
        p = os.path.relpath(f, ROOT); save(p, L.make(rd(p), 'navy:lcfb'))
    for p in ('img/lc/ds-lc-01-cover.webp', 'img/lc/ds-lc-01-cover-t.webp'): save(p, on_white(rd(p)))


def towels():
    shop = json.load(open(os.path.join(P.HERE, 'data', 'hand_towel_photos.json')))           # page name -> the shop's light photo
    for s, u in shop.items():
        b = cv2.imdecode(np.frombuffer(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read(), np.uint8), 1)
        big, t = rd(f'img/towels/{s}.webp'), rd(f'img/towels/{s}-t.webp'); n = big.shape[0]; b = cv2.resize(b, (n, n), interpolation=cv2.INTER_AREA)
        save(f'img/towels/{s}.webp', b); best = (-1,); g = cv2.cvtColor(big, 6); tg = cv2.cvtColor(t, 6); H, W = t.shape[:2]
        for k in np.arange(.5, 1.21, .01):                                                # where the small picture was cut from the big one
            q = cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
            if q.shape[0] < H or q.shape[1] < W: continue
            r = cv2.minMaxLoc(cv2.matchTemplate(q, tg, cv2.TM_CCOEFF_NORMED)); best = max(best, (r[1], k, *r[3]))
        v, k, x, y = best; print(s, round(v, 3), round(k, 2), x, y); save(f'img/towels/{s}-t.webp', cv2.resize(b, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)[y:y + H, x:x + W])


def white():
    a = rd('img/towels/hero-trio.webp'); o = on_white(np.where((np.abs(a.astype(int) - a[3, 3]).max(2) < 26)[..., None] & frame(a), 255, a).astype(np.uint8), 10); save('img/towels/hero-trio.webp', o)
    save('img/rash-guards/hero.webp', on_white(rd('img/rash-guards/hero.webp'))); save('img/packs/hero-trio.webp', on_white(rd('img/packs/hero-trio.webp')))
    for f in sorted(glob.glob(os.path.join(ROOT, 'img/designs/*.webp')) + glob.glob(os.path.join(ROOT, 'img/lines/*.webp'))):
        p = os.path.relpath(f, ROOT); a = rd(p); c = np.concatenate([a[:9, :9], a[:9, -9:], a[-9:, :9], a[-9:, -9:]]).reshape(-1, 3)
        if np.median(c, 0).min() >= 250 and (np.median(a[:9], (0, 1)).min() >= 250) and np.median(a[:, :9], (0, 1)).min() >= 250: save(p, art(a))


def frame(a):
    """The navy frame around the three white cards."""
    h, w = a.shape[:2]; m = np.ones((h, w), bool); q = cv2.morphologyEx((a.min(2) > 240).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); c, _ = cv2.findContours(q, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for x in c:
        if cv2.contourArea(x) > .05 * h * w: X, Y, W, H = cv2.boundingRect(x); m[Y + 2:Y + H - 2, X + 2:X + W - 2] = False
    return m[..., None]


if __name__ == '__main__':
    for k in sys.argv[1:] or ('lc', 'towels', 'white'): globals()[k]()
    d = json.load(open(MAP)); d.update(new); json.dump(d, open(MAP, 'w'), indent=0); print(len(new), 'light pictures')
