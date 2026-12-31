#!/usr/bin/env python3
"""Surface Interval print masters for Printful (Comfort Colors 1717, DTG), dark palette.

Every file is the Printful print area at 1:1: 12 x 16 in = 3600 x 4800 px, 300 dpi, RGBA with binary alpha
(0 / 255), sRGB profile embedded, two inks only — white #FFFFFF and PMS 485 C red #DA291C.

  front  left-chest lockup: the DS mark (white D + red S) centred over the slogan, IM Fell English Italic,
         one sentence per line, punch words red at 125 %. Lockup centred 9.75 in from the file's left edge
         (3.75 in off centre, wearer's left) with its top 2.0 in down — the placement the Off-World chests use.
         Lines never run wider than 3.75 in; a long name shrinks the slogan to fit.
  back   the joke, IM Fell English Roman, about 80 pt, one sentence per paragraph with a blank line between,
         wrapped in an 11 in block centred, top 1.0 in down; shrinks if it would run past 15.5 in.

Bubble Watcher (N01-N18, tools/bubble_watcher.json, Eric 4 / 16 Dec 2026) prints on any of the 16 shirt colours in one of
three preset ink schemes (A navy + red, B white + red, C white + navy; the S of the mark and the punch words take the
accent). Eric, 16 Dec 2026: the chest carries the 4B "Do A Little Scuba" tagline (3 in wide) over the slogan in place of
the DS mark, and the DS mark (2 in tall) moves to the foot of the back, 0.5 in above the bottom of the area.
The tagline art is tools/assets/DS_tagline_4B_flat_navy-red.png (from the 4B vector, at least 1800 px wide).

Text comes from tools/aquatic_designs.json: *word* is red; {N} one name; {A} {B} buddy pair; {H} {W} husband / wife.

Usage
  tools/aquatic_print.py all <out dir>                 # 59 fronts + 59 backs (custom designs with the sample names)
  tools/aquatic_print.py bw <out dir> [A B C] [--proof-tagline]  # Bubble Watcher: 18 designs x schemes, sample names
  tools/aquatic_print.py stock <out dir> [A B C]       # Boat Banter (S01-S20) in the ink schemes for any shirt colour (31 Dec 2026)
  tools/aquatic_print.py order <code> <out dir> --name Sam [--name2 Alex] [--colour aqua]
                                                        # one customer's files, e.g. W03 Sam, B01 Sam Alex, C02 Mike Lisa
Assets (default /home/claude/aquatic/assets, or $AQUATIC_ASSETS): IMFellItalic.ttf, IMFellRoman.ttf (OFL),
DS_mark_transparent.png (the project's navy + red mark; navy is turned white here).
"""
import os, sys, json, re, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageCms
from scipy import ndimage as nd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'aquatic_designs.json'), encoding='utf-8'))
_HERE = os.path.dirname(os.path.abspath(__file__))
A = os.environ.get('AQUATIC_ASSETS') or (os.path.join(_HERE, 'assets') if os.path.isdir(os.path.join(_HERE, 'assets')) else '/home/claude/aquatic/assets')
DPI = 300; W, H = 3600, 4800; SS = 2                      # supersample for clean edges, then threshold
WHITE = (255, 255, 255); RED = (0xDA, 0x29, 0x1C)
IT, RO = os.path.join(A, 'IMFellItalic.ttf'), os.path.join(A, 'IMFellRoman.ttf')
ACC = 1.25                                                # red words at 125 %
FRONT = dict(font=IT, size=0.3646, lh=1.2, gap=0.45, maxw=3.75, cx=9.75, top=2.0, mark_h=1.125, mark_gap=0.0625)
import back_place as BP
BACK = dict(font=RO, size=1.1364, lh=1.25, gap=1.1, maxw=11.0, cx=6.0, top=1.8, bottom=15.55)   # ink top 2 in (back_place.py, 21 Nov 2026; was top 1.0 / bottom 15.5)
_fonts = {}
BW = json.load(open(os.path.join(_HERE, 'bubble_watcher.json'), encoding='utf-8'))
BW_CODES = {d['code'] for d in BW['designs']}
ALL = {d['code']: d for d in D['designs'] + BW['designs']}
NAVY = (0x10, 0x2A, 0x54)


def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def inks(scheme):
    """(main ink, accent) for a Bubble Watcher scheme; None = the dark palette (white + red)."""
    if not scheme: return WHITE, RED
    s = BW['schemes'][scheme]; return hexrgb(s['ink']), hexrgb(s['acc'])


def scheme_of(colour_slug):
    c = next((x for x in BW['colours'] if x['slug'] == colour_slug), None)
    if not c: raise ValueError(f'{colour_slug!r} is not one of the 16 Bubble Watcher shirt colours')
    return c['scheme']


def font(path, px):
    k = (path, int(round(px)))
    if k not in _fonts: _fonts[k] = ImageFont.truetype(path, k[1])
    return _fonts[k]


def fill_names(text, names):
    t = text
    for k, v in names.items(): t = t.replace('{' + k + '}', v)
    return t


STD = {1: 12, 2: 10}      # the length the layout is drawn for (one name / each of two)
CAP = {1: 20, 2: 16}      # the most the page accepts: longer than STD is fitted (smaller, or the line wraps) and flagged
FLOOR = 0.80              # front lettering below 80 % of its size wraps onto two lines instead of shrinking further
MIN_SCALE = 0.60
REF = {1: 'Alexanderson', 2: 'Alexandria'}   # standard-length reference names (12 / 10) for the fit check          # never smaller than this on the front or the back: below it, hold for a hand edit


def clean_name(s, maxlen):
    """Eric, 14 Nov: letters / numbers / inner hyphens and apostrophes, one space at most, @ only as @name, no profanity (tools/name_rules.py)."""
    import name_rules
    s = re.sub(r'\s+', ' ', s.strip())
    if not s: raise SystemExit('empty name')
    why = name_rules.problem(s)
    if why: raise SystemExit(f'name not allowed ({why})')
    s = s.replace("'", '’')                     # printed with the typographic apostrophe
    if len(s) > maxlen: raise SystemExit(f'name "{s}" is {len(s)} characters; the line allows {maxlen}')
    return s


def words(line):
    """A line with *red* marks → list of words, each a list of (text, red) runs."""
    runs, red, cur = [], False, ''
    for ch in line:
        if ch == '*':
            if cur: runs.append((cur, red))
            cur = ''; red = not red
        else: cur += ch
    if cur: runs.append((cur, red))
    out, w = [], []
    for text, r in runs:
        parts = text.split(' ')
        for i, p in enumerate(parts):
            if i > 0:
                if w: out.append(w)
                w = []
            if p: w.append((p, r))
    if w: out.append(w)
    return out


def layout(lines, spec, scale, wrap):
    """Lay the paragraphs out (CSS-like line boxes). Returns [(x_runs, baseline)], block width, block height, at px."""
    base = spec['size'] * DPI * SS * scale; lh = spec['lh']; maxw = spec['maxw'] * DPI * SS
    fb = font(spec['font'], base); sp = fb.getlength(' ')

    def run_px(r): return base * (ACC if r else 1.0)

    def metrics(size):
        a, d = font(spec['font'], size).getmetrics(); hl = (lh * size - (a + d)) / 2
        return a + hl, d + hl

    placed, y, widest = [], 0.0, 0.0
    for pi, para in enumerate(lines):
        ws = words(para)
        wid = [sum(font(spec['font'], run_px(r)).getlength(t) for t, r in w) for w in ws]
        rows, cur, cw = [], [], 0.0
        for w, ww in zip(ws, wid):
            add = ww if not cur else cw + sp + ww
            if cur and wrap and add > maxw: rows.append((cur, cw)); cur, cw = [w], ww
            else: cur.append(w); cw = add
        if cur: rows.append((cur, cw))
        if pi > 0: y += spec['gap'] * base
        for row, rw in rows:
            asc, desc = metrics(base)
            for w in row:
                for t, r in w:
                    a2, d2 = metrics(run_px(r)); asc = max(asc, a2); desc = max(desc, d2)
            baseline = y + asc; x = -rw / 2; runs = []
            for wi, w in enumerate(row):
                if wi: x += sp
                for t, r in w:
                    f = font(spec['font'], run_px(r)); runs.append((x, t, r, f)); x += f.getlength(t)
            placed.append((runs, baseline)); widest = max(widest, rw); y = baseline + desc
    return placed, widest, y


def draw(placed, cx, top, size):
    """Draw laid-out text into white and red masks (supersampled), centred on cx (px at SS) from top."""
    wm = Image.new('L', size, 0); rm = Image.new('L', size, 0)
    dw, dr = ImageDraw.Draw(wm), ImageDraw.Draw(rm)
    for runs, baseline in placed:
        for x, t, r, f in runs:
            (dr if r else dw).text((cx + x, top + baseline), t, font=f, fill=255, anchor='ls')
    return wm, rm


def binarise(mask_ss):
    m = mask_ss.resize((mask_ss.width // SS, mask_ss.height // SS), Image.LANCZOS)
    return np.asarray(m) >= 128


_mark = None


def mark_masks(h_px):
    """White D + red S from the project's navy + red mark, scaled at greyscale to h_px tall, thresholded."""
    global _mark
    if _mark is None:
        im = Image.open(os.path.join(A, 'DS_mark_transparent.png')).convert('RGBA')
        im = im.crop(im.getchannel('A').getbbox()); a = np.asarray(im).astype(int)
        alpha = a[..., 3]; red = (a[..., 0] > a[..., 2] + 40) & (alpha > 0)
        _mark = (Image.fromarray(np.where(red, 0, alpha).astype(np.uint8)), Image.fromarray(np.where(red, alpha, 0).astype(np.uint8)))
    wsrc, rsrc = _mark
    w_px = int(round(wsrc.width * h_px / wsrc.height))
    return (np.asarray(wsrc.resize((w_px, h_px), Image.LANCZOS)) >= 128, np.asarray(rsrc.resize((w_px, h_px), Image.LANCZOS)) >= 128)


def op25(m, floor_in=0.02, passes=2):
    """Stroke pass (as OP-25 on the plates): grow only the strokes thinner than the floor, one pixel a side per pass,
    so hairline serifs and the mark's tentacle tips reach 0.020 in while counters and full-weight stems stay as drawn."""
    from skimage.morphology import skeletonize
    for _ in range(passes):
        dt = nd.distance_transform_edt(m); sk = skeletonize(m)
        thin = sk & (2 * dt < floor_in * DPI)
        if not thin.any(): break
        near = nd.binary_dilation(thin, iterations=int(np.ceil(floor_in * DPI / 2)) + 1)
        m = m | (nd.binary_dilation(m) & near)
    return m


def compose(white, red, ink=WHITE, acc=RED):
    out = np.zeros((H, W, 4), np.uint8)
    out[white] = tuple(ink) + (255,); out[red] = tuple(acc) + (255,)     # the accent wins where they touch
    return Image.fromarray(out, 'RGBA')


SRGB = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()


def save(im, path):
    im.save(path, dpi=(DPI, DPI), icc_profile=SRGB, optimize=True)


HEAD_W = 3.0          # in: width of the tagline over the slogan on a Bubble Watcher front
BW_FRONT, BW_BACK = 'tag', 'mark'   # Eric, 16 Dec 2026: the tagline replaces the DS mark on the chest; the mark moves to the back


def head_img(kind, scheme, proof=False):
    """The chest head for a Bubble Watcher front: the 4B lockup, HEAD_W wide (Eric, 16 Dec 2026: the real tagline, no joke version)."""
    t = tagline(scheme, proof)
    w = int(round(HEAD_W * DPI)); im = t.resize((w, int(round(t.height * w / t.width))), Image.LANCZOS)
    a = np.asarray(im).copy(); a[..., 3] = np.where(a[..., 3] >= 128, 255, 0)
    return Image.fromarray(a, 'RGBA')


def front(text, scheme=None, head='mark', proof=False):
    s = FRONT; lines = text.split('\n'); scale = 1.0
    placed, widest, bh = layout(lines, s, scale, wrap=False)
    lim = s['maxw'] * DPI * SS; wrapped = False; rows0 = len(placed)
    if widest > lim:
        scale = lim / widest * 0.995
        if scale < FLOOR:          # a long name: keep the letters readable, let the line wrap (text reorientation)
            scale = 1.0; wrapped = True; placed, widest, bh = layout(lines, s, scale, wrap=True)
            while widest > lim and scale > MIN_SCALE:
                scale *= 0.97; placed, widest, bh = layout(lines, s, scale, wrap=True)
        else:
            placed, widest, bh = layout(lines, s, scale, wrap=False)
    cx = s['cx'] * DPI; top = s['top'] * DPI
    white = np.zeros((H, W), bool); red = np.zeros((H, W), bool); hi = None
    if head == 'mark':
        mh = int(round(s['mark_h'] * DPI)); mw_, mr_ = mark_masks(mh); hw = mw_.shape[1]
        x0 = int(round(cx - mw_.shape[1] / 2)); y0 = int(round(top))
        white[y0:y0 + mh, x0:x0 + mw_.shape[1]] |= mw_; red[y0:y0 + mh, x0:x0 + mw_.shape[1]] |= mr_
        ty = (top + mh + s['mark_gap'] * DPI) * SS
    elif head == 'tag':
        hi = head_img(head, scheme, proof); hw = hi.width
        ty = (top + hi.height + 0.2 * DPI) * SS
    else:
        hw = 0; ty = top * SS
    wm, rm = draw(placed, cx * SS, ty, (W * SS, H * SS))
    white |= binarise(wm); red |= binarise(rm)
    white, red = op25(white), op25(red)
    im = compose(white, red, *inks(scheme))
    if hi is not None: im.alpha_composite(hi, (int(round(cx - hi.width / 2)), int(round(top))))
    return im, dict(scale=round(scale, 3), width_in=round(max(widest / SS, hw) / DPI, 2),
                                     wrapped=wrapped and len(placed) > rows0, rows=len(placed))


TAG_W, TAG_FOOT, TAG_GAP = 8.0, 15.5, 0.45      # tagline width, its foot, and the clear gap above it (in)
_tag = {}


def tagline(scheme, proof=False):
    """The 4B lockup for a scheme, 8 in wide at 300 dpi: navy parts → main ink, red → accent, white panels stay white."""
    k = (scheme, proof)
    if k in _tag: return _tag[k]
    p = os.path.join(A, 'DS_tagline_4B_flat_navy-red.png')
    if os.path.exists(p): src = Image.open(p).convert('RGBA')
    elif proof: src = Image.open(os.path.join(ROOT, 'custom', 'deck', 'tag-a.webp')).convert('RGBA')   # screen preview, proofs only
    else: raise SystemExit(f'missing {p}: export the Tagline 4B flat navy-red vector to a PNG at least 1800 px wide')
    src = src.crop(src.getchannel('A').getbbox())
    w = int(round(TAG_W * DPI)); h = int(round(src.height * w / src.width))
    a = np.asarray(src.resize((w, h), Image.LANCZOS)).astype(int)
    al = a[..., 3] >= 128; r, g, b = a[..., 0], a[..., 1], a[..., 2]
    red = al & (r > b + 60) & (r > g + 60); white = al & (r > 200) & (g > 200) & (b > 200); navy = al & ~red & ~white
    ink, acc = inks(scheme); out = np.zeros((h, w, 4), np.uint8)
    out[navy] = tuple(ink) + (255,); out[red] = tuple(acc) + (255,); out[white] = (255, 255, 255, 255)
    _tag[k] = Image.fromarray(out, 'RGBA'); return _tag[k]


MARK_BACK_H = 2.0     # in: the DS mark at the foot of a Bubble Watcher back


def foot_img(kind, scheme, proof=False):
    if kind == 'tag': return tagline(scheme, proof)
    mh = int(round(MARK_BACK_H * DPI)); mw_, mr_ = mark_masks(mh); ink, acc = inks(scheme)
    out = np.zeros(mw_.shape + (4,), np.uint8); out[mw_] = tuple(ink) + (255,); out[mr_] = tuple(acc) + (255,)
    return Image.fromarray(out, 'RGBA')


def back(text, scheme=None, tag=False, proof=False):
    """tag: False, or what sits at the foot of the back: 'tag' (the 4B tagline) or 'mark' (the DS mark). True = 'tag'."""
    if tag is True: tag = 'tag'
    s = dict(BACK, bottom=TAG_FOOT - foot_img(tag, scheme, proof).height / DPI - TAG_GAP) if tag else BACK
    lines = text.split('\n'); scale = 1.0
    room = (s['bottom'] - (BP.TOP if tag else s['top'])) * DPI * SS
    placed, widest, bh = layout(lines, s, scale, wrap=True)
    while bh > room and scale > 0.6:
        scale *= 0.97; placed, widest, bh = layout(lines, s, scale, wrap=True)
    wm, rm = draw(placed, s['cx'] * DPI * SS, s['top'] * DPI * SS, (W * SS, H * SS))
    im, _ = BP.normalize(compose(binarise(wm), binarise(rm), *inks(scheme)))   # exact ink top 2.00 in; layout already fits, so a pure move
    if tag:
        t = foot_img(tag, scheme, proof); im.alpha_composite(t, (int(round((W - t.width) / 2)), int(round(TAG_FOOT * DPI)) - t.height))
    return im, dict(scale=round(scale, 3), height_in=round(bh / SS / DPI, 2), rows=len(placed))


def names_for(d, n1=None, n2=None):
    g = d['code'][0]; smp = dict(D['sample'], **BW['sample'])
    if d['names'] == 0: return {}
    if d['names'] == 1: return {'N': clean_name(n1 or smp['N'], CAP[1])}
    if g == 'N': return {'N': clean_name(n1 or smp['N'], CAP[2]), 'D': clean_name(n2 or smp['D'], CAP[2])}   # non-diver, diver
    k1, k2 = ('A', 'B') if g == 'B' else ('H', 'W')
    return {k1: clean_name(n1 or smp[k1], CAP[2]), k2: clean_name(n2 or smp[k2], CAP[2])}


def fit_report(d, names):
    """How a set of names fits this design: what had to change from the standard layout (empty = nothing).
    Used to flag a design edit for approval. Renders front and back once (the same work build() does)."""
    std = STD[1 if d['names'] == 1 else 2]; edits = []
    long = [v for v in names.values() if len(v) > std]
    if long: edits.append(f'{len(long)} name(s) over {std} characters')
    bw = d['code'] in BW_CODES; fa = ('A', BW_FRONT) if bw else (None, 'mark'); ba = ('A', BW_BACK) if bw else (None, False)
    _, fi = front(fill_names(d['front'], names), *fa); _, bi = back(fill_names(d['back'], names), *ba)
    ref = {k: REF[1 if d['names'] == 1 else 2] for k in names}      # the longest name the layout is drawn for
    _, f0 = front(fill_names(d['front'], ref), *fa); _, b0 = back(fill_names(d['back'], ref), *ba)
    if fi['wrapped']: edits.append(f'front line wrapped onto {fi["rows"]} lines (standard: {f0["rows"]})')
    elif fi['scale'] < f0['scale'] - 0.005: edits.append(f'front lettering {round(fi["scale"] * 100)} % (standard {round(f0["scale"] * 100)} %)')
    if bi['rows'] > b0['rows']: edits.append(f'back runs {bi["rows"]} lines (standard: {b0["rows"]})')
    if bi['scale'] < b0['scale'] - 0.005: edits.append(f'back lettering {round(bi["scale"] * 100)} % (standard {round(b0["scale"] * 100)} %)')
    hold = fi['scale'] < MIN_SCALE + 0.001 or bi['scale'] < MIN_SCALE + 0.001
    return dict(edits=edits, hold=hold, front=fi, back=bi)


def build(d, out, names, tag='', scheme=None, proof=False, fhead=None, bfoot=None):
    os.makedirs(out, exist_ok=True)
    bw = d['code'] in BW_CODES
    if bw and scheme not in ('A', 'B', 'C'): raise SystemExit(f'{d["code"]}: Bubble Watcher needs an ink scheme (A, B or C)')
    fh = (fhead or BW_FRONT) if bw else 'mark'; bf = (bfoot or BW_BACK) if bw else False
    f, fi = front(fill_names(d['front'], names), scheme, fh, proof); b, bi = back(fill_names(d['back'], names), scheme, bf, proof)
    stem = f'AC-{d["code"]}' + (f'_{scheme}' if scheme else '') + tag
    save(f, f'{out}/{stem}_front.png'); save(b, f'{out}/{stem}_back.png')
    return dict(code=d['code'], slug=d['slug'], names=names, scheme=scheme, front=fi, back=bi, stem=f'{out}/{stem}')


if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    if sys.argv[1] == 'all':
        out = sys.argv[2]; rep = []
        for d in D['designs']:
            r = build(d, out, names_for(d)); rep.append(r); print(r['code'], r['front'], r['back'], flush=True)
        json.dump(rep, open(f'{out}/build_report.json', 'w'), indent=1, ensure_ascii=False)
    elif sys.argv[1] == 'bw':
        out = sys.argv[2]; sch = [x for x in sys.argv[3:] if x in ('A', 'B', 'C')] or ['A', 'B', 'C']; rep = []
        for d in BW['designs']:
            for k in sch:
                r = build(d, out, names_for(d), scheme=k, proof='--proof-tagline' in sys.argv); rep.append(r)
                print(d['code'], k, r['front'], r['back'], flush=True)
        json.dump(rep, open(f'{out}/build_report.json', 'w'), indent=1, ensure_ascii=False)
    elif sys.argv[1] == 'stock':
        for d in D['designs']:
            if d['names']: continue
            for k in [x for x in sys.argv[3:] if x in ('A', 'B', 'C')] or ['A', 'C']:
                r = build(d, sys.argv[2], {}, scheme=k); print(d['code'], k, r['front'], r['back'], flush=True)
    elif sys.argv[1] == 'order':
        code, out = sys.argv[2].upper(), sys.argv[3]
        d = ALL[code]
        a = sys.argv[4:]
        n1 = a[a.index('--name') + 1] if '--name' in a else None
        n2 = a[a.index('--name2') + 1] if '--name2' in a else None
        if d['names'] and not n1: sys.exit('this design needs --name' + (' and --name2' if d['names'] == 2 else ''))
        if d['names'] == 2 and not n2: sys.exit('this design needs --name2')
        nm = names_for(d, n1, n2)
        tag = '_' + '-'.join(re.sub(r'[^A-Za-z0-9]+', '', v) for v in nm.values()) if nm else ''
        col = a[a.index('--colour') + 1] if '--colour' in a else None
        print(build(d, out, nm, tag, scheme_of(col) if col else None))
