#!/usr/bin/env python3
"""Make it yours decks (Design handoff, 4 Dec 2026): the 16 shirt colours with their preset inks, and the deck data.

Eric approved the "Make It Yours Decks" test on 4 Dec 2026: every shirt line as a stacked deck on /custom/, any of 16
Comfort Colors 1717 colours for any design, the inks preset by the shirt colour (the buyer does not pick inks).

  Scheme A  navy ink, red accent      the twelve bright shirts
  Scheme B  white ink, red accent     Black, True Navy, Graphite
  Scheme C  white ink, navy accent    Red
  Signature Series and Certified-ish print black on scheme A shirts, white on B and C.

This tool writes two blocks in custom/index.html:
  id="custom-data"   the tee colours become the 16 (cap colours untouched); "gone" maps each retired tee colour to the
                     nearest of the 16, so old links still open on a sensible colour.
  id="decks-data"    the deck: colours, schemes, lines and designs (tools/miy_decks_designs.json, from the approved test).
The art is in custom/deck/ (from the test's packs: single-ink art with an alpha channel, recoloured in the browser).
Then tools/custom_hats.py refreshes the hats page's copy of the cap colours.

Usage: tools/miy_decks.py
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
PAGE = os.path.join(ROOT, 'custom', 'index.html')

# slug (the page's and the order job's own), Comfort Colors name, Printful swatch, scheme, tone for the flag suggestion
COLOURS = [('aqua', 'Chalky Mint', '#a1f2dc', 'A', 'cool'), ('mustard', 'Mustard', '#ffbc5a', 'A', 'warm'),
           ('lagoon-blue', 'Lagoon Blue', '#92dedb', 'A', 'cool'), ('neon-lemon', 'Neon Lemon', '#efff99', 'A', 'warm'),
           ('mint', 'Island Reef', '#b8ffca', 'A', 'cool'), ('lavender', 'Orchid', '#ead3f2', 'A', 'cool'),
           ('pink', 'Blossom', '#ffd6e1', 'A', 'warm'), ('butter', 'Butter', '#ffe09e', 'A', 'warm'),
           ('light-blue', 'Chambray', '#d9f3ff', 'A', 'cool'), ('ivory', 'Ivory', '#fff4d9', 'A', 'neutral'),
           ('sage', 'Bay', '#b8bfab', 'A', 'cool'), ('white', 'White', '#ffffff', 'A', 'neutral'),
           ('red', 'Red', '#bb1035', 'C', 'warm'), ('black', 'Black', '#1b1b1c', 'B', 'neutral'),
           ('true-navy', 'True Navy', '#1e2c4a', 'B', 'cool'), ('graphite', 'Graphite', '#3e3737', 'B', 'neutral')]
SCHEMES = {'A': dict(ink='#102A54', acc='#DA291C', rule='rgba(16,42,84,.28)', mark='deck/mark-a.webp', tag='deck/tag-a.webp', label='navy ink, red accent'),
           'B': dict(ink='#FFFFFF', acc='#DA291C', rule='rgba(255,255,255,.25)', mark='deck/mark-b.webp', tag='deck/tag-b.webp', label='white ink, red accent'),
           'C': dict(ink='#FFFFFF', acc='#102A54', rule='rgba(255,255,255,.3)', mark='deck/mark-c.webp', tag='deck/tag-c.webp', label='white ink, navy accent')}
# Signature Series first; the two lines that are not dive-themed last (Eric, 19 Nov)
LINES = [('sig', 'Signature Series', 'Back print shown. The chest flag and sleeve mark stay as they are today.'),
         ('cert', 'Certified-ish', 'Back print shown.'),
         ('si', 'Surface Interval', 'Front and back shown. Names print as typed.'),
         ('ow', 'Off-World Hunt Club', 'Back print shown.'),
         ('n73', '1N73LL1G3NC3', 'Keeps its own colours: light art on bright shirts, dark art on dark shirts.')]
CDN = 'https://cdn.shopify.com/s/files/1/0787/3350/8794/files/'


def catalog_refs(designs):
    """Builder slug → the HD catalog mockups of that design as the shop sells it (tools/mockups_hd_manifest.json):
    {'l': base, 'd': base} for the light and dark editions; a view is CDN + base + '-front|back|side.webp'."""
    man = json.load(open(os.path.join(HERE, 'mockups_hd_manifest.json'))); out = {}
    ed = {'plates': 'l', 'dark': 'd', 'certifiedish': 'l', 'certifiedish-dark': 'd', 'offworld': 'l', 'offworld-dark': 'd', 'n73': 'l'}
    si = {d['c'].lower(): 'si-' + d['c'].lower() for d in designs['si']}
    for key, v in man.items():
        page, line, slug = key.split('|')
        if page.startswith('organic/'): continue
        f = v['files']; base = f['front'][:-len('-front.webp')]
        if not (f['front'] == base + '-front.webp' and f['back'] == base + '-back.webp' and f['side'] == base + '-side.webp'): continue
        if line.startswith('aquatic-'):
            m = re.match(r'ac-([a-z]\d\d)-', slug)
            if m and m.group(1) in si: out.setdefault(si[m.group(1)], {})['d'] = base
        elif line in ed: out.setdefault(slug, {})[ed[line]] = base
    return out


BLOCK = lambda i: re.compile(r'(<script type="application/json" id="%s">)(.*?)(</script>)' % i, re.S)


def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def main():
    s = open(PAGE, encoding='utf-8').read()
    m = BLOCK('custom-data').search(s); d = json.loads(m.group(2))
    old = {c['slug']: c for c in d['colours']}
    new = {sl: dict(slug=sl, name=n, hex=hx, tone=t, sch=sch, tee=True, ord=i, **({'dark': True} if sch != 'A' else {}))
           for i, (sl, n, hx, sch, t) in enumerate(COLOURS)}
    out = []
    for c in d['colours']:                       # caps keep their own entries, order and swatches
        if c.get('cap'):
            c = {k: v for k, v in c.items() if k not in ('tee', 'thex', 'tname', 'sch', 'ord')}
            if c['slug'] in new:                  # a colour both products have: the cap's swatch stays, the tee's rides along
                t = new.pop(c['slug']); c.update(tee=True, thex=t['hex'], tname=t['name'], sch=t['sch'], ord=t['ord'])
            out.append(c)
    out = sorted(new.values(), key=lambda c: c['ord']) + out
    tees = [c for c in out if c.get('tee')]
    assert len(tees) == 16, len(tees)
    near = lambda hx: min(tees, key=lambda c: sum((a - b) ** 2 for a, b in zip(rgb(hx), rgb(c.get('thex') or c['hex']))))['slug']
    gone = dict(d.get('gone') or {})
    for sl, c in old.items():
        was_tee = not c.get('cap') or c.get('tee')
        if was_tee and not any(t['slug'] == sl for t in tees):
            gone[sl] = near(c.get('thex') or c['hex'])
    d['colours'] = out; d['gone'] = gone
    s = s[:m.start(2)] + json.dumps(d, separators=(',', ':'), ensure_ascii=False) + s[m.end(2):]

    designs = json.load(open(os.path.join(HERE, 'miy_decks_designs.json'), encoding='utf-8'))
    deck = dict(col=[[sl, n, hx, sch] for sl, n, hx, sch, _ in COLOURS], sch=SCHEMES, lines=LINES, data=designs, cdn=CDN, ref=catalog_refs(designs))
    js = json.dumps(deck, separators=(',', ':'), ensure_ascii=False).replace('</', '<\\/')
    m2 = BLOCK('decks-data').search(s)
    if not m2: sys.exit('custom/index.html: no decks-data block')
    s = s[:m2.start(2)] + js + s[m2.end(2):]
    open(PAGE, 'w', encoding='utf-8').write(s)
    import custom_hats; custom_hats.sync()
    print('16 tee colours; retired → nearest:', ', '.join(f'{k}→{v}' for k, v in sorted(gone.items())))
    print({k: len(v) for k, v in designs.items()})


if __name__ == '__main__':
    sys.path.insert(0, HERE); main()
