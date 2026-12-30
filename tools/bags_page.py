#!/usr/bin/env python3
"""The bags page, /bags/ (Eric, 8 Dec 2026: the backpack "should be Storage as I plan to add more bags later maaybe just
a bags tab"). One bag so far: the Doolittle Scuba embroidered Under Armour backpack (approved 6 Dec 2026).

Shopify: tag bags, collection bags. The list is tools/bags.json: one entry per bag (handle, cart stem, option name,
title, code, price, the product copy's hook and description, its spec bullets, and per colour the image files).
A bag in several colours gets one card per colour; each card carries data-buy = the bag's stem and
data-buy-opt = "<option>=<colour>", so js/cart.js adds that colour. To add a bag: add its entry and re-run.

The shell is copied from stickers/index.html, as tools/towels_page.py, tools/body_pillows_page.py and tools/woven_page.py do.

  tools/bags_page.py      # (re)build bags/index.html, then tools/site_nav.py, tools/search_extra.py, tools/bust.py
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOP = 'https://shop.doolittlescuba.com'
CDN = 'https://cdn.shopify.com/s/files/1/0787/3350/8794/files/'
BAGS = json.load(open(os.path.join(ROOT, 'tools', 'bags.json'), encoding='utf-8'))
# Printed bags (16 Dec 2026, Eric: "Add these to the shop, website as coming soon"): the PrintKK Gym Bag with Shoe
# Compartment (DS-GB-NN, $48) and Cylinder Duffle (DS-CD-NN, $44). tools/printed_bags.json: code, kind, design, blurb,
# back line (gym), price, live, handle. While "live" is false the card says Coming soon and has no shop link; set
# "live": true and the Shopify handle when it goes on sale, and re-run. Images img/bags/ds-gb-NN-front-back(-t).webp
# (PrintKK's front and back mockups side by side) and img/bags/ds-cd-NN(-t).webp (PrintKK's studio mockup).
PRINTED = json.load(open(os.path.join(ROOT, 'tools', 'printed_bags.json'), encoding='utf-8'))
KINDS = [('gym', 'gym-bags', 'Gym bags', 'Gym Bag with Shoe Compartment',
          'A printed gym bag with a zipped shoe compartment at one end. Each one has a different picture on the front and the back: the front is the joke, the back is what happened next.'),
         ('cylinder', 'cylinder-duffles', 'Cylinder duffles', 'Cylinder Duffle',
          'A round barrel duffle printed edge to edge, the same picture on both sides from the zipper down, so the whole bag reads as the thing it is pretending to be.')]
E = html.escape


def money(x):
    return '$' + (f'{x:.2f}'.rstrip('0').rstrip('.') if x != int(x) else str(int(x)))


def img(f, w):
    return f'{CDN}{f}&width={w}' if '?' in f else f'{CDN}{f}?width={w}'


def pcard(b):
    n = b['code'].lower()
    gym = b['kind'] == 'gym'
    slug = re.sub(r'[^a-z0-9]+', '-', b['design'].lower()).strip('-') + ('-gym-bag' if gym else '-cylinder-duffle')
    kind = 'gym bag' if gym else 'cylinder duffle'
    pic = f'/img/bags/{n}-front-back' if gym else f'/img/bags/{n}'
    w, h = (760, 298) if gym else (600, 600)
    buy = (f'<a class="txt" href="{SHOP}/products/{b["handle"]}" data-umami-event="bag-shop" data-umami-event-bag="{b["code"]}">In the shop &rarr;</a>'
           if b.get('live') and b.get('handle') else '<span class="bp-soon">Coming soon</span>')
    sub = E(b['blurb']) + (f' Back: <em>{E(b["back"].capitalize() if b["back"].isupper() else b["back"])}</em>' if gym and b.get('back') else '')
    cap = f'{E(b["design"])} {kind} · {money(b["price"])}' + (' · front and back' if gym else '')
    return (f'<figure class="sh pb pb-{b["kind"]}" id="d-{slug}" data-kind="bag" data-line="bags" data-slug="{slug}" data-code="{b["code"]}" data-price="{money(b["price"])}">'
            f'<button type="button" class="sh-img" data-front="{pic}.webp" data-cap="{cap}" data-umami-event="bag-open" data-umami-event-bag="{b["code"]}">'
            f'<img src="{pic}-t.webp" width="{w}" height="{h}" loading="lazy" decoding="async" draggable="false" alt="{E(b["design"])} {kind}' + (': front and back' if gym else '') + '"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(b["design"])}</span><span class="mono bg-code">{b["code"]}</span></span>'
            f'<span class="dz-s">{sub}</span>'
            f'<span class="bg-buy"><span class="price">{money(b["price"])}</span>{buy}</span></figcaption></figure>')


def card(b, c):
    slug = re.sub(r'[^a-z0-9]+', '-', f'{b["title"]} {c["name"]}'.lower()).strip('-')
    i = c['img']
    side = f' data-sleeve="{img(i["right-front"], 1600)}"' if i.get('right-front') else ''
    return (f'<figure class="sh bg" id="d-{slug}" data-kind="bag" data-line="bags" data-slug="{slug}" data-code="{b["code"]}" data-colour="{E(c["name"])}" data-hex="{c["hex"]}" '
            f'data-price="{money(b["price"])}" data-buy="{E(b["stem"])}" data-buy-opt="{E(b["option"])}={E(c["name"])}">'
            f'<button type="button" class="sh-img" data-front="{img(i["front"], 1600)}"{side} data-back="{img(i["back"], 1600)}" data-cap="{E(b["title"])} · {E(c["name"])} · {money(b["price"])}" '
            f'data-umami-event="bag-open" data-umami-event-bag="{b["code"]}-{slug.split("-")[-1]}">'
            f'<img src="{img(i["front"], 700)}" width="700" height="700" loading="lazy" decoding="async" draggable="false" alt="Doolittle Scuba {E(b["title"])}, {E(c["name"])}: front, DS mark embroidered"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(c["name"])}</span><span class="mono bg-code">{b["code"]}</span></span>'
            f'<span class="dz-s">{E(b["title"])} · DS mark, name and tagline embroidered on the front</span>'
            f'<span class="bg-buy"><span class="price">{money(b["price"])}</span><a class="txt" href="{SHOP}/products/{b["handle"]}" data-umami-event="bag-shop" data-umami-event-bag="{b["code"]}">In the shop &rarr;</a></span>'
            '<span class="sh-flip" role="group" aria-label="Show front or back"><button type="button" class="on" data-side="front" aria-pressed="true">Front</button>'
            '<button type="button" data-side="back" aria-pressed="false">Back</button></span></figcaption></figure>')


STYLE = '''<style>
/* Bags: brand navy; one card per colour */
.hero .sheet img{width:100%;height:auto;display:block;border-radius:3px;border:1px solid rgba(255,255,255,.14)}
.bg-grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:26px 22px;max-width:1040px}
@media (max-width:820px){.bg-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 12px}}
@media (max-width:460px){.bg-grid{grid-template-columns:1fr}}
.bg .sh-img{aspect-ratio:1;border:1px solid #1B2C52;border-radius:8px;background:#122A55;box-shadow:0 10px 22px -18px rgba(18,42,85,.5)}
.bg .sh-img img{border-radius:7px;object-fit:cover}
.bg-code{font-size:var(--s-1);color:var(--muted);margin-left:auto}
.bg-buy{display:flex;align-items:baseline;gap:12px;margin-top:4px}
.bg-buy .price{font-weight:700;color:#C8202A}
.bg-set{margin-top:clamp(22px,3.5vw,36px)}
.bg-set h3{font-size:var(--s2);color:var(--ink);display:flex;align-items:baseline;gap:10px}
.bg-set h3 .mono{font-size:var(--s-1);color:var(--muted)}
.pb .sh-img{border:1px solid #1B2C52;border-radius:8px;background:#fff;box-shadow:0 10px 22px -18px rgba(18,42,85,.5)}
.pb-gym .sh-img{aspect-ratio:760/298}.pb-cylinder .sh-img{aspect-ratio:1}
.pb .sh-img img{border-radius:7px;object-fit:contain}
.pb-gymgrid{grid-template-columns:repeat(2,minmax(0,1fr))}
@media (max-width:820px){.pb-gymgrid{grid-template-columns:1fr}}
.bp-soon{font-family:var(--f-data,ui-monospace,monospace);font-size:var(--s-1);text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.bg-set > p{color:var(--muted);max-width:72ch;margin:6px 0 14px}
.bg-specs{margin:0;padding-left:1.1em;max-width:72ch}
.bg-specs li{margin:4px 0}
</style>'''


def main_block():
    n = len(BAGS)
    lead = BAGS[0]
    sets = ''.join(
        f'<div class="bg-set" id="bag-{b["code"].lower()}"><h3>{E(b["title"])} <span class="mono">{len(b["colours"])} colours</span></h3>'
        f'<p>{E(b["what"])}</p><div class="sh-grid bg-grid">{"".join(card(b, c) for c in b["colours"])}</div></div>' for b in BAGS)
    specs = ''.join(
        f'<h3>{E(b["title"])}</h3><ul class="bg-specs">{"".join(f"<li>{E(s)}</li>" for s in b["specs"])}</ul>' if n > 1 else
        f'<ul class="bg-specs">{"".join(f"<li>{E(s)}</li>" for s in b["specs"])}</ul>' for b in BAGS)
    count = 'One bag so far' if n == 1 else f'{n} bags'
    printed = ''
    for kind, sid, name, prod, blurb in KINDS:
        items = [b for b in PRINTED if b['kind'] == kind]
        if not items: continue
        live = sum(1 for b in items if b.get('live'))
        state = 'Coming soon: not on sale yet.' if not live else f'{live} of {len(items)} in the shop.'
        printed += (f'<div class="bg-set" id="{sid}"><h3>{name} <span class="mono">{len(items)} designs &middot; {money(items[0]["price"])}</span></h3>'
                    f'<p>{E(blurb)} {state}</p><div class="sh-grid bg-grid{" pb-gymgrid" if kind == "gym" else ""}">{"".join(pcard(b) for b in items)}</div></div>')
    count = f'{n + len(PRINTED)} bags'
    return f'''<main>
  <div class="deep hero-band"><div class="wrap">
    <div class="hero">
      <div class="hero-copy">
        <p class="eyebrow">Doolittle Scuba &middot; Bags</p>
        <h1>Bags.</h1>
        <p class="lede">{E(lead["hook"])}</p>
        <div class="cta">
          <a class="btn" data-umami-event="hero-bags" href="#bags">See the {"bag" if n == 1 else "bags"}</a>
          <a class="btn ghost" data-umami-event="hero-bags-specs" href="#bag-specs">The details</a>
        </div>
      </div>
      <figure class="sheet" style="margin:0">
        <div class="coord mono" aria-label="{E(lead["title"])}, {len(lead["colours"])} colours, {money(lead["price"])}">{E(lead["title"]).upper()} &nbsp;&middot;&nbsp; {len(lead["colours"])} COLOURS &nbsp;&middot;&nbsp; {money(lead["price"])}</div>
        <img src="{img(lead["colours"][0]["img"]["front"], 1200)}" alt="Doolittle Scuba {E(lead["title"])}, {E(lead["colours"][0]["name"])}: front, DS mark embroidered" width="1200" height="1200">
      </figure>
    </div>
  </div></div>
  <div class="wrap">

    <section id="bags" aria-labelledby="bags-h">
      <div class="head">
        <h2 id="bags-h">The bags</h2>
        <p>{count}: the embroidered backpack, and the printed gym bags and cylinder duffles (coming soon). Tap a picture to see it large.</p>
      </div>
{sets}
{printed}
      <p class="tw-shopset" style="margin-top:28px"><a class="btn" href="{SHOP}/collections/bags" data-umami-event="bags-shop-collection">Shop the bags</a></p>
      <p class="dz-note">Photos are mockups. All artwork &copy; 2026 Doolittle Scuba L.L.C. Copying, printing or reuse of any design without written permission is prohibited.</p>
    </section>

    <section id="bag-specs" aria-labelledby="specs-h">
      <div class="head"><h2 id="specs-h">The details</h2></div>
      {specs}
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
          <h3>Caps and beanies</h3>
          <p>The same DS mark, embroidered on caps, beanies, a visor and a dad hat.</p>
          <a class="btn ghost" href="/caps/" data-umami-event="make-caps">See the caps</a>
        </div>
      </div>
    </section>

  </div>
</main>'''


HEAD_TITLE = 'Bags: backpack, gym bags and cylinder duffles · Do A Little Scuba @ Doolittle Scuba'
DESC = ('The Doolittle Scuba embroidered Under Armour backpack, plus printed gym bags and cylinder duffles (coming soon): '
        'a crate with something looking back through the vent, a rum barrel, a crab pot, a security scan with one undeclared octopus.')


def build():
    src = open(f'{ROOT}/stickers/index.html', encoding='utf-8').read()
    head, rest = src.split('<main>', 1)
    tail = rest.split('</main>', 1)[1]
    lead = BAGS[0]
    head = re.sub(r'<title>.*?</title>', f'<title>{E(HEAD_TITLE)}</title>', head)
    head = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head)
    head = head.replace('https://doolittlescuba.com/stickers/', 'https://doolittlescuba.com/bags/')
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\1Bags: the Doolittle Scuba backpack', head)
    og = img(lead['colours'][0]['img']['front'], 1200).replace('&', '&amp;')
    head = re.sub(r'(<meta property="og:image" content=")[^"]*', lambda m: m.group(1) + og, head)
    head = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', r'\1The Doolittle Scuba Under Armour backpack in Black, front', head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  '<script type="application/ld+json">{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Bags · Do A Little Scuba @ Doolittle Scuba", '
                  '"url": "https://doolittlescuba.com/bags/", "description": "' + DESC.replace('"', '\\"') + '"}</script>', head, flags=re.S)
    head = re.sub(r'<style>\n/\* Stickers:.*?</style>', lambda m: STYLE, head, flags=re.S)
    assert '.bg-grid' in head, 'page style not placed'
    tail = re.sub(r"<script>DS\.lightbox\(\);.*?</script>", '<script>DS.lightbox();</script>', tail)
    os.makedirs(f'{ROOT}/bags', exist_ok=True)
    open(f'{ROOT}/bags/index.html', 'w', encoding='utf-8').write(head + main_block() + tail)
    print('bags/index.html:', len(BAGS), 'bag(s),', sum(len(b['colours']) for b in BAGS), 'cards +', len(PRINTED), 'printed bags')


if __name__ == '__main__':
    build()
