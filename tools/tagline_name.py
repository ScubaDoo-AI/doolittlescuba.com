#!/usr/bin/env python3
"""The tagline goes before the name: "Do A Little Scuba @ Doolittle Scuba" (Eric, 29 Dec 2026, in place of a name change).

Puts it in the header and footer logo, page titles, share titles, the share site name and the home page's first line and
description, in the pages and in their generators. The name in sentences, the company name, the copyright line and the
policies stay. Safe to run again.   tools/tagline_name.py, then tools/bust.py, then tools/light_site.py
"""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME, FULL = 'Doolittle Scuba', 'Do A Little Scuba @ Doolittle Scuba'
POLICY = {'returns', 'shipping', 'terms', 'privacy', 'policies', 'shopify-theme'}
GEN = '''line_pages stickers_page woven_page towels_page answers_page organic_site brand_page bags_page swim_page home_layout
coming_soon_page body_pillows_page luggage_covers_page rashguards_page polos_page custom_swim'''.split()
RULES = [
    (r'(<title>[^<\n]*· |<title>|og:title" content="[^"\n]*· |og:site_name" content=")Doolittle Scuba(?=[<"])', r'\1' + FULL),
    (r'(og:title" content=")Doolittle Scuba(?= · Original)', r'\1' + FULL),
    (r'(<meta name="description" content=")Doolittle Scuba(?=: original)', r'\1' + FULL),
    (r'(<p class="eyebrow">)Doolittle Scuba(?= &middot; Based in)', r'\1' + FULL),
    (r"('[^'\n]* · )Doolittle Scuba(?=')", r'\1' + FULL),                                     # titles held in the generators
    (r'("name": "[^"\n]* · )Doolittle Scuba(?=")', r'\1' + FULL),
    (r"'DOOLITTLE SCUBA', font", "'DO A LITTLE SCUBA @ DOOLITTLE SCUBA', font"),
    (r'brand/lockup-h-dark\.png(\?v=\w+)?" alt="[^"]*" width="900" height="193"', f'brand/tagline-name-h-dark.png" alt="{FULL}" width="1400" height="212"'),
    (r'brand/lockup-stack-dark\.png(\?v=\w+)?" alt="[^"]*" width="760" height="485"', f'brand/tagline-name-stack-dark.png" alt="{FULL}" width="760" height="647"'),
    (r'aria-label="Doolittle Scuba L\.L\.C\., Do - A - Little Scuba', f'aria-label="{FULL}'),
    (r'\.brand img\{height:clamp\(38px,5vw,52px\);width:auto;max-width:100%\}', '.brand img{width:clamp(280px,27vw,390px);height:auto;max-width:100%}'),
]


def main():
    files = [p for p in glob.glob(f'{ROOT}/**/*.html', recursive=True) if os.path.relpath(p, ROOT).split(os.sep)[0] not in POLICY]
    files += [f'{ROOT}/tools/{g}.py' for g in GEN] + [f'{ROOT}/css/site.css']
    n = 0
    for p in sorted(files):
        s = t = open(p, encoding='utf-8', newline='').read()
        for a, b in RULES: t = re.sub(a, b, t)
        if t != s: open(p, 'w', encoding='utf-8', newline='').write(t); n += 1
    print(f'{n} files changed')


if __name__ == '__main__':
    main()
