"""Listing images for the PrintKK swim trio (ruffle one-piece 19CGMB, long sleeve two piece WJMRN, coverup VCKPQ1).

Eric, 10 Dec 2026: "Add all models that have no face showing". PrintKK's mockups are used with every model view cut
just under the chin, and the white studio background moved to brand navy (store image rule). A view's photo is the
same for every design (only the print changes), so one background matte per view serves all designs: the mattes are
tools/data/kk_swim_matte/<product>_<view>.png, made by matte() from five designs each (11 Dec 2026). check() tells a
wrong view (PrintKK returning its mockups in another order) from the right one."""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
NAVY = np.array([16, 42, 84], np.float32)
# product -> view index -> (name, top crop as a fraction of the height, or None to drop, navy?)
VIEWS = {
 '19CGMB': {0: ('model-front', .26), 1: ('flat-front', 0), 2: ('flat-front-2', 0), 3: ('flat-back', 0), 4: ('model-back', .08),
            5: ('model-side', .18), 6: ('beach', .22), 7: None, 8: None},
 'WJMRN': {0: ('model-front', .095), 1: ('model-front-2', .095), 2: ('model-front-3', .09), 3: ('model-back', .045)},
 'VCKPQ1': {0: ('model-front', .055), 1: ('model-front-2', .06), 2: ('model-front-3', .055), 3: ('model-back', .04), 4: None},
 '35SGJT': {0: ('model-front', 0), 1: None, 2: ('flat-front', 0), 3: ('flat-back', 0), 4: None},   # soft_matte + cut
}

def matte(paths, thr=247, grow=3, min_hole=80, near=6):
    """Background = near-white in every sample; kept if it touches the border, is a sizeable enclosed gap, or is a
    speck within a few pixels of either (JPEG noise along an edge)."""
    white = None
    for p in paths:
        a = np.asarray(Image.open(p).convert('RGB')).min(axis=2) >= thr
        white = a if white is None else white & a
    lab, n = ndi.label(white)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    sizes = ndi.sum(white, lab, range(1, n + 1))
    keep = np.zeros(n + 1, bool)
    for i in range(1, n + 1): keep[i] = (i in edge) or sizes[i - 1] >= min_hole
    m = keep[lab]
    m |= white & ndi.binary_dilation(m, iterations=near)
    m = ndi.binary_dilation(m, iterations=grow)
    return Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))

def on_navy(im, m):
    a = np.asarray(im.convert('RGB'), np.float32); k = np.asarray(m, np.float32)[..., None] / 255
    return Image.fromarray(np.clip(a * (1 - k) + a * NAVY / 255 * k, 0, 255).astype(np.uint8))

def check(im, m, thr=240):
    """Share of the matte's solid background that is near-white in this image (wrong view -> low)."""
    a = np.asarray(im.convert('RGB')).min(axis=2); k = np.asarray(m) > 250
    return float((a[k] >= thr).mean())

def crop_sq(im, top):
    """Cut the top fraction (down to just under the chin) and keep a centred square of what is left."""
    W, H = im.size; y0 = round(H * top); s = H - y0; x0 = (W - s) // 2
    return im.crop((x0, y0, x0 + s, H))

def soft_matte(paths, core=238, pocket=6, band=4):   # pocket=600 for view 3: the lining has near-white specks
    """A cleaner matte for a view with many designs (made for the swim dress 35SGJT, 22 Dec 2026, from all 41 sets).
    The median over the designs shows how much white studio is in each pixel whatever the print and the JPEG noise, so
    the edge gets its true share of background instead of a thresholded one, and small pockets are found too. A light
    patch is background only if it reaches near-white on average (the dress lining is light grey). Use with cut()."""
    st = np.stack([np.asarray(Image.open(p).convert('RGB')).min(axis=2) for p in paths])
    p = np.percentile(st, 30, axis=0).astype(np.float32); del st
    lab, n = ndi.label(p >= core); ids = range(1, n + 1)
    ok = (ndi.sum(p >= core, lab, ids) >= pocket) & (ndi.maximum(p, lab, ids) >= 251) & (ndi.mean(p, lab, ids) >= 245)
    bg = np.concatenate([[False], ok])[lab]
    fg, n = ndi.label(~bg, np.ones((3, 3)))                         # specks of JPEG noise left in the background
    bg |= np.concatenate([[False], ndi.sum(~bg, fg, range(1, n + 1)) < 150])[fg]
    near = ndi.binary_dilation(bg, np.ones((3, 3)), iterations=band)
    base = ndi.gaussian_filter(ndi.minimum_filter(p, size=2 * band + 3), 1)
    k = np.clip((p - base) / np.maximum(240 - base, 25), 0, 1)
    k = np.where(bg, 1, np.where(near, k, 0))
    return Image.fromarray((k * 255).round().astype(np.uint8))

def cut(im, m):
    """on_navy for a soft_matte: take the white share out of each edge pixel and put navy in its place."""
    a = np.asarray(im.convert('RGB'), np.float32); k = np.asarray(m, np.float32)[..., None] / 255
    return Image.fromarray(np.where(k > .97, NAVY, np.clip(a - 255 * k, 0, 255) + NAVY * k).clip(0, 255).astype(np.uint8))
