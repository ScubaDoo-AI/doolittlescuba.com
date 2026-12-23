#!/usr/bin/env python3
"""Light copies of the site's product pictures (23 Dec 2026), for tools/light_site.py.

The shop's pictures sit on the navy DS wallpaper. This lifts each product off it and sets it on the pale wallpaper of the
Light catalog, with the catalog's own cutter (tools/light_cut/, from the catalog build kit, 21 Dec 2026). The shop's
pictures are only read; nothing in Shopify changes.

  python3 tools/light_images.py            make a light copy of every picture on the site that has none yet
  python3 tools/light_images.py --only TEXT   only pictures whose address contains TEXT, made again even if they exist

Copies go to img/light/ (shop pictures in img/light/cdn/), 800 px WebP, and are listed in tools/data/light_images.json.
Look at the new ones before publishing: a navy product on navy is the hard case. A picture that comes out badly goes in
tools/data/light_skip.txt and the site keeps showing the original. Then: tools/bust.py, tools/light_site.py.

Needs: pip install opencv-python-headless scipy pillow numpy
"""
import glob, json, os, re, sys, tempfile, urllib.request
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
os.environ.setdefault('LIGHT_WORK', os.path.join(tempfile.gettempdir(), 'light_work'))
sys.path.insert(0, os.path.join(HERE, 'light_cut'))
CDN = 'https://cdn.shopify.com/s/files/1/0787/3350/8794/files/'
MAP = os.path.join(HERE, 'data', 'light_images.json')
SKIP = os.path.join(HERE, 'data', 'light_skip.txt')
# local folders that hold product photos; the others are artwork, photographs and flat towel or cover art, which stay as they are
LOCAL = re.compile(r'img/(?:hats|organic|jackets|packs|pairs|woven/(?:mazes|maps)|stickers|bags|rash-guards|body-pillows)/')
SIZE, QUALITY = 800, 78


def wanted():
    """light path -> original (shop address with its ?v=, or /img/ path) for every product picture the pages use."""
    out = {}
    for f in glob.glob(os.path.join(ROOT, '**', 'index.html'), recursive=True) + [os.path.join(ROOT, 'js', 'designs.json')]:
        s = open(f, encoding='utf-8').read()
        for name, ext, q in re.findall(re.escape(CDN) + r'([\w.%+-]+)\.(jpe?g|png|webp)(\?v=\d+)?', s):
            out.setdefault(f'/img/light/cdn/{name}.webp', f'{CDN}{name}.{ext}{q}')
        for u in re.findall(r'(?<![\w-])img/(?!light/)[\w./-]+\.(?:webp|jpe?g|png)', s):
            if LOCAL.search(u) and os.path.isfile(os.path.join(ROOT, u)):
                out.setdefault('/img/light/' + re.sub(r'\.\w+$', '.webp', u[4:]), '/' + u)
    return out


def make(job):
    dst, src = job
    import cv2; cv2.setNumThreads(1)
    from PIL import Image
    import light
    tmp = os.path.join(os.environ['LIGHT_WORK'], re.sub(r'\W', '_', dst) + '.png')
    try:
        if src.startswith('http'):
            u = src + ('&' if '?' in src else '?') + 'width=1000'
            raw = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60)
            im = Image.open(raw)
        else:
            im = Image.open(ROOT + src)
        if im.mode in ('RGBA', 'LA', 'P') and im.convert('RGBA').getextrema()[3][0] < 250:
            return dst, src, 'transparent, left alone'
        im = im.convert('RGB'); own = max(im.size); im.thumbnail((1000, 1000), Image.LANCZOS); im.save(tmp, compress_level=1)
        res = light.to_light(tmp, force='sticker' if '/img/stickers/' in src else None)
        if res == tmp: return dst, src, 'left alone'
        o = Image.open(res); m = min(SIZE, own) if not src.startswith('http') else SIZE; o.thumbnail((m, m), Image.LANCZOS)
        os.makedirs(os.path.dirname(ROOT + dst), exist_ok=True); o.save(ROOT + dst, quality=QUALITY, method=5); os.remove(res)
        return dst, src, 'ok'
    except Exception as e:
        return dst, src, f'failed: {e}'
    finally:
        if os.path.exists(tmp): os.remove(tmp)


def main():
    only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
    os.makedirs(os.environ['LIGHT_WORK'], exist_ok=True)
    have = json.load(open(MAP)) if os.path.exists(MAP) else {}
    skip = {l.strip() for l in open(SKIP) if l.strip() and l[0] != '#'} if os.path.exists(SKIP) else set()
    pics = {**have, **wanted()}
    jobs = [(d, s) for d, s in sorted(pics.items()) if d not in skip and (only in s if only else d not in have)]
    print(len(jobs), 'pictures to make')
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        for i, (d, s, r) in enumerate(pool.imap_unordered(make, jobs, 2), 1):
            if r == 'ok': have[d] = s
            else: print(f'  {s}: {r}')
            if i % 200 == 0: print(i, 'done', flush=True)
    json.dump({k: v for k, v in sorted(have.items()) if k not in skip}, open(MAP, 'w'), indent=0)
    print(len(have), 'light pictures listed')


if __name__ == '__main__':
    main()
