#!/usr/bin/env python3
"""Bubble Watcher (Surface Interval, N01-N18): any design on any of the 16 shirt colours, in the shop and on the site.

Eric, 16 Dec 2026: "Bubble watcher Series; make them any color and design in the shop and website", then "instead of
the logo (moved to back) use the Tagline": the chest carries the 4B tagline over the slogan, the DS mark sits at the
foot of the back. The inks are preset by the shirt colour (schemes A / B / C, tools/bubble_watcher.json).

  tools/bubble_watcher.py mockups <masters dir>   # flat-lay mockups on the store wallpaper → img/aquatic/bw/
  tools/bubble_watcher.py shopify <out.json>      # 18 ProductSetInput objects (Colour x Size = 96 variants each)
  tools/bubble_watcher.py site                    # the 18 cards on /surface-interval/ (line "aquatic-bubble-watcher")
  tools/bubble_watcher.py variants <result.json>  # custom/bw-variants.json from the productSet results (code → colour → size → id)

The masters come from `tools/aquatic_print.py bw <dir>` (sample names Sam / Alex). Product pictures show one shirt
per scheme: Chalky Mint (A), True Navy (B), Red (C). Orders: SKU DS-ACNnn-<colour code>-<size>, rendered with the
buyer's names and the colour's inks by tools/aquatic_order.py / tools/custom_order.py.
"""
import os, sys, json, hashlib, html as H
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
BW = json.load(open(os.path.join(HERE, 'bubble_watcher.json'), encoding='utf-8'))
OUT = os.path.join(ROOT, 'img', 'aquatic', 'bw')
SHOW = [('A', 'aqua'), ('B', 'true-navy'), ('C', 'red')]      # the colour pictured for each scheme
SIZES = ['S', 'M', 'L', 'XL', '2XL', '3XL']
COL = {c['slug']: c for c in BW['colours']}
SLOT = {'N': '[name]', 'D': '[diver]'}


def mockups(src):
    import offworld_render as ow, dark_bg as DB
    os.makedirs(OUT, exist_ok=True)
    B = ow.blanks_(); tmp = os.path.join(OUT, '_crop.png'); COLLAR = 210
    for d in BW['designs']:
        for sch, cs in SHOW:
            c = COL[cs]; dark = sch != 'A'
            for view, area_top in (('front', COLLAR + 0.5 * ow.PPI), ('back', ow.BACK_TOP)):
                png = f'{src}/AC-{d["code"]}_{sch}_{view}.png'
                shade, mask, bg = B[view]
                res = ow.garment(shade, mask, bg, c['hex'], dark)
                im = Image.open(png).convert('RGBA'); bb = im.getchannel('A').getbbox(); im.crop(bb).save(tmp)
                w_in = (bb[2] - bb[0]) / 300; cx = ow.CX + ((bb[0] + bb[2]) / 2 - 1800) / 300 * ow.PPI
                res = ow.place(res, shade, tmp, cx, int(round(area_top + bb[1] / 300 * ow.PPI)), w_in, dark)
                rgb = Image.fromarray((np.clip(res, 0, 1) * 255).astype(np.uint8))
                prod = rgb.convert('RGBA'); prod.putalpha(Image.fromarray((mask * 255).astype(np.uint8)))
                DB.place(prod, *rgb.size).convert('RGB').save(f'{OUT}/{d["slug"]}-{cs}-{view}.webp', quality=84, method=6)
        print(d['code'], flush=True)
    if os.path.exists(tmp): os.remove(tmp)


def url(rel):
    h = hashlib.sha1(open(os.path.join(ROOT, rel), 'rb').read()).hexdigest()[:8]
    return f'https://doolittlescuba.com/{rel}?v={h}'


def words(t):
    t = t.replace('*', '')
    for k, v in SLOT.items(): t = t.replace('{' + k + '}', v)
    return ' '.join(t.split('\n'))


def product(d):
    two = d['names'] == 2
    desc = (f'<p><strong>Surface Interval · Bubble Watcher</strong> — {H.escape(BW["subset"]["blurb"])}</p>'
            f'<p>On the left chest, under the Do A Little Scuba tagline: <em>&ldquo;{H.escape(words(d["front"]))}&rdquo;</em><br>'
            f'On the back: <em>&ldquo;{H.escape(words(d["back"]))}&rdquo;</em>, with the DS mark below.</p>'
            '<p><strong>Any shirt colour.</strong> Pick from 16 Comfort Colors shades; the ink colours are set by the shirt: '
            'navy with red accents on the bright shirts, white with red on Black, True Navy and Graphite, white with navy on Red.</p>'
            + (f'<p><strong>Personalized:</strong> type the non-diver and the diver on this page and we print both names into the joke, '
               'front and back, exactly as typed (up to 10 characters each). Made as a pair: add one for each of you.</p>' if two else
               '<p><strong>Personalized:</strong> type the name on this page and we print it into the joke, front and back, '
               'exactly as typed (up to 12 characters).</p>')
            + '<ul>\n<li>\n<strong>Front:</strong> the tagline over the slogan, left chest.</li>\n'
              '<li>\n<strong>Back:</strong> the story, 11 in wide, and the DS mark.</li>\n'
              '<li>\n<strong>Shirt:</strong> Comfort Colors 1717, garment-dyed. Water-based ink, printed to order.</li>\n</ul>'
              '<p>The pictures show the sample names Sam and Alex on a mockup, not a photograph.</p>')
    title = f'Surface Interval · Bubble Watcher — {d["name"]} tee'
    files = []
    for sch, cs in SHOW:
        for view in ('back', 'front'):
            files.append({'originalSource': url(f'img/aquatic/bw/{d["slug"]}-{cs}-{view}.webp'), 'contentType': 'IMAGE',
                          'alt': f'{d["name"]} Bubble Watcher tee in {COL[cs]["name"]}, {view} (sample names)'})
    tags = ['aquatic-comic', 'ac:bubble-watcher', 'bubble-watcher', 'personalized', 'personalize:' + ('watcher' if two else '1'),
            'any-colour', 'coming-soon', 'hold:coming-soon', 'tee', 'cat:tees', 'type:tee', 'line:surface-interval',
            'tone:light', 'tone:dark']
    pr = BW['price']
    return {'title': title, 'handle': f'surface-interval-bubble-watcher-{d["slug"].split("-", 2)[2]}-tee',
            'descriptionHtml': desc, 'vendor': 'Doolittle Scuba', 'productType': 'T-shirt', 'status': 'ACTIVE', 'category': 'gid://shopify/TaxonomyCategory/aa-1-13-8',
            'templateSuffix': 'personalized', 'tags': sorted(tags), 'files': files,
            'productOptions': [{'name': 'Colour', 'position': 1, 'values': [{'name': c['name']} for c in BW['colours']]},
                               {'name': 'Size', 'position': 2, 'values': [{'name': z} for z in SIZES]}],
            'variants': [{'optionValues': [{'optionName': 'Colour', 'name': c['name']}, {'optionName': 'Size', 'name': z}],
                          'price': pr[0] if z in ('S', 'M', 'L', 'XL') else pr[1], 'sku': f'DS-ACBW-{c["sku"]}-{z}',
                          'inventoryPolicy': 'CONTINUE', 'taxable': True}
                         for c in BW['colours'] for z in SIZES]}


CDN = 'https://cdn.shopify.com/s/files/1/0787/3350/8794/files/'


def cards():
    out = []
    for d in BW['designs']:
        fr = H.escape(words(d['front']).replace('[name]', 'Sam').replace('[diver]', 'Alex'))
        sub = 'your name on it' if d['names'] == 1 else 'two names, a pair'
        hd = f'{CDN}hd-ac-{d["code"].lower()}-{d["slug"].split("-", 2)[2]}-bubble-watcher-aqua-'   # Printful 2000 px, navy wallpaper (16 Dec)
        b, fpic, side = hd + 'back.webp', hd + 'front.webp', hd + 'side.webp'
        art = f'{CDN}ac-{d["code"].lower()}-bubble-watcher-preview.webp'
        out.append(
            f'<figure class="sh" data-line="aquatic-bubble-watcher" data-slug="{d["slug"]}" data-code="AC{d["code"]}" data-colour="Chalky Mint, or any of 16" '
            f'data-hex="#a1f2dc" data-art="{art}" data-text="Bubble Watcher · {fr}" data-custom="/custom/#tab=si&amp;back=si-{d["code"].lower()}&amp;colour=aqua" hidden>'
            f'<button type="button" class="sh-img" data-front="{fpic}" data-sleeve="{side}" data-back="{b}" data-side="back" '
            f'data-cap="{H.escape(d["name"])} · Bubble Watcher · Chalky Mint · Comfort Colors 1717 · mockup, sample names" data-umami-event="shirt-open" '
            f'data-umami-event-site="{d["slug"]}" aria-label="Open mockup: {H.escape(d["name"])} shirt, Bubble Watcher">'
            f'<img src="{b}?width=600" width="600" height="600" loading="lazy" decoding="async" alt="{H.escape(d["name"])} Bubble Watcher shirt in Chalky Mint, mockup: '
            f'the joke on the back with the DS mark below; the Do A Little Scuba tagline and &ldquo;{fr}&rdquo; on the left chest"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{H.escape(d["name"].replace("’", "'"))}</span><span class="pill available">Coming soon</span></span>'
            f'<span class="dz-s">Any of 16 colours · Bubble Watcher · {sub} · Surface Interval</span><span class="sh-flip" role="group" aria-label="Show front or back">'
            '<button type="button" data-side="front" aria-pressed="false">Front</button><button type="button" class="on" data-side="back" aria-pressed="true">Back</button>'
            '</span></figcaption></figure>')
    return '<!-- BW:START -->' + ''.join(out) + '<!-- BW:END -->'


def site():
    import re
    p = os.path.join(ROOT, 'surface-interval', 'index.html'); s = open(p, encoding='utf-8').read()
    s = re.sub(r'<!-- BW:START -->.*?<!-- BW:END -->', '', s, flags=re.S)
    i = s.index('id="sh-grid"'); j = s.index('<p class="dz-note">', i); k = s.rfind('</div>', i, j)
    s = s[:k] + cards() + s[k:]
    s = s.replace('["aquatic-master-class", "Master Class"]]', '["aquatic-master-class", "Master Class"], ["aquatic-bubble-watcher", "Bubble Watcher"]]')
    old = 'The catalog print, your colour; $5 over the catalog shirt.</p>'
    if old in s and 'The 18 Bubble' not in s: s = s.replace(old, old[:-4] + ' The 18 Bubble Watcher name shirts come in all sixteen colours as they are, $45 with your names.</p>')
    old = 'Master Class, for the one who has heard it all.</p>'
    if old in s and 'stays dry: eighteen' not in s: s = s.replace(old, old[:-4] + ' And Bubble Watcher, for the one who comes on the dive trip and stays dry: eighteen name shirts in any of sixteen colours, the tagline on the chest.</p>')
    open(p, 'w', encoding='utf-8').write(s); print('18 Bubble Watcher cards on /surface-interval/')


def variants(res):
    """res: JSON list of {handle, variants: [{id, sku}]} (Admin API) → custom/bw-variants.json, code → colour → size → id."""
    R = json.load(open(res)); out = {}
    code_of = {f'surface-interval-bubble-watcher-{d["slug"].split("-", 2)[2]}-tee': d['code'] for d in BW['designs']}
    col_of = {c['sku']: c['slug'] for c in BW['colours']}
    for p in R:
        code = code_of[p['handle']]
        for v in p['variants']:
            _, _, col, z = v['sku'].split('-', 3)
            out.setdefault(code, {}).setdefault(col_of[col], {})[z] = int(str(v['id']).rsplit('/', 1)[-1])
    json.dump(out, open(os.path.join(ROOT, 'custom', 'bw-variants.json'), 'w'), separators=(',', ':'))
    print(len(out), 'designs,', sum(len(z) for c in out.values() for z in c.values()), 'variants → custom/bw-variants.json')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['mockups']: mockups(a[1])
    elif a[:1] == ['shopify']:
        json.dump([product(d) for d in BW['designs']], open(a[1], 'w'), indent=1, ensure_ascii=False); print('18 products →', a[1])
    elif a[:1] == ['site']: site()
    elif a[:1] == ['variants']: variants(a[1])
    else: sys.exit(__doc__)
