#!/usr/bin/env python3
"""Custom hats page data: copy what the cap builder needs from the Make it yours shirt page.

Since 4 Dec 2026 the custom builder is two pages that share one script (js/ds-custom.js):
  custom/index.html        custom shirts. Owns the full data block (id="custom-data"); every tool reads and edits it there.
  custom/hats/index.html   custom hats. Carries a trimmed copy of that block (cap colours, dive sites, marks) and the
                           cap preview block (id="cap-preview", written by tools/cap_preview.py).

sync() rewrites the hats page's copy from the shirt page. tools/bust.py calls it on every run, so a change to the cap
colours or the dive sites on the shirt page reaches the hats page with the next cache-bust.

Usage: tools/custom_hats.py        (from anywhere; prints whether the hats page changed)
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHIRTS = os.path.join(ROOT, 'custom', 'index.html')
HATS = os.path.join(ROOT, 'custom', 'hats', 'index.html')
BLOCK = re.compile(r'(<script type="application/json" id="custom-data">)(.*?)(</script>)', re.S)


def hats_data():
    d = json.loads(BLOCK.search(open(SHIRTS, encoding='utf-8').read()).group(2))
    site = lambda p: {k: p[k] for k in ('slug', 'name', 'place', 'flag', 'coords') if k in p}
    return dict(colours=[c for c in d['colours'] if c.get('cap')], plates=[site(p) for p in d['plates']],
                extra=[site(p) for p in d.get('extra', [])], marks=d['marks'], certs=[], offworld=[], sizes=[])


def sync():
    if not os.path.isfile(HATS):
        return False
    h = open(HATS, encoding='utf-8').read()
    js = json.dumps(hats_data(), separators=(',', ':'), ensure_ascii=False)
    h2 = BLOCK.sub(lambda m: m.group(1) + js + m.group(3), h, count=1)
    if h2 != h:
        open(HATS, 'w', encoding='utf-8').write(h2)
    return h2 != h


if __name__ == '__main__':
    print('custom/hats/index.html: data ' + ('updated' if sync() else 'already current'))
