#!/usr/bin/env python3
"""Certified-ish on the site, any colour (Eric, 17 Dec 2026: "Certified-ish varied colors in sales and catalog however when
purchasing allow for any of the 16 colors"; one listing per design, the Dark listings archived and redirected).

Patches in place (idempotent):
  certified-ish/index.html  each of the 20 shirt cards shows its listing's lead colour and the new Printful mockups
                            (ci-any/media.json, from the shop); the 20 Certified-ish Dark cards and their tab go; the hero
                            swatches show the 16 colours; the copy says any of 16.
  index.html                the Certified-ish line copy; the "dark line" link goes.
  js/deck.js                the Certified-ish card specs (chest logo, any of 16, inks by colour); the dark line leaves the list.
Then run tools/catalog_map.py (cart map: Colour x Size), tools/site_counts.py and tools/bust.py.

  tools/ci_any_site.py
"""
import os, re, json, html as H
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
ANY = json.load(open(os.path.join(HERE, 'certifiedish_any.json'), encoding='utf-8'))
MEDIA = json.load(open(os.path.join(ROOT, 'ci-any', 'media.json')))
COL = {c['slug']: c for c in ANY['colours']}
BY_CODE = {d['code']: d for d in ANY['designs']}
e = H.escape


def card(m):
    fig = m.group(0)
    code = re.search(r'data-code="([A-Z]+)"', fig).group(1)
    d = BY_CODE[code]; c = COL[d['lead']]; md = MEDIA[code]; name = d['name']; cl = c['name']
    fig = re.sub(r'data-colour="[^"]*"', f'data-colour="{cl}"', fig, count=1)
    fig = re.sub(r'data-hex="[^"]*"', f'data-hex="{c["hex"].upper()}"', fig, count=1)
    fig = re.sub(r'(data-custom="/custom/#colour=)[a-z-]+', r'\g<1>' + d['lead'], fig, count=1)
    fig = re.sub(r'data-sleeve="[^"]*"', f'data-sleeve="{md["side"]}"', fig, count=1)
    fig = re.sub(r'data-front="[^"]*"', f'data-front="{md["front"]}"', fig, count=1)
    fig = re.sub(r'data-back="[^"]*"', f'data-back="{md["back"]}"', fig, count=1)
    fig = re.sub(r'data-cap="[^"]*"', f'data-cap="{e(name)} · shown on {cl} · any of 16 colours · Comfort Colors 1717 · Printful mockup"', fig, count=1)
    fig = re.sub(r'aria-label="Open mockup: [^"]*"', f'aria-label="Open mockup: {e(name)} shirt, {cl.lower()}"', fig, count=1)
    fig = re.sub(r'<img src="[^"]*"', f'<img src="{md["back"]}?width=600"', fig, count=1)
    fig = re.sub(r'(<img [^>]*alt=")[^"]*"', r'\g<1>' + f'{e(name)} Certified-ish shirt in {cl.lower()}, mockup: the full design on the back"', fig, count=1)
    fig = re.sub(r'<span class="dz-s">[^<]*</span>', f'<span class="dz-s">{cl} · any of 16 colours</span>', fig, count=1)
    return fig


def page():
    p = os.path.join(ROOT, 'certified-ish', 'index.html'); h = open(p, encoding='utf-8').read(); h0 = h
    h = re.sub(r'<figure class="sh" data-line="certifiedish-dark".*?</figure>', '', h, flags=re.S)
    h = re.sub(r'<figure class="sh" data-line="certifiedish" .*?</figure>', card, h, flags=re.S)
    h = re.sub(r'\s*<a class="btn ghost" data-umami-event="hero-dark" href="#certifiedish-dark">The dark line</a>', '', h)
    sw = ''.join(f'<li style="--sw:{c["hex"].upper()}"><i></i>{e(c["name"])}</li>' for c in ANY['colours'])
    h = re.sub(r'(<ul class="swatches" aria-label="Garment colours">).*?(</ul>)', r'\g<1>' + sw + r'\g<2>', h, count=1, flags=re.S)
    h = h.replace('Twenty Certified-ish backs on the tee they ship on, and the same twenty again in white ink on a dark one.',
                  'Twenty Certified-ish backs, each shown on a different colour; every one comes in any of the sixteen. Black ink on the light shirts, white on the dark ones and on Red.')
    h = h.replace('Mockups, one garment colour each way; the final run may add or swap a colour.',
                  'Mockups, each on one of the sixteen colours; pick any of them when you order.')
    h = h.replace('lines:[["certifiedish", "Light tees"], ["certifiedish-dark", "Dark tees"]]', 'lines:[["certifiedish", "Any of 16 colours"]]')
    h = h.replace('lines:[["certifiedish", "Any of 16 colours"]], contact:', 'lines:[["certifiedish", "Any of 16 colours"]], footNote:\'shown on one colour each &middot; any of the 16 &middot; Comfort Colors 1717\', contact:')
    if h != h0: open(p, 'w', encoding='utf-8').write(h)
    left = h.count('certifiedish-dark'); print('certified-ish/index.html', 'changed' if h != h0 else 'unchanged', '· dark refs left:', left)


def home():
    p = os.path.join(ROOT, 'index.html'); h = open(p, encoding='utf-8').read(); h0 = h
    h = h.replace('Night Diver labels everything that is watching you. Black ink on a light tee, or white ink on a dark one.</p>',
                  'Night Diver labels everything that is watching you. Any design on any of sixteen shirt colours.</p>')
    h = re.sub(r'<a class="txt" href="/certified-ish/#certifiedish-dark"[^>]*>The dark line &rarr;</a>', '', h)
    if h != h0: open(p, 'w', encoding='utf-8').write(h)
    print('index.html', 'changed' if h != h0 else 'unchanged', '· dark refs left:', h.count('certifiedish-dark'))


def images_map():
    """tools/printful_images.json is what tools/bust.py puts back over the cards: point the Certified-ish cards at the new
    mockups and drop the dark line."""
    p = os.path.join(HERE, 'printful_images.json'); m = json.load(open(p, encoding='utf-8')); n0 = len(m)
    slug_code = {}
    h = open(os.path.join(ROOT, 'certified-ish', 'index.html'), encoding='utf-8').read()
    for sl, code in re.findall(r'data-line="certifiedish" data-slug="([a-z-]+)" data-code="([A-Z]+)"', h): slug_code[sl] = code
    for k in list(m):
        pg, line, slug = k.split('|')
        if line == 'certifiedish-dark': del m[k]; continue
        if line == 'certifiedish' and slug in slug_code:
            md = MEDIA[slug_code[slug]]
            m[k] = {'data-back': md['back'], 'data-front': md['front'], 'data-sleeve': md['side'], 'src': md['back'] + '?width=600'}
    json.dump(m, open(p, 'w'), indent=1, sort_keys=True)
    print('tools/printful_images.json', n0, '->', len(m), 'entries')


def deck():
    p = os.path.join(ROOT, 'js', 'deck.js'); s = open(p, encoding='utf-8').read(); s0 = s
    s = s.replace("['certifiedish','Certified-ish'],['certifiedish-dark','Certified-ish Dark'],", "['certifiedish','Certified-ish'],")
    old = "[['Back','The full Certified-ish diagram, printed full size'],['Mark','DS mark along the sleeve · the shark stays on the Signature Series'],['Shirt',sw],['Ink',it.line==='certifiedish-dark'?'Water-based white, printed to order · the DS mark in white and red':'Water-based black, printed to order'],['Price',DS.teePriceLine(it.line)]]"
    new = ("[['Back','The full Certified-ish diagram, printed full size'],['Chest','The “Certified Diver -ish” logo, left chest'],['Mark','DS mark along the sleeve · the shark stays on the Signature Series'],"
           "['Shirt',sw+' · or any of the 16 colours'],['Ink','Water-based, set by the colour: black on the light shirts, white on Black, True Navy and Graphite, white and navy on Red'],['Price',DS.teePriceLine(it.line)]]")
    s = s.replace(old, new)
    s = s.replace(":it.line==='certifiedish-dark'?'Front · mockup, DS mark along the sleeve in white and red':'Front · mockup, DS mark along the sleeve'); }",
                  ":it.line==='certifiedish-dark'?'Front · mockup, DS mark along the sleeve in white and red':it.line==='certifiedish'?'Front · mockup, the “Certified Diver -ish” logo on the chest':'Front · mockup, DS mark along the sleeve'); }")
    # spine markers: Certified-ish cards now span light and dark shirts, so sun or moon follows the card's colour
    s = s.replace("else if(/^(plates|certifiedish|offworld|rg-light)$/.test(l)) t='l';\n    else if(l==='n73'||",
                  "else if(/^(plates|offworld|rg-light)$/.test(l)) t='l';\n    else if(l==='n73'||l==='certifiedish'||")
    s = s.replace("footNote:'one garment colour each &middot; Comfort Colors 1717',", "footNote:o.footNote||'one garment colour each &middot; Comfort Colors 1717',")
    if s != s0: open(p, 'w', encoding='utf-8').write(s)
    print('js/deck.js', 'changed' if s != s0 else 'unchanged')


if __name__ == '__main__':
    page(); home(); deck(); images_map()
