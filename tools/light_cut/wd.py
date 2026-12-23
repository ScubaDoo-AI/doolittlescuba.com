"""Cut a product off the navy DS wallpaper by what the wallpaper is, not by what colour the product is.

The wallpaper is known (fix17.wallpaper: a navy vignette with a faint DS lattice). Wherever a picture shows it, lit or in
the product's drop shadow, a pixel is the wallpaper's colour times some brightness. So each pixel is compared with the
wallpaper's colour at that spot, ignoring brightness: theta = how far its colour points away from the wallpaper's.
Wallpaper and its shadows give about 0.02; cloth gives 0.14 and up, navy cloth included, because no product's navy is
exactly the wallpaper's. Shading on the garment does not change theta, so a tee's dark side is cut as cleanly as its lit side."""
import numpy as np, cv2
import fix17 as FX

_W = {}
DEEP_OFF = True
E3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)); E5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))


def wall_model(shape):
    h, w = shape[:2]
    if (h, w) not in _W:
        big = 2000; Wb = FX.wallpaper(big, max(8, round(h * big / w)))[..., ::-1].astype(np.float32)
        _W[(h, w)] = cv2.resize(Wb, (w, h), interpolation=cv2.INTER_AREA)
    return _W[(h, w)]


def theta(a, W=None, sigma=1.2):
    """-> (theta, k, brightness). W: the backdrop's colour per pixel (the wallpaper model, or one flat colour)."""
    W = wall_model(a.shape) if W is None else W
    s = cv2.GaussianBlur(a.astype(np.float32), (0, 0), sigma)
    k = (s * W).sum(2) / np.maximum((W * W).sum(2), 1e-3)
    n = np.linalg.norm(s, axis=2)
    return np.linalg.norm(s - k[..., None] * W, axis=2) / np.maximum(n, 6), k, n


def wd_mask(a, W=None, t0=.070, old=None, info=None):
    """-> product mask (uint8 0/1).
    old: the wallpaper key's own cut of the same picture (0/1). It decides enclosed patches: a shut-in patch is opened only
    where that cut also calls it backdrop, so a gap between arm and body clears and navy print inside a garment stays."""
    h, w = a.shape[:2]; A = h * w
    th, k, n = theta(a, W)
    T = t0 + 1.0 / np.maximum(n, 6)                      # darker pixels are noisier, so they need to differ by more
    strong = th > T * 1.25
    weak = th > T * .70
    deep = (n < 26) & (a[..., 0].astype(np.int32) >= a[..., 2].astype(np.int32) + 3) & (th < .3)      # the heart of a drop shadow: near-black, leaning blue
    if DEEP_OFF and old is not None and deep[old > 0].mean() > .03: deep[:] = False      # ...unless the piece itself is that dark a navy (a navy cap's shaded side)
    strong &= ~deep; weak &= ~deep
    # product = weak pixels connected to strong ones (the dark side of a garment sits just above the wallpaper's level)
    m, lab = cv2.connectedComponents(weak.astype(np.uint8), connectivity=8)
    keep = np.zeros(m, bool); keep[np.unique(lab[strong])] = True; keep[0] = False
    fg = keep[lab].astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, E5)                           # lattice strokes are thin: they go
    m0, fl0, st0, _ = cv2.connectedComponentsWithStats(fg, 8)
    if m0 > 2: fg = np.isin(fl0, [i for i in range(1, m0) if st0[i, cv2.CC_STAT_AREA] > 0.004 * A]).astype(np.uint8)
    # a bite out of a dark edge: a narrow notch whose pixels are not plainly wallpaper. A real gap is plainly wallpaper and stays open.
    r = max(7, round(w / 34)) | 1
    closed = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r)))
    fg = fg | (closed & (th > .042).astype(np.uint8))
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, E5)
    # background = whatever outside the product reaches the picture's edge
    n2, lab2 = cv2.connectedComponents((1 - fg).astype(np.uint8), connectivity=4)
    bl = np.unique(np.concatenate([lab2[0], lab2[-1], lab2[:, 0], lab2[:, -1]])); bl = bl[bl > 0]
    bg = np.isin(lab2, bl)
    kb = float(np.median(k[bg])) if bg.sum() > 100 else .85
    m3, pl, st, _ = cv2.connectedComponentsWithStats(((fg == 0) & ~bg).astype(np.uint8), 4)
    for i in range(1, m3):                               # enclosed patches
        if st[i, cv2.CC_STAT_AREA] < 0.0004 * A: continue
        sel = pl == i
        if np.median(th[sel]) < .05 and old is not None and (old[sel] == 0).mean() >= .6: bg |= sel
    fg = (~bg).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, E5)
    m4, fl, st, _ = cv2.connectedComponentsWithStats(fg, 8)
    if m4 > 2:
        big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        fg = np.isin(fl, [i for i in range(1, m4) if i == big or st[i, cv2.CC_STAT_AREA] > 0.004 * A]).astype(np.uint8)
    if info is not None: info.update(kb=kb, frac=float(fg.mean()), bgp99=float(np.percentile(th[bg], 99)) if bg.any() else 0)
    return fg
