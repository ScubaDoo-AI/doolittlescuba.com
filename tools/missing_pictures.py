#!/usr/bin/env python3
"""Put back pictures the shop no longer has (23 Dec 2026).

Body pillows: the site showed the shop's ds-bp-NN-front-back.jpg files, which are gone; the shop now has a front and a back
picture for each pillow. This stacks the two into the site's own img/body-pillows/ds-bp-NN-front-back.webp, so a change of
pictures in the shop can't empty the page again.
Rash guards: tools/rashguards.json listed six pictures per long sleeve; the shop now has four (front, back, left, right).
The addresses are read again from the shop, in the data and in every page that carries them. The Worn view is the left side,
where the coordinates run down the sleeve.

  python3 tools/missing_pictures.py      # reads the live shop, then: tools/bust.py

Safe to run again. Needs pillow and numpy.
"""
import hashlib, io, json, os, re, subprocess, urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOP = 'https://shop.doolittlescuba.com'
CDN = 'https://cdn.shopify.com/s/files/1/0787/3350/8794/files/'
OUT = 'img/body-pillows'


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()


def photos(handle):
    p = json.loads(get(f'{SHOP}/products/{handle}.json'))['product']
    return [i['src'] for i in sorted(p['images'], key=lambda i: i['position'])]


def stack(front, back):
    """The middle half of each picture (the pillow lies across it), front over back, with the join faded into the navy."""
    a, b = (np.asarray(Image.open(io.BytesIO(get(u))).convert('RGB').resize((1024, 1024), Image.LANCZOS)).astype(float) for u in (front, back))
    out = np.zeros((1024, 1024, 3)); out[:512] = a[256:768]; out[512:] = b[256:768]
    k = 28; t = np.linspace(0, 1, 2 * k)[:, None, None]
    out[512 - k:512 + k] = a[768 - k:768 + k] * (1 - t) + b[256 - k:256 + k] * t
    return Image.fromarray(out.round().astype(np.uint8))


def main():
    f = f'{ROOT}/tools/body_pillows.json'; pillows = json.load(open(f, encoding='utf-8'))
    os.makedirs(f'{ROOT}/{OUT}', exist_ok=True)

    def pillow(p):
        n = p['code'][2:]; rel = f'{OUT}/ds-bp-{n}-front-back.webp'
        front, back = photos(p['handle'])[:2]
        stack(front, back).save(f'{ROOT}/{rel}', quality=82, method=6)
        return n, f'/{rel}?v=' + hashlib.sha1(open(f'{ROOT}/{rel}', 'rb').read()).hexdigest()[:8]

    with ThreadPoolExecutor(6) as pool:
        made = dict(pool.map(pillow, pillows))
    for p in pillows: p['img'] = made[p['code'][2:]]
    json.dump(pillows, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

    f = f'{ROOT}/tools/rashguards.json'; rg = json.load(open(f, encoding='utf-8')); swap, lists = {}, []
    styles = [s for it in rg['items'] for s in it['styles'].values() if len(s['media']) > 2]
    with ThreadPoolExecutor(8) as pool:
        now = list(pool.map(lambda s: photos(s['handle']), styles))
    for s, new in zip(styles, now):
        old = s['media']
        assert len(new) == 4 and [re.search(r'left|right', u.split('/')[-1]) is not None for u in new] == [False, False, True, True], s['handle']
        lists.append((json.dumps(old, separators=(',', ':')), json.dumps(new, separators=(',', ':'))))
        swap[old[2]] = new[2]; s['media'] = new
    rg['note'] = re.sub(r'long sleeve = [^;]*;', 'long sleeve = flat lay front, flat lay back, left side, right side;', rg['note'])
    json.dump(rg, open(f, 'w', encoding='utf-8'), **JSON)

    pages = subprocess.run(['git', 'ls-files', '*.html', 'js/designs.json'], cwd=ROOT, capture_output=True, text=True).stdout.split()
    for page in pages:
        s = was = open(f'{ROOT}/{page}', encoding='utf-8').read()
        s = re.sub(r'(content=")?' + re.escape(CDN) + r'ds-bp-(\d+)-front-back\.jpg(?:\?v=\d+)?(?:(?:&amp;|&|\?)width=\d+)?',
                   lambda m: (m[1] + 'https://doolittlescuba.com' if m[1] else '') + made[m[2]], s)
        for a, b in lists: s = s.replace(a, b)
        for a, b in swap.items(): s = s.replace(a, b)
        if s != was: open(f'{ROOT}/{page}', 'w', encoding='utf-8').write(s); print(page)


raw = open(f'{ROOT}/tools/rashguards.json', encoding='utf-8').read()
JSON = {'ensure_ascii': '\\u' in raw, 'indent': 1 if raw.startswith('{\n "') else 0 if raw.startswith('{\n"') else 2 if raw.startswith('{\n  ') else None}
if __name__ == '__main__':
    main()
