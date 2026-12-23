#!/usr/bin/env python3
"""The light site (23 Dec 2026, Eric: "create a light themed website use the light catalog").

Puts the look of the Light catalog on every page that has the site header:
  - <html data-theme="light">, the catalog's fonts and css/light.css (between LIGHT markers, last in the head)
  - product pictures point at their light copies in img/light/ (made by tools/light_images.py), listed in
    tools/data/light_images.json: light path -> the picture it stands in for. A picture with no light copy stays as it is.
Link previews (meta tags) and the search-engine data keep the original pictures.

Run it LAST: page generators, then tools/bust.py (which also puts the shop's pictures back in some pages), then this.
It stamps its own ?v= on everything it adds. Safe to run again.
  tools/light_site.py           light on
  tools/light_site.py --undo    the previous look, pictures included; do this before running a page generator
"""
import glob, hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP = os.path.join(ROOT, 'tools', 'data', 'light_images.json')
CDN = 'https://cdn.shopify.com/s/files/1/0787/3350/8794/files/'
FONTS = ('https://fonts.googleapis.com/css2?family=Almendra:wght@400;700&family=Barlow:ital,wght@0,400;0,500;0,600;0,700;1,400'
         '&family=Barlow+Condensed:wght@500;600;700&family=IM+Fell+English:ital@0;1&display=swap')
HEAD = ('<!-- LIGHT:START --><link rel="stylesheet" href="' + FONTS + '"><link rel="stylesheet" href="/css/light.css">'
        '<!-- LIGHT:END -->\n')
BLOCK = re.compile(r'<!-- LIGHT:START -->.*?<!-- LIGHT:END -->\n?', re.S)
KEEP = re.compile(r'<meta\b[^>]*>|<script type="application/ld\+json">.*?</script>', re.S)
PIC = re.compile(r'(?:' + re.escape(CDN) + r'|(?:\.\./)*/?img/)[A-Za-z0-9_./%+-]+?\.(?:jpe?g|png|webp)(?:\?[A-Za-z0-9_=&;.-]*)?(?:#own=[A-Za-z0-9_=&;]*)?')
DARK_PAGES = {'off-world/index.html', '1n73ll1g3nc3/index.html'}      # these two were always dark


def pages():
    for p in sorted(glob.glob(os.path.join(ROOT, '**', 'index.html'), recursive=True)):
        s = open(p, encoding='utf-8').read()
        if '<header class="top">' in s or 'class="top"' in s:
            yield os.path.relpath(p, ROOT), p, s


def outside(s, fn):
    """fn on everything but the parts KEEP matches."""
    out, i = [], 0
    for m in KEEP.finditer(s):
        out += [fn(s[i:m.start()]), m.group(0)]; i = m.end()
    return ''.join(out + [fn(s[i:])])


def main():
    undo = '--undo' in sys.argv
    light = json.load(open(MAP))
    to_light = {v.split('?')[0]: k for k, v in light.items()}

    stamp = {}
    css = hashlib.sha1(open(os.path.join(ROOT, 'css', 'light.css'), 'rb').read()).hexdigest()[:8]
    head = HEAD.replace('/css/light.css', '/css/light.css?v=' + css)

    def swap(m):
        u = m.group(0)
        if '/img/light/' in u or u.startswith('img/light/'):
            k = '/img/light/' + re.split(r'[?#]', u)[0].split('img/light/', 1)[1]
            if k not in light or not undo: return u
            own, x = light[k], u.partition('#own=')[2]
            if not own.startswith('http'): own += '?v=' + hashlib.sha1(open(ROOT + own, 'rb').read()).hexdigest()[:8]
            return own + (('&' if '?' in own else '?') + x if x else '')
        if undo: return u
        base = u.split('?')[0]
        if not base.startswith('http'): base = '/img/' + base.split('img/', 1)[1]
        k = to_light.get(base)
        if not k: return u
        if k not in stamp: stamp[k] = hashlib.sha1(open(ROOT + k, 'rb').read()).hexdigest()[:8]
        x = re.sub(r'^v=\w+(?:&amp;|&)?', '', u.partition('?')[2]) if u.startswith('http') else ''     # the shop picture's size and crop, kept after a # so --undo can put them back
        return f'{k}?v={stamp[k]}' + (f'#own={x}' if x else '')

    n = c = 0
    targets = [(r, p, s, True) for r, p, s in pages()]
    dj = os.path.join(ROOT, 'js', 'designs.json')
    targets.append(('js/designs.json', dj, open(dj, encoding='utf-8').read(), False))
    for rel, p, s, page in targets:
        t = BLOCK.sub('', s) if page else s
        t = outside(t, lambda x: PIC.sub(swap, x))
        if page:
            t = re.sub(r'(<html\b[^>]*?) data-theme="\w+"', r'\1', t, count=1)
            theme = 'light' if not undo else ('dark' if rel in DARK_PAGES else '')
            if theme: t = t.replace('<html lang="en"', f'<html lang="en" data-theme="{theme}"', 1)
            if not undo: t = t.replace('</head>', head + '</head>', 1)
        n += 1; c += t.count('/img/light/')
        if t != s: open(p, 'w', encoding='utf-8').write(t)
    print(f'{n} files, light {"off" if undo else "on"}, {c} light pictures')


if __name__ == '__main__':
    main()
