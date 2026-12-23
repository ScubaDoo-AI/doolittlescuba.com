#!/usr/bin/env python3
"""After the swim photos change in the shop, bring the site's copies of their addresses up to date.

  tools/swim_images_sync.py [--check]     reads the public shop pages; updates tools/swim.json, tools/kk_swim_images.json and the home page
Photos are replaced in place, so only the version (?v=) of each address changes. --check only reports. Then run tools/swim_page.py
and the generators listed in CHANGELOG-2026-12-22-the-brand.md."""
import json, os, re, sys, time, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CHECK = '--check' in sys.argv
ver = {}
def shop(coll):
    n = 1
    while True:
        u = f'https://shop.doolittlescuba.com/collections/{coll}/products.json?limit=250&page={n}&t={int(time.time())}'
        ps = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60))['products']
        for p in ps:
            for i in p['images']: a, _, v = i['src'].rsplit('/', 1)[1].partition('?v='); ver[a] = v
        if len(ps) < 250: return
        n += 1
for c in ('his-and-hers-swim', 'swim-ruffle-one-pieces', 'swim-long-sleeve-two-pieces', 'swim-coverups'): shop(c)
for e in json.load(open(os.path.join(ROOT, 'tools', 'kk_swim_dress.json'), encoding='utf-8')):   # the swim dresses have no collection
    u = f'https://shop.doolittlescuba.com/products/{e["handle"]}.json?t={int(time.time())}'
    for i in json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60))['product']['images']:
        a, _, v = i['src'].rsplit('/', 1)[1].partition('?v='); ver[a] = v
print('shop photos', len(ver)); lost = set()
for f in ('tools/swim.json', 'tools/kk_swim_images.json', 'index.html'):
    s = open(os.path.join(ROOT, f), encoding='utf-8').read(); n = [0, 0]
    def fix(m):
        n[0] += 1
        if m[1] not in ver:
            if 'swim' in m[1].lower() or 'bikini' in m[1].lower() or 'short' in m[1].lower(): lost.add(m[1])
            return m[0]
        n[1] += ver[m[1]] != m[2]; return f'{m[1]}?v={ver[m[1]]}'
    t = re.sub(r'([\w.-]+\.(?:jpg|png|webp))\?v=(\d+)', fix, s); print(f, 'addresses', n[0], 'changed', n[1])
    if not CHECK and t != s: open(os.path.join(ROOT, f), 'w', encoding='utf-8').write(t)
if lost: print('not in the shop:', len(lost), sorted(lost)[:6])
