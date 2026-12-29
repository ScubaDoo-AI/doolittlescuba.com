#!/usr/bin/env python3
"""The blankets and pillows page, /blankets-pillows/ (Eric, 8 Dec 2026: "Can everything that is live on the shop be
updated to doolittlescuba.com?"; the audit that day found 45 of the 48 woven products missing from the site).

The woven line (2 Dec 2026): twelve house designs, each as a woven blanket (three sizes), two woven pillows (A and B)
and the set of all three. Shopify: tag woven-home, collection woven-home; design:ds-NN ties a design's four products.
The list is tools/woven.json, read from the shop's Storefront feed: design, name, kind (blanket / pillow / set), handle,
cart stem (js/catalog.json), lowest and highest price, the product copy's hook and its next sentence, the image files.

Each card carries data-buy = its cart stem, so js/cart.js adds the picker (the blanket's three sizes) under the caption.
Copy comes from the product descriptions (Eric, Dec 2026: accurate, unique per product, "we", a little dry).
Set shipping line as on the shop (5 Dec 2026): "Bought on its own, the set ships free in the continental US."

The shell is copied from stickers/index.html, as tools/towels_page.py and tools/body_pillows_page.py do.

  tools/woven_page.py      # (re)build blankets-pillows/index.html, then tools/site_nav.py, tools/search_extra.py, tools/bust.py
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOP = 'https://shop.doolittlescuba.com'
CDN = 'https://cdn.shopify.com/s/files/1/0787/3350/8794/files/'
WOVEN = json.load(open(os.path.join(ROOT, 'tools', 'woven.json'), encoding='utf-8'))
# 11 Dec 2026 (Eric: "Add to shop and site as coming soon"): the map blankets, tools/woven_maps.json. Blanket only, three
# sizes, seven yarn colours. On sale since 22 Dec 2026 (Eric: "All pirate woven maps should be live"): "live": true gives
# the card its shop link and data-buy = its cart stem (H-<handle>, js/catalog.json) for the size picker; false = Coming soon.
# Six maps, not two (Eric, 22 Dec 2026: "truly 6 different treasure maps one per size per design"): one card per size, locked to
# it with data-buy-opt. Images img/woven/maps/<img>-woven|-bed(-t).webp, from the shop's own photos of each size.
MAPS = json.load(open(os.path.join(ROOT, 'tools', 'woven_maps.json'), encoding='utf-8'))
# 20 Dec 2026 (Eric, 19 Dec: "Then move all to active for sale"; 20 Dec: "Next 5" = add the mazes to the site): the maze
# blankets, tools/woven_mazes.json, DS-MAZE-01 to 08. Live in the shop (Online Store + Headless), so each card carries
# data-buy = its cart stem (H-<handle>, js/catalog.json) for the size picker. Images img/woven/mazes/<img>-woven|-art(-t).webp:
# the 50 x 60 in print file on a navy card, the woven one at 12 threads per inch in the file's yarn colours.
MAZES = json.load(open(os.path.join(ROOT, 'tools', 'woven_mazes.json'), encoding='utf-8'))
E = html.escape


def money(x):
    return '$' + (f'{x:.2f}'.rstrip('0').rstrip('.') if x != int(x) else str(int(x)))


def img(f, w):
    return f'{CDN}{f}&width={w}' if '?' in f else f'{CDN}{f}?width={w}'


def label(p):
    return {'blanket': 'Blanket', 'pillow': f'Pillow {p["ab"].upper()}', 'set': 'The set'}[p['kind']]


def card(p):
    slug = re.sub(r'[^a-z0-9]+', '-', f'{p["name"]} {label(p)}'.lower()).strip('-')
    code = f'{p["design"].upper()}-{ {"blanket": "BLK", "pillow": "PIL" + p["ab"].upper(), "set": "SET"}[p["kind"]] }'
    what = {'blanket': 'woven blanket', 'pillow': f'woven pillow {p["ab"].upper()}', 'set': 'woven set: blanket and two pillows'}[p['kind']]
    size = {'blanket': '37 × 52, 50 × 60 or 60 × 80 in', 'pillow': '17 × 18 in', 'set': '50 × 60 in blanket, two 17 × 18 in pillows'}[p['kind']]
    pr = ('from ' if p['max'] > p['min'] else '') + money(p['min'])
    back = f' data-back="{img(p["img"][1], 1600)}"' if len(p['img']) > 1 else ''
    flip = ('<span class="sh-flip" role="group" aria-label="Show the woven preview or the artwork"><button type="button" class="on" data-side="front" aria-pressed="true">Woven</button>'
            '<button type="button" data-side="back" aria-pressed="false">Artwork</button></span>') if back else ''
    # the blanket's hook is the design's heading line, so its card carries only the description
    line = p['what'] if p['kind'] == 'blanket' else (p['hook'] + ' ' + p['what']).strip()
    return (f'<figure class="sh wv" id="d-{slug}" data-kind="woven" data-line="woven" data-slug="{slug}" data-code="{code}" data-price="{money(p["min"])}" data-buy="{E(p["stem"])}">'
            f'<button type="button" class="sh-img" data-front="{img(p["img"][0], 1600)}"{back} data-cap="{E(p["name"])} {what} · {size} · {pr}" '
            f'data-umami-event="woven-open" data-umami-event-woven="{code}">'
            f'<img src="{img(p["img"][0], 700)}" width="700" height="700" loading="lazy" decoding="async" draggable="false" alt="{E(p["alt"][0])}"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{label(p)}</span><span class="mono wv-code">{size.split(",")[0] if p["kind"] != "blanket" else "3 sizes"}</span></span>'
            f'<span class="dz-s">{E(line)}</span>'
            f'<span class="wv-buy"><span class="price">{pr}</span><a class="txt" href="{SHOP}/products/{p["handle"]}" data-umami-event="woven-shop" data-umami-event-woven="{code}">In the shop &rarr;</a></span>'
            f'{flip}</figcaption></figure>')


def map_card(c, m):
    size = m['size'] + ' in'
    slug = re.sub(r'[^a-z0-9]+', '-', f'{c["name"]} {c["kind"]} blanket {m["size"].replace(" × ", "x")}'.lower()).strip('-')
    pr, code = money(m['price']), f'{c["code"]}-{m["size"].replace(" × ", "x")}'
    base = f'/img/woven/maps/{m["img"]}'
    buy = (f'<a class="txt" href="{SHOP}/products/{c["handle"]}?variant={m["variant"]}" data-umami-event="woven-shop" data-umami-event-woven="{code}">In the shop &rarr;</a>'
           if c.get('live') else '<span class="bp-soon">Coming soon</span>')
    stem = f' data-buy="{E(c["stem"])}" data-buy-opt="Sizes={E(m["opt"])}"' if c.get('live') else ''
    return (f'<figure class="sh wv" id="d-{slug}" data-kind="woven" data-line="woven-maps" data-slug="{slug}" data-code="{code}" data-price="{pr}"{stem}>'
            f'<button type="button" class="sh-img" data-front="{base}-woven.webp" data-back="{base}-bed.webp" '
            f'data-cap="{E(c["name"])} {c["kind"]} woven blanket · {size} · {pr}" '
            f'data-umami-event="woven-open" data-umami-event-woven="{code}">'
            f'<img src="{base}-woven-t.webp" width="700" height="700" loading="lazy" decoding="async" draggable="false" alt="{E(c["name"])} {c["kind"]} woven blanket, the {size} map"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(c["name"])}</span><span class="mono wv-code">{size}</span></span>'
            f'<span class="dz-s">{E(m["blurb"])}</span>'
            f'<span class="wv-buy"><span class="price">{pr}</span>{buy}</span>'
            '<span class="sh-flip" role="group" aria-label="Show the whole map or the blanket on a bed"><button type="button" class="on" data-side="front" aria-pressed="true">The map</button>'
            '<button type="button" data-side="back" aria-pressed="false">On a bed</button></span></figcaption></figure>')


def maze_card(c):
    slug = re.sub(r'[^a-z0-9]+', '-', f'{c["name"]} maze blanket'.lower()).strip('-')
    pr = 'from ' + money(c['min'])
    base = f'/img/woven/mazes/{c["img"]}'
    live = c.get('live')
    buy = (f'<a class="txt" href="{SHOP}/products/{c["handle"]}" data-umami-event="woven-shop" data-umami-event-woven="{c["code"]}">In the shop &rarr;</a>'
           if live else '<span class="bp-soon">Coming soon</span>')
    stem = f' data-buy="{E(c["stem"])}"' if live else ''
    return (f'<figure class="sh wv" id="d-{slug}" data-kind="woven" data-line="woven-mazes" data-slug="{slug}" data-code="{c["code"]}" data-price="{money(c["min"])}"{stem}>'
            f'<button type="button" class="sh-img" data-front="{base}-woven.webp" data-back="{base}-art.webp" '
            f'data-cap="{E(c["name"])} maze woven blanket · 37 × 52, 50 × 60 or 60 × 80 in · {pr}" '
            f'data-umami-event="woven-open" data-umami-event-woven="{c["code"]}">'
            f'<img src="{base}-woven-t.webp" width="700" height="700" loading="lazy" decoding="async" draggable="false" alt="{E(c["name"])} maze woven blanket, woven preview at 50 x 60 in"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(c["name"])}</span><span class="mono wv-code">{c["code"][-2:]} · 3 sizes</span></span>'
            f'<span class="dz-s">{E(c["blurb"])}</span>'
            f'<span class="wv-buy"><span class="price">{pr}</span>{buy}</span>'
            '<span class="sh-flip" role="group" aria-label="Show the woven preview or the artwork"><button type="button" class="on" data-side="front" aria-pressed="true">Woven</button>'
            '<button type="button" data-side="back" aria-pressed="false">Artwork</button></span></figcaption></figure>')


def mazes_block():
    if not MAZES:
        return ''
    live = sum(1 for c in MAZES if c.get('live'))
    state = 'In the shop now.' if live == len(MAZES) else 'Marked Coming soon until each one is released.'
    return (f'<div class="wv-set" id="wv-mazes"><h3>Maze blankets <span class="mono">{len(MAZES)} blankets</span></h3>'
            f'<p>A maze you can lie on. Enter at the top, find the one path down to the Doolittle Scuba octopus, then take the separate way back out: '
            f'no shortcuts, the exit only opens once you reach the octopus. Each size is its own maze, not a scaled copy, with bold lines and wide corridors '
            f'so it stays crisp in the weave. Blanket only, in the same three sizes. {state} Lost? <a href="/answers/#mazes" data-umami-event="woven-answers">The routes are here</a>, hidden until you tap.</p>'
            f'<div class="sh-grid wv-grid">{"".join(maze_card(c) for c in MAZES)}</div></div>')


def maps_block():
    if not MAPS:
        return ''
    live = sum(1 for c in MAPS if c.get('live'))
    state = ('In the shop now.' if live == len(MAPS) else
             'The first samples are still to come, so they are marked Coming soon until one passes.')
    return (f'<div class="wv-set" id="wv-maps"><h3>Map blankets <span class="mono">{sum(len(c["maps"]) for c in MAPS)} maps</span></h3>'
            f'<p>Treasure maps drawn like old sea charts and woven in seven yarn colours, of one warm-water island and one cold. Each size is its own map, not a scaled copy: a different coastline and a different trail to the X, so there are six to choose from. Blanket only. {state}</p>'
            f'<div class="sh-grid wv-grid wv-maps">{"".join(map_card(c, m) for c in MAPS for m in c["maps"])}</div></div>')


STYLE = '''<style>
/* Blankets and pillows: brand navy, four pieces to a design */
.hero .sheet img{width:100%;height:auto;display:block;border-radius:3px;border:1px solid rgba(255,255,255,.14)}
.wv-grid{grid-template-columns:repeat(4,minmax(0,1fr));gap:22px 18px;max-width:1120px}
@media (max-width:900px){.wv-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 12px}}
@media (min-width:901px){.wv-grid.wv-maps{grid-template-columns:repeat(3,minmax(0,1fr))}}
.wv .sh-img{aspect-ratio:1;border:1px solid #1B2C52;border-radius:8px;background:#0E1B33;box-shadow:0 10px 22px -18px rgba(18,42,85,.5)}
.wv .sh-img img{border-radius:7px;object-fit:cover}
.wv-code{font-size:var(--s-1);color:var(--muted);margin-left:auto;white-space:nowrap}
.wv-buy{display:flex;align-items:baseline;gap:12px;margin-top:4px;flex-wrap:wrap}
.wv-buy .price{font-weight:700;color:#C8202A}
.bp-soon{font-family:var(--f-data,ui-monospace,monospace);font-size:var(--s-1);text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.wv-set{margin-top:clamp(26px,4vw,44px);scroll-margin-top:90px}
.wv-set h3{font-size:var(--s2);color:var(--ink);display:flex;align-items:baseline;gap:10px}
.wv-set h3 .mono{font-size:var(--s-1);color:var(--muted)}
.wv-set > p{color:var(--muted);max-width:72ch;margin:6px 0 14px}
.wv-jump{display:flex;flex-wrap:wrap;gap:8px 10px;margin:14px 0 0;padding:0;list-style:none}
.wv-jump a{display:inline-block;padding:6px 12px;border:1px solid #C9C2B2;border-radius:999px;font-family:var(--f-data,ui-monospace,monospace);font-size:var(--s-1);letter-spacing:.04em;text-transform:uppercase;color:var(--ink);text-decoration:none}
.wv-jump a:hover,.wv-jump a:focus-visible{border-color:#C8202A;color:#C8202A}
.wv-specs{display:grid;grid-template-columns:max-content 1fr;gap:6px 18px;margin:0;max-width:72ch}
.wv-specs dt{font-family:var(--f-data,ui-monospace,monospace);font-size:var(--s-1);color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.wv-specs dd{margin:0}
</style>'''


def designs():
    out = {}
    for p in WOVEN:
        out.setdefault(p['design'], []).append(p)
    return list(out.values())


def main_block():
    ds = designs()
    n = len(ds)
    blanket = next(p for p in WOVEN if p['kind'] == 'blanket')
    pillow = next(p for p in WOVEN if p['kind'] == 'pillow')
    wset = next(p for p in WOVEN if p['kind'] == 'set')
    lead = next(p for p in WOVEN if p['kind'] == 'set' and p['name'] == 'Argyle')
    jump = ''.join(f'<li><a href="#wv-{d[0]["design"]}" data-umami-event="woven-jump" data-umami-event-woven="{d[0]["design"]}">{E(d[0]["name"])}</a></li>' for d in ds)
    sets = ''.join(
        f'<div class="wv-set" id="wv-{d[0]["design"]}"><h3>{E(d[0]["name"])} <span class="mono">{len(d)} pieces</span></h3>'
        f'<p>{E(next(p for p in d if p["kind"] == "blanket")["hook"])}</p>'
        f'<div class="sh-grid wv-grid">{"".join(card(p) for p in d)}</div></div>' for d in ds)
    maps_jump = ('<li><a href="#wv-mazes" data-umami-event="woven-jump" data-umami-event-woven="mazes">Maze blankets</a></li>' if MAZES else '') + \
                ('<li><a href="#wv-maps" data-umami-event="woven-jump" data-umami-event-woven="maps">Map blankets</a></li>' if MAPS else '')
    return f'''<main>
  <div class="deep hero-band"><div class="wrap">
    <div class="hero">
      <div class="hero-copy">
        <p class="eyebrow">Doolittle Scuba &middot; Blankets &amp; pillows</p>
        <h1>Woven, not printed.</h1>
        <p class="lede">{n} house designs in navy, white and red, each woven in coloured yarn as a blanket and two pillows. Buy one piece, or all three together as the set.</p>
        <div class="cta">
          <a class="btn" data-umami-event="hero-woven" href="#woven">The {n} designs</a>
          <a class="btn ghost" data-umami-event="hero-woven-specs" href="#woven-specs">Sizes and fabric</a>
        </div>
      </div>
      <figure class="sheet" style="margin:0">
        <div class="coord mono" aria-label="{n} designs; blankets from {money(blanket["min"])}, pillows {money(pillow["min"])}, sets {money(wset["min"])}">{n} DESIGNS &nbsp;&middot;&nbsp; BLANKETS FROM {money(blanket["min"])} &nbsp;&middot;&nbsp; SETS {money(wset["min"])}</div>
        <img src="{img(lead["img"][0], 1200)}" alt="{E(lead["alt"][0])}" width="1200" height="1200">
      </figure>
    </div>
  </div></div>
  <div class="wrap">

    <section id="woven" aria-labelledby="woven-h">
      <div class="head">
        <h2 id="woven-h">The blankets and pillows</h2>
        <p>Every design comes four ways: the blanket, pillow A, pillow B, and the set of all three. Tap a picture to see it large, then switch between the woven preview and the artwork.</p>
        <ul class="wv-jump" aria-label="Jump to a design">{jump}{maps_jump}</ul>
      </div>
{sets}
{mazes_block()}
{maps_block()}
      <p class="tw-shopset" style="margin-top:28px"><a class="btn" href="{SHOP}/collections/woven-home" data-umami-event="woven-shop-collection">Shop the blankets and pillows</a></p>
      <figure class="wv-real" style="margin:34px 0 0">
        <figcaption><strong>The real thing.</strong> Our Diver Down set sample, photographed at home. Woven colour comes out a shade darker than the previews: the red weaves as a deep burgundy.</figcaption>
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;margin-top:12px">
          <img src="/img/woven/real/diver-down-woven-set-sample-photo.jpg" width="1222" height="1850" loading="lazy" decoding="async" alt="The Diver Down woven blanket and both pillows on a bed: deep burgundy with a cream diagonal stripe and the DS octopus mark" style="width:100%;height:auto;border-radius:8px">
          <img src="/img/woven/real/diver-down-woven-blanket-weave-detail.jpg" width="1200" height="640" loading="lazy" decoding="async" alt="Close-up of the woven Doolittle Scuba wordmark and Do a little scuba tagline on the Diver Down blanket" style="width:100%;height:auto;border-radius:8px;align-self:start">
        </div>
      </figure>
      <p class="dz-note">Woven previews are made from our weave files, not photographs; real woven colour comes out a shade darker than it looks on screen. All artwork &copy; 2026 Doolittle Scuba L.L.C. Copying, printing or reuse of any design without written permission is prohibited.</p>
    </section>

    <section id="woven-specs" aria-labelledby="specs-h">
      <div class="head"><h2 id="specs-h">Sizes and fabric</h2></div>
      <dl class="wv-specs">
        <dt>Blanket</dt><dd>100% cotton, the design woven in coloured yarn, with a 2 in fringe. The back shows the colour negative of the front.</dd>
        <dt>Blanket sizes</dt><dd>37 &times; 52, 50 &times; 60 and 60 &times; 80 in: {money(blanket["min"])} to {money(blanket["max"])}. Finished size can vary by about 0.5&ndash;1 in after washing.</dd>
        <dt>Pillows</dt><dd>17 &times; 18 in woven tapestry fabric (58% cotton, 42% polyester), the same design front and back, poly-filled and sewn closed. {money(pillow["min"])} each.</dd>
        <dt>The set</dt><dd>The 50 &times; 60 in blanket with both of its pillows, {money(wset["min"])}. Bought on its own, the set ships free in the continental US.</dd>
        <dt>Made</dt><dd>Made to order</dd>
      </dl>
    </section>

    <section id="make" aria-labelledby="make-h">
      <div class="head"><h2 id="make-h">More for the boat and the house</h2></div>
      <div class="two">
        <div class="card">
          <h3>Towels</h3>
          <p>Hanging hand towels for the boat rail and beach blanket towels for the sand.</p>
          <a class="btn ghost" href="/towels/" data-umami-event="make-towels">See the towels</a>
        </div>
        <div class="card">
          <h3>Body pillows</h3>
          <p>Sea life at full length, printed on both sides of a 20 &times; 54 in pillow.</p>
          <a class="btn ghost" href="/body-pillows/" data-umami-event="make-pillows">See the body pillows</a>
        </div>
      </div>
    </section>

  </div>
</main>'''


HEAD_TITLE = 'Blankets & pillows: woven, not printed · Do A Little Scuba @ Doolittle Scuba'
DESC = ('Twelve house designs in navy, white and red, woven in coloured yarn: a cotton blanket in three sizes, two '
        '17 × 18 in pillows, or the set of all three. From Argyle and Breton Stripe to Diver Down, plus eight maze blankets and six pirate treasure maps.')


def build():
    src = open(f'{ROOT}/stickers/index.html', encoding='utf-8').read()
    head, rest = src.split('<main>', 1)
    tail = rest.split('</main>', 1)[1]
    lead = next(p for p in WOVEN if p['kind'] == 'set' and p['name'] == 'Argyle')
    head = re.sub(r'<title>.*?</title>', f'<title>{E(HEAD_TITLE)}</title>', head)
    head = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head)
    head = head.replace('https://doolittlescuba.com/stickers/', 'https://doolittlescuba.com/blankets-pillows/')
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\1Blankets &amp; pillows: woven, not printed', head)
    og = img(lead['img'][0], 1200).replace('&', '&amp;')
    head = re.sub(r'(<meta property="og:image" content=")[^"]*', lambda m: m.group(1) + og, head)
    head = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', lambda m: m.group(1) + E(lead['alt'][0]), head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  '<script type="application/ld+json">{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Blankets & pillows · Do A Little Scuba @ Doolittle Scuba", '
                  '"url": "https://doolittlescuba.com/blankets-pillows/", "description": "' + DESC.replace('"', '\\"') + '"}</script>', head, flags=re.S)
    head = re.sub(r'<style>\n/\* Stickers:.*?</style>', lambda m: STYLE, head, flags=re.S)
    assert '.wv-grid' in head, 'page style not placed'
    tail = re.sub(r"<script>DS\.lightbox\(\);.*?</script>", '<script>DS.lightbox();</script>', tail)
    os.makedirs(f'{ROOT}/blankets-pillows', exist_ok=True)
    open(f'{ROOT}/blankets-pillows/index.html', 'w', encoding='utf-8').write(head + main_block() + tail)
    print('blankets-pillows/index.html:', len(WOVEN), 'products,', len(designs()), 'designs,', len(MAZES), 'maze blankets,', len(MAPS), 'map designs')


if __name__ == '__main__':
    build()
