#!/usr/bin/env python3
"""js/light-index.js: which shop pictures have a light copy in img/light/cdn/ (23 Dec 2026).

The light shop theme (assets/ds-light.js) loads this list, so a visitor's browser asks for a light copy only where there is
one. Each file name is kept as a 32-bit FNV-1a hash, base64. Run it after adding or removing pictures in img/light/cdn/.
"""
import base64, os, struct
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def fnv(s):
    h = 0x811c9dc5
    for c in s.encode('ascii'): h = ((h ^ c) * 0x01000193) & 0xffffffff
    return h


names = sorted(f[:-5] for f in os.listdir(os.path.join(ROOT, 'img/light/cdn')) if f.endswith('.webp'))
hs = sorted({fnv(n) for n in names})
with open(os.path.join(ROOT, 'js/light-index.js'), 'w') as f:
    f.write('/* made by tools/light_index.py */window.DS_LIGHT="' + base64.b64encode(struct.pack(f'<{len(hs)}I', *hs)).decode() + '";\n')
print(len(names), 'light shop pictures listed')
