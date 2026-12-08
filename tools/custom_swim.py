#!/usr/bin/env python3
"""The custom swim shirts page, /custom/swim-shirts/ (7 Dec 2026).

Eric: "Let's create a custom page for the swim shirts under custom. Choose a color set, colorways are set, you choose
your design and cut."

  colour sets  the 28 the rash guard line already uses: 14 colours, each Light (pastel body, deeper sleeves) or Dark.
               Read from tools/rashguards.json (hex, sleeve hex, the shop photos and handles per cut).
  designs      the 14 Signature Series site plates (custom/index.html's custom-data: name, place, flag, coordinates).
  cuts         the line's five, at the catalog price + $5 (ADD), the same rule as the custom tee.

The shell (head, status flag, nav, footer, CSS) is copied from custom/hats/index.html on every run, so the shared tools
keep it in step. The page's script is js/ds-custom-swim.js. Add to cart uses the Shopify product "Make it yours — custom
swim shirt" (handle make-it-yours-swim-shirt, product 10515086016698, SKUs DS-MYR-<CUT>-<size>); VARIANT0 + 32768 * n is
the variant id of the n-th SKU in CUTS order (checked against Shopify when the product was made, 7 Dec 2026).

  tools/custom_swim.py      # (re)build custom/swim-shirts/index.html, then run tools/bust.py
"""
import hashlib, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape
ADD = 5
VARIANT0, STEP = 51377485185210, 32768
BIG = ['XS', 'S', 'M', 'L', 'XL', '2XL', '3XL']
# key, name, sizes, catalog price, catalog prices that differ by size, how the page words the upcharge
CUTS = [
    ('mls', 'Men’s long sleeve', BIG, 69, {'2XL': 72, '3XL': 75}, '${a} in 2XL · ${b} in 3XL'),
    ('wls', 'Women’s long sleeve', BIG, 69, {'2XL': 72, '3XL': 75}, '${a} in 2XL · ${b} in 3XL'),
    ('mss', 'Men’s short sleeve', ['2XS'] + BIG + ['4XL', '5XL', '6XL'], 62, {'2XL': 64, '3XL': 66, '4XL': 68, '5XL': 70, '6XL': 72},
     '$2 more for each size above XL'),
    ('yth', 'Youth long sleeve', ['8', '10', '12', '14', '16', '18', '20'], 45, {}, ''),
    ('kid', 'Kids long sleeve', ['2T', '3T', '4T', '5T', '6', '6X', '7'], 39, {}, ''),
]
ORDER = ['black-bart', 'bridge-span-14', 'blue-grotto', 'blue-water-park', 'dampier-strait', 'bali', 'rainbow-river', 'navy-llcat',
         'dive-land-park', 'thurmond-dam', 'thistlegorm', 'somosomo-strait', 'rainbow-reef', 'vuna-reef']
PAGE = os.path.join(ROOT, 'custom', 'swim-shirts', 'index.html')
KIND = ('<nav class="kind" aria-label="Shirts, hats or swim shirts">'
        '<a href="/custom/"{s} data-umami-event="custom-kind" data-umami-event-kind="shirts"><b>Custom shirts</b><span>Comfort Colors tee · from $47</span></a>'
        '<a href="/custom/hats/"{h} data-umami-event="custom-kind" data-umami-event-kind="hats"><b>Custom hats</b><span>Flexfit fitted cap · from $40</span></a>'
        '<a href="/custom/swim-shirts/"{w} data-umami-event="custom-kind" data-umami-event-kind="swim-shirts"><b>Custom swim shirts</b><span>Rash guard, five cuts · from $44</span></a></nav>')
KIND_CSS = '.kind{grid-template-columns:repeat(3,minmax(0,1fr))}@media (max-width:640px){.kind{grid-template-columns:minmax(0,1fr)}}'


def kind(cur):
    on = ' aria-current="page"'
    return KIND.format(s=on if cur == 's' else '', h=on if cur == 'h' else '', w=on if cur == 'w' else '')


def ver(rel):
    return hashlib.sha1(open(os.path.join(ROOT, rel), 'rb').read()).hexdigest()[:8]


def data():
    shirts = open(os.path.join(ROOT, 'custom', 'index.html'), encoding='utf-8').read()
    plates = {p['slug']: p for p in json.loads(re.search(r'id="custom-data">(.*?)</script>', shirts, re.S).group(1))['plates']}
    pal = json.load(open(os.path.join(ROOT, 'tools', 'data', 'rg_palettes.json'), encoding='utf-8'))['sets']   # the print files' own colours
    sets = []
    for e in json.load(open(os.path.join(ROOT, 'tools', 'rashguards.json'), encoding='utf-8'))['items']:
        sets.append(dict(site=e['site'], tone=e['tone'], name=e['colour'].replace('-', ' ').capitalize(), hex=pal[e['site']][e['tone']]['body'], sleeve=pal[e['site']][e['tone']]['sleeve'], ink=pal[e['site']][e['tone']]['ink'],
                         media={k: v['media'][:2] for k, v in e['styles'].items()}, handles={k: v['handle'] for k, v in e['styles'].items()}))
    cuts, n = [], 0
    for k, name, sizes, base, ups, word in CUTS:
        zs = []
        for z in sizes:
            zs.append([z, ups.get(z, base) + ADD, VARIANT0 + STEP * n]); n += 1
        up = word.replace('${a}', '$' + str(ups.get('2XL', 0) + ADD)).replace('${b}', '$' + str(ups.get('3XL', 0) + ADD))
        cuts.append(dict(k=k, name=name, price=base + ADD, range=f'{sizes[0]}–{sizes[-1]}', up=up, sizes=zs))
    v = {s: ver(f'custom/art/{s}.webp') for s in ORDER + ['ds-mark']}
    return dict(add=ADD, art='/custom/art/', order=ORDER, av=v, cuts=cuts, sets=sets,
                plates=[{k: plates[s][k] for k in ('slug', 'name', 'place', 'flag', 'coords', 'w', 'h')} for s in ORDER])


CSS = KIND_CSS + '''
.sw i{border-radius:3px;aspect-ratio:4/3}
.sw.on i{box-shadow:inset 0 0 0 3px var(--paper),0 0 0 2px var(--ink)}
.swatches{grid-template-columns:repeat(auto-fill,minmax(78px,1fr))}
#cuts{grid-template-columns:repeat(auto-fill,minmax(132px,1fr))}
#cuts .chip{display:flex;flex-direction:column;gap:5px;align-items:center;text-transform:none;letter-spacing:.01em;font-family:var(--f-body);font-size:.95rem}
#cuts .chip b{font:500 var(--s-1)/1 var(--f-data)}
.refs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.refs figure{margin:0;display:flex;flex-direction:column;gap:6px;min-width:0}
.refs a{display:block;border:1px solid var(--rule);border-radius:3px;overflow:hidden;background:#0E1B33;line-height:0}
.refs img{width:100%;height:auto;aspect-ratio:1;object-fit:cover;display:block}
.refs figcaption{font-size:var(--s-1);color:var(--muted);line-height:1.35}
.refs figcaption b{display:block;font:500 .68rem/1.3 var(--f-data);letter-spacing:.06em;text-transform:uppercase;color:var(--ink)}
.same{font-size:var(--s-1);padding:12px 14px;border:1.5px solid var(--ink);border-radius:3px;background:var(--panel);color:var(--text)}
.same a{font-weight:700;color:var(--ink)}
#tone{flex:none;max-width:none}
#shirt .mock-label{font-family:var(--f-data);font-size:15px;letter-spacing:.08em;text-transform:uppercase;fill:var(--muted)}
.btn[disabled]{opacity:.5;cursor:not-allowed}
.steps3{display:grid;gap:8px;font-size:var(--s-1);color:var(--on-deep-muted);border-left:1.5px solid rgba(255,255,255,.25);padding-left:16px}
.steps3 b{color:var(--on-deep);font-weight:500}
@media (max-width:860px){.steps3{border-left:0;padding-left:0}}
'''

INTRO = '''<div class="deep intro-band">
  <div class="wrap intro">
    <div class="intro-copy">
      <p class="eyebrow" style="color:var(--on-deep-muted)">Make it yours</p>
      <h1>Custom swim shirts</h1>
      <p class="lede">Choose a colour set, put any of our dive sites on the chest, and pick the cut that fits.</p>
      <p>The colour sets are ours and they are fixed: the fourteen colours of the Signature Series rash guards, each as Light or Dark. What you choose is the pairing. A custom swim shirt is the regular rash guard price <strong>plus $5</strong>: from <strong>$44</strong> for kids to <strong>$74</strong> for the long sleeves. Each one is printed all over, to order.</p>
      <a class="back" href="/rash-guards/" data-umami-event="custom-back">&larr; Back to the rash guards</a>
    </div>
    <div class="steps3" aria-label="How it works">
      <p><b>Colour set</b>: 14 colours, Light (pastel body, deeper sleeves) or Dark (the other way round). The two colours of a set always go together.</p>
      <p><b>Design</b>: one of the 14 Signature Series site plates across the chest, with the site&rsquo;s coordinates, name and flag on the sleeves and the Doolittle Scuba lockup on the back.</p>
      <p><b>Cut</b>: men&rsquo;s long sleeve, women&rsquo;s long sleeve, men&rsquo;s short sleeve, youth or kids.</p>
      <p><b>Made for you</b>: we lay out the print for your pairing by hand before it goes to press, so allow a few extra days.</p>
    </div>
  </div>
</div>
'''

MAIN = '''<main class="wrap">
  {kind}
  <div class="builder" id="builder">
    <section class="stage" aria-label="Swim shirt preview">
      <div class="stage-top">
        <div class="seg" id="view" role="group" aria-label="Show the front or the back"><button type="button" class="on" data-view="front" aria-pressed="true">Front</button><button type="button" data-view="back" aria-pressed="false">Back</button></div>
        <span class="swatch-name" id="sw-name"></span>
      </div>
      <div class="tee-wrap"><svg id="shirt" viewBox="0 0 1000 1060" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" role="img" aria-label="Swim shirt illustration"></svg></div>
      <p class="stage-note">This is an illustration of your choices: the two colours of the set and where the design sits. It is not the print file. The photos below are our own rash guards in the same cut, one in your colour set and one with your design.</p>
      <div class="refs">
        <figure id="ref-set"><a href="#" target="_blank" rel="noopener" data-umami-event="custom-swim-ref" data-umami-event-ref="set"><img alt="" width="640" height="640" loading="lazy"></a><figcaption></figcaption></figure>
        <figure id="ref-design"><a href="#" target="_blank" rel="noopener" data-umami-event="custom-swim-ref" data-umami-event-ref="design"><img alt="" width="640" height="640" loading="lazy"></a><figcaption></figcaption></figure>
      </div>
      <div class="stage-actions">
        <button type="button" class="btn quiet" id="copy-link" data-umami-event="custom-copy-link">Copy a link to this shirt</button>
        <span class="status" id="link-status" role="status" aria-live="polite"></span>
      </div>
    </section>

    <section class="panel" aria-label="Your choices">
      <div class="step" id="st-set">
        <div class="step-h"><span class="n"></span><h2>Colour set</h2><span class="sub" id="set-sub"></span></div>
        <div class="seg" id="tone" role="group" aria-label="Light or Dark sets" style="max-width:none"><button type="button" data-tone="light" aria-pressed="false">Light</button><button type="button" data-tone="dark" aria-pressed="false">Dark</button></div>
        <div class="swatches" id="sets"></div>
        <p class="hint">Each swatch shows the body colour with the sleeve colour in the corner. The sets are fixed, so the print always reads cleanly on its colours.</p>
      </div>

      <div class="step" id="st-design">
        <div class="step-h"><span class="n"></span><h2>Design</h2><span class="sub" id="design-sub"></span></div>
        <div class="dgrid" id="designs"></div>
      </div>

      <div class="step" id="st-cut">
        <div class="step-h"><span class="n"></span><h2>Cut</h2><span class="sub" id="cut-sub"></span></div>
        <div class="opts" id="cuts"></div>
      </div>

      <div class="step" id="st-order">
        <div class="step-h"><span class="n"></span><h2>Sizes, and the order</h2></div>
        <div class="price" id="price" aria-live="polite"><span class="each" id="price-each"></span><span class="why" id="price-why"></span><span class="total" id="price-total"></span></div>
        <div class="sizes" id="sizes"></div>
        <p class="same" id="same" hidden><span></span><a href="#" data-umami-event="custom-swim-catalog">open it in the shop &rarr;</a></p>
        <details><summary class="lbl" style="cursor:pointer">What goes on the order</summary><pre class="summary" id="summary"></pre></details>
        <div class="req"><div class="go"><button class="btn" type="button" id="buy-now" data-umami-event="custom-swim-buy">Add to cart</button><p class="status" role="status" aria-live="polite" id="form-status"></p></div></div>
        <p class="fine">Custom swim shirts are made for one buyer, so they can&rsquo;t be returned for a change of mind; if we get it wrong, we remake it. We lay out each pairing by hand, so allow a few extra days before it ships. Size charts are on each rash guard&rsquo;s page in the shop. Questions first? <a href="mailto:shop@doolittlescuba.com?subject=Custom%20swim%20shirt" data-umami-event="contact" data-umami-event-via="email">shop@doolittlescuba.com</a>. Artwork &copy; 2026 Doolittle Scuba L.L.C.</p>
      </div>
    </section>
  </div>
</main>
'''


def build():
    h = open(os.path.join(ROOT, 'custom', 'hats', 'index.html'), encoding='utf-8').read()
    title = 'Custom swim shirts · Make it yours · Doolittle Scuba'
    desc = ('Build your own Doolittle Scuba swim shirt: choose one of 28 colour sets, put any Signature Series dive site on the chest, '
            'and pick from five rash guard cuts. Printed all over, to order.')
    og = 'Choose a colour set, a dive site for the chest and a cut. Printed all over, to order.'
    h = re.sub(r'<title>.*?</title>', f'<title>{E(title)}</title>', h, count=1, flags=re.S)
    h = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + E(desc), h, count=1)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(title), h, count=1)
    h = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + E(og), h, count=1)
    h = h.replace('https://doolittlescuba.com/custom/hats/', 'https://doolittlescuba.com/custom/swim-shirts/')
    h = h.replace('<body data-product="cap" data-base="../">', '<body data-product="swim">', 1)
    h = h.replace('</style>', CSS + '</style>', 1)
    a, b = h.index('<div class="deep intro-band">'), h.index('<main')
    h = h[:a] + INTRO + h[b:]
    a, b = h.index('<main'), h.index('</main>') + len('</main>')
    h = h[:a] + MAIN.replace('{kind}', kind('w')).rstrip('\n') + h[b:]
    js = json.dumps(data(), separators=(',', ':'), ensure_ascii=False)
    a = h.index('<script type="application/json" id="custom-data">')
    b = h.index('</script>', h.index('<script src="/js/ds-custom.js')) + len('</script>')
    h = h[:a] + f'<script type="application/json" id="swim-data">{js}</script>\n<script src="/js/ds-custom-swim.js"></script>' + h[b:]
    os.makedirs(os.path.dirname(PAGE), exist_ok=True)
    old = open(PAGE, encoding='utf-8').read() if os.path.isfile(PAGE) else ''
    open(PAGE, 'w', encoding='utf-8').write(h)
    return h != old


def link_cards():
    """The three-way card row on the custom shirts and custom hats pages."""
    out = []
    for rel, cur in (('custom/index.html', 's'), ('custom/hats/index.html', 'h')):
        p = os.path.join(ROOT, rel); h = open(p, encoding='utf-8').read()
        h2 = re.sub(r'<nav class="kind"[^>]*>.*?</nav>', lambda m: kind(cur), h, count=1, flags=re.S)
        if KIND_CSS not in h2: h2 = h2.replace('</style>', KIND_CSS + '\n</style>', 1)
        if h2 != h: open(p, 'w', encoding='utf-8').write(h2); out.append(rel)
    return out


if __name__ == '__main__':
    cards = link_cards()
    print('custom/swim-shirts/index.html: ' + ('rebuilt' if build() else 'already current'))
    if cards: print('card row updated on: ' + ', '.join(cards))
    import subprocess, sys
    subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'bust.py')], check=True)
