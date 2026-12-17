#!/usr/bin/env python3
"""Certified-ish catalog pages (17 Dec 2026), navy and light themes, matching the 2027 merchandise catalog layout:
titles, prices, colour and description centred under each tee; tee tiles 5:6 cropped tight to the garment; 3 across;
dark garments set on a lighter-centred DS wallpaper; light theme = #F3F5F8 pages, navy ink, red prices, photo panels navy.

Each design is pictured on its own lead colour (tools/certifiedish_any.json in the site repo), so the line reads varied;
the last tile is the 16-colour card: any design can be ordered on any of them.

  python3 tools/ci_any_catalog_pages.py <repo> <raw mockups dir> <out dir>   (out dir holds desc.json = ci-any/catalog-desc.json; fonts/ beside the script: @fontsource woff2)
"""
import os, sys, json, re, html as H, subprocess
from PIL import Image, ImageDraw, ImageFilter
REPO, RAW, OUT = sys.argv[1:4]
sys.path.insert(0, os.path.join(REPO, 'tools'))
import dark_bg as DB
ANY = json.load(open(os.path.join(REPO, 'tools', 'certifiedish_any.json'), encoding='utf-8'))
COL = {c['slug']: c for c in ANY['colours']}
DESC = json.load(open(os.path.join(OUT, 'desc.json'), encoding='utf-8'))   # code -> one or two sentences (from the shop copy)
HERE = os.path.dirname(os.path.abspath(__file__)); FONTS = os.path.join(HERE, 'fonts')
os.makedirs(os.path.join(OUT, 'tiles'), exist_ok=True)
e = H.escape
DARK = {'black', 'true-navy', 'graphite', 'red'}


def light_wallpaper(w, h):
    """The light catalog's backdrop (claude/catalog_1217_light_backgrounds.py): near-white pool in the middle, cool pale
    edge, the DS lattice a shade darker. RGB uint8."""
    import numpy as np
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h * .45) / (h / 2)) ** 2) / 1.42
    c0, c1 = np.array([252, 253, 253], np.float32), np.array([224, 232, 240], np.float32)      # RGB
    bg = c0 + (c1 - c0) * np.clip(r, 0, 1)[..., None] ** 1.5
    k = w / 2000
    m = Image.open(os.path.join(REPO, 'tools', 'dark_bg_mark.png')).convert('RGBA'); mw = max(8, round(150 * k))
    m = m.resize((mw, max(4, round(m.height * mw / m.width))), Image.LANCZOS); al = np.asarray(m)[..., 3] / 255.
    mk = np.zeros((h, w), np.float32)
    for row, yy in enumerate(np.arange(-m.height, h + m.height, 342 * k)):
        for xx in np.arange(-mw - (172.5 * k if row % 2 else 0), w + mw, 345 * k):
            x0, y0 = int(xx), int(yy); x1, y1 = max(x0, 0), max(y0, 0); x2, y2 = min(x0 + mw, w), min(y0 + m.height, h)
            if x2 > x1 and y2 > y1: mk[y1:y2, x1:x2] = np.maximum(mk[y1:y2, x1:x2], al[y1 - y0:y2 - y0, x1 - x0:x2 - x0])
    return (bg - mk[..., None] * np.array([12, 10, 7], np.float32)).clip(0, 255).astype(np.uint8)


def on_light(crop):
    """Transparent garment -> light wallpaper with a soft cool shadow (as the light catalog's other pictures)."""
    import numpy as np
    w, h = crop.size
    bg = Image.fromarray(light_wallpaper(w, h)).convert('RGBA')
    a = crop.getchannel('A')
    sh = Image.new('RGBA', (w, h), (40, 52, 72, 0)); sh.putalpha(a.point(lambda v: 46 if v > 40 else 0))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(w / 42)), (max(1, w // 120), max(2, w // 60)))
    bg.alpha_composite(crop)
    return bg.convert('RGB')


def tile_img(code, slug, view='back', theme='navy'):
    """Tight 5:6 crop of the garment: on the navy DS wallpaper (a brighter pool behind dark garments), or on the light
    catalog's wallpaper for the light edition."""
    out = os.path.join(OUT, 'tiles', f'{code}-{slug}-{view}-{theme}.jpg')
    if os.path.exists(out): return out
    im = Image.open(os.path.join(RAW, f'{code}-{slug}-{view}.webp')).convert('RGBA')
    bb = im.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox()
    x0, y0, x1, y1 = bb; w, h = x1 - x0, y1 - y0
    pad = 0.035
    tw = w * (1 + 2 * pad); th = tw * 6 / 5
    if th < h * (1 + 2 * pad): th = h * (1 + 2 * pad); tw = th * 5 / 6
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    box = tuple(int(round(v)) for v in (cx - tw / 2, cy - th / 2, cx + tw / 2, cy + th / 2))
    crop = Image.new('RGBA', (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0))
    crop.alpha_composite(im, (-box[0], -box[1]))
    W = 1000; crop = crop.resize((W, int(W * 6 / 5)), Image.LANCZOS)
    if theme == 'light':
        bg = on_light(crop)
    else:
        pool = DB.POOL
        if slug in DARK: DB.POOL = (92, 116, 160)      # lighter centre so a dark tee separates from the navy page
        try: bg = DB.place(crop, *crop.size)
        finally: DB.POOL = pool
    bg.save(out, 'JPEG', quality=90)
    return out


def chips_card(theme):
    sw = ''.join(f'<div class="chip"><i style="background:{c["hex"]}"></i><span>{e(c["name"])}</span></div>' for c in ANY['colours'])
    return f'''<div class="tile colours"><div class="ph cc"><div class="cc-in"><div class="cc-h">Any design,<br>any of 16 colours</div>
<div class="chips">{sw}</div><div class="cc-n">Black ink on the light colours · white on Black, True Navy and Graphite · white with a navy accent on Red</div></div></div>
<div class="cap"><b>Pick your colour</b><em>at checkout</em></div><div class="sub">Every Certified-ish design comes on all sixteen. The colour each one is shown on here is only a suggestion.</div></div>'''


def colour_strip():
    sw = ''.join(f'<div class="chip"><i style="background:{c["hex"]}"></i><span>{e(c["name"])}</span></div>' for c in ANY['colours'])
    return f'''<div class="strip"><div class="st-h"><b>The sixteen colours</b><span>Every design comes on all of them. The ink is set by the colour: black on the light shirts, white on Black, True Navy and Graphite, white with a navy accent on Red.</span></div>
<div class="chips8">{sw}</div></div>'''


def miy_card():
    return '''<div class="tile colours"><div class="ph cc"><div class="cc-in"><div class="cc-h">Make it yours</div>
<div class="cc-t">Any of the twenty cards full size on the front instead, a line of your own under it, or a logo. Same sixteen colours, checked by hand before it prints.</div>
<div class="cc-u">doolittlescuba.com/custom</div></div></div>
<div class="cap"><b>Your own way</b><em>$45 · 2XL–3XL $48</em></div><div class="sub">The catalog tee plus $5 for the setup; a line or logo of your own adds $1.</div></div>'''


def tee_tile(d, theme):
    c = COL[d['lead']]
    img = tile_img(d['code'], d['lead'], theme=theme)
    return f'''<div class="tile"><div class="ph tee"><img src="file://{img}"></div>
<div class="cap"><b>{e(d["name"])}</b><em>$40</em></div><div class="col">Shown on {e(c["name"])} · any of 16</div><div class="sub">{e(DESC[d["code"]])}</div></div>'''


CSS = '''
@font-face{font-family:Almendra;src:url('file://F/almendra-latin-400-normal.woff2');font-weight:400}
@font-face{font-family:Almendra;src:url('file://F/almendra-latin-700-normal.woff2');font-weight:700}
@font-face{font-family:Fell;src:url('file://F/im-fell-english-latin-400-normal.woff2');font-style:normal}
@font-face{font-family:Fell;src:url('file://F/im-fell-english-latin-400-italic.woff2');font-style:italic}
@font-face{font-family:Barlow;src:url('file://F/barlow-latin-400-normal.woff2');font-weight:400}
@font-face{font-family:Barlow;src:url('file://F/barlow-latin-500-normal.woff2');font-weight:500}
@font-face{font-family:Barlow;src:url('file://F/barlow-latin-600-normal.woff2');font-weight:600}
@font-face{font-family:BarlowC;src:url('file://F/barlow-condensed-latin-500-normal.woff2');font-weight:500}
@font-face{font-family:BarlowC;src:url('file://F/barlow-condensed-latin-600-normal.woff2');font-weight:600}
:root{--navy:#102A54;--deep:#0A1B3A;--red:#C82026;--ink:#0F2345;--fog:#AEC0D9;--rule:rgba(174,192,217,.30);
 --disp:Almendra,serif;--voice:Fell,serif;--body:Barlow,sans-serif;--log:BarlowC,sans-serif;--bg:var(--deep);--fg:#fff;--sub:#C9D6E8;--price:#fff;--eye:var(--fog)}
.light{--bg:#F3F5F8;--fg:var(--ink);--sub:rgba(15,35,69,.74);--rule:rgba(15,35,69,.22);--price:var(--red);--eye:var(--red);--fog:rgba(15,35,69,.62)}
@page{size:8.5in 11in;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:var(--body);font-size:9.5pt;line-height:1.42;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.pg{width:8.5in;height:11in;position:relative;overflow:hidden;page-break-after:always;padding:.55in .6in .7in;background:var(--bg);color:var(--fg)}
.foot{position:absolute;left:.6in;right:.6in;bottom:.34in;display:flex;justify-content:space-between;font-family:var(--log);font-weight:500;font-size:7.4pt;letter-spacing:.14em;text-transform:uppercase;color:var(--fog)}
.foot b{font-weight:600;color:var(--fg)}
.eye{font-family:var(--log);font-weight:600;font-size:8.4pt;letter-spacing:.2em;text-transform:uppercase;color:var(--eye);display:flex;gap:.1in;align-items:center}
.eye i{display:inline-block;width:.34in;height:1.5px;background:var(--red)}
h1{font-family:var(--disp);font-weight:700;font-size:40pt;line-height:1;margin:.09in 0 .12in}
h1.sm{font-size:27pt;margin:.06in 0 .14in}
.stand{font-family:var(--voice);font-style:italic;font-size:13pt;line-height:1.34;max-width:6.4in;color:var(--fg)}
.facts{display:flex;justify-content:space-between;gap:.24in;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);padding:.1in 0;margin:.17in 0 .08in}
.facts div span{display:block;font-family:var(--log);font-weight:600;font-size:7pt;letter-spacing:.16em;text-transform:uppercase;color:var(--fog);margin-bottom:.02in}
.facts div b{font-weight:500;font-size:9.4pt;white-space:nowrap}
.addr{font-family:var(--log);font-weight:500;font-size:8pt;letter-spacing:.06em;color:var(--fog);margin-bottom:.2in}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:.2in .16in}
.tile{min-width:0;text-align:center}
.ph{position:relative;background:var(--navy);overflow:hidden}
.ph.tee{aspect-ratio:5/6}.ph img{width:100%;height:100%;object-fit:cover;display:block}
.cap{margin-top:.07in}.cap b{display:block;font-family:var(--disp);font-weight:700;font-size:12pt;line-height:1.15}
.cap em{display:block;font-style:normal;font-family:var(--log);font-weight:600;font-size:10pt;color:var(--price);margin-top:.01in}
.col{font-family:var(--log);font-weight:500;font-size:7.8pt;letter-spacing:.08em;text-transform:uppercase;color:var(--fog);margin-top:.02in}
.sub{font-size:8pt;color:var(--sub);line-height:1.3;margin-top:.03in;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.ph.cc{aspect-ratio:5/6;background:var(--deep);border:1.5px solid var(--red);display:flex;align-items:center;justify-content:center}
.cc-in{padding:.16in .14in;width:100%}
.cc-h{font-family:var(--disp);font-weight:700;font-size:14pt;line-height:1.1;color:#fff;margin-bottom:.12in}
.chips{display:grid;grid-template-columns:repeat(2,1fr);gap:.045in .08in;text-align:left}
.chip{display:flex;align-items:center;gap:.06in;font-family:var(--log);font-weight:500;font-size:7.6pt;letter-spacing:.04em;color:#fff;white-space:nowrap}
.chip i{width:.17in;height:.17in;border-radius:50%;flex:none;outline:1px solid rgba(255,255,255,.55)}
.cc-n{font-size:6.9pt;color:var(--fog);margin-top:.1in;line-height:1.3}
.light .ph.cc{background:#fff}.light .cc-h{color:var(--ink)}.light .cc-t{color:var(--ink)}.light .cc-u{color:var(--red)}
.strip{border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);padding:.12in 0;margin-top:.28in;display:grid;grid-template-columns:2.1in 1fr;gap:.22in;align-items:center}
.st-h b{display:block;font-family:var(--disp);font-weight:700;font-size:13pt}.st-h span{display:block;font-size:8pt;color:var(--sub);margin-top:.04in;line-height:1.3}
.chips8{display:grid;grid-template-columns:repeat(4,1fr);gap:.07in .1in}
.chips8 .chip{color:var(--fg);font-size:8pt}.light .chips8 .chip i{outline:1px solid rgba(15,35,69,.35)}
.cc-t{font-size:8.4pt;color:#DCE5F2;line-height:1.38;text-align:left}.cc-u{font-family:var(--log);font-weight:600;font-size:8.4pt;letter-spacing:.08em;color:#fff;margin-top:.14in}
.steps{counter-reset:s;display:grid;grid-template-columns:repeat(3,1fr);gap:.2in;margin-top:.22in}
.steps div{counter-increment:s;border-top:1px solid var(--rule);padding-top:.08in;font-size:9pt;text-align:left}
.steps div:before{content:counter(s);font-family:var(--disp);font-weight:700;font-size:20pt;display:block;color:var(--red);line-height:1}
.steps b{display:block;font-weight:600;font-size:10pt;margin:.03in 0}
'''.replace('F/', FONTS + '/')


def build(theme):
    D = ANY['designs']
    order = sorted(D, key=lambda d: d['name'])          # the shop's order
    head = f'''<div class="eye"><i></i>Tees</div><h1>Certified-ish</h1>
<p class="stand">Twenty certification cards, redrawn with a wink. They are not real cards; they just look like one from across the boat. Each one is shown here on a different colour, and every one comes in all sixteen.</p>
<div class="facts"><div><span>Designs</span><b>20</b></div><div><span>Shirt colours</span><b>Any of 16</b></div><div><span>Sizes</span><b>S–3XL</b></div><div><span>Tee</span><b>$40 · 2XL–3XL $43</b></div><div><span>Organic tee</span><b>$43 · 2XL–3XL $46</b></div></div>
<div class="addr">shop.doolittlescuba.com/collections/certified-ish · full back print, Certified Diver ~ish on the chest, DS mark on the sleeve</div>'''
    chunks = [order[:3], order[3:9], order[9:15], order[15:]]
    pages = []
    steps = '''<div class="steps"><div><b>Pick the design</b>Twenty cards, from Open Water to Rebreather.</div><div><b>Pick the colour</b>Any of the sixteen. The ink is set by the colour, so the print always reads.</div><div><b>We print it</b>Made to order on a Comfort Colors 1717: back, chest and sleeve.</div></div>'''
    for n, ch in enumerate(chunks):
        tiles = ''.join(tee_tile(d, theme) for d in ch)
        if n == 3: tiles += miy_card()
        top = head if n == 0 else '<div class="eye"><i></i>Tees · Certified-ish</div><h1 class="sm">Certified-ish, continued</h1>'
        extra = (colour_strip() + steps) if n == 0 else ''
        pages.append(f'<section class="pg {"light" if theme == "light" else ""}">{top}<div class="grid">{tiles}</div>{extra}'
                     f'<div class="foot"><span>Doolittle Scuba · Merchandise catalog 2027</span><span>Tees · Certified-ish</span><b>{n + 1} / 4</b></div></section>')
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(pages)}</body></html>'
    p = os.path.join(OUT, f'cert_{theme}.html'); open(p, 'w', encoding='utf-8').write(html)
    pdf = os.path.join(OUT, f'cert_{theme}.pdf')
    subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer', '--allow-file-access-from-files',
                    f'--print-to-pdf={pdf}', 'file://' + p], check=True, capture_output=True, timeout=300)
    return pdf


if __name__ == '__main__':
    for t in ('navy', 'light'): print(build(t))
