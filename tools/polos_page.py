#!/usr/bin/env python3
"""The polos page, /polos/ (Eric, 9 Dec 2026: the UA women's tech polo passed proofing, "Put it in the shop now", "add it").
Built from tools/bags_page.py. One polo so far: The Mark — Under Armour Women's Tech Polo.

Shopify: tag polo, collection polos (smart, tag polo), also picked into Apparel. The list is tools/polos.json: one entry per polo (handle, cart stem, option name,
title, code, price, the product copy's hook and description, its spec bullets, and per colour the image files).
A polo in several colours gets one card per colour; each card carries data-buy = the polo's stem and
data-buy-opt = "<option>=<colour>", so js/cart.js adds that colour, then asks for the size. To add a polo: add its entry and re-run.

The shell is copied from stickers/index.html, as tools/towels_page.py, tools/body_pillows_page.py and tools/woven_page.py do.

  tools/polos_page.py     # (re)build polos/index.html, then tools/site_nav.py, tools/search_extra.py, tools/bust.py
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOP = 'https://shop.doolittlescuba.com'
CDN = 'https://cdn.shopify.com/s/files/1/0787/3350/8794/files/'
POLOS = json.load(open(os.path.join(ROOT, 'tools', 'polos.json'), encoding='utf-8'))
E = html.escape


def money(x):
    return '$' + (f'{x:.2f}'.rstrip('0').rstrip('.') if x != int(x) else str(int(x)))


def img(f, w):
    return f'{CDN}{f}&width={w}' if '?' in f else f'{CDN}{f}?width={w}'


def card(b, c):
    slug = re.sub(r'[^a-z0-9]+', '-', f'{b["title"]} {c["name"]}'.lower()).strip('-')
    i = c['img']
    side = f' data-sleeve="{img(i["right-front"], 1600)}"' if i.get('right-front') else ''
    return (f'<figure class="sh bg" id="d-{slug}" data-kind="polo" data-line="polos" data-slug="{slug}" data-code="{b["code"]}" data-colour="{E(c["name"])}" data-hex="{c["hex"]}" '
            f'data-price="{money(b["price"])}" data-buy="{E(b["stem"])}" data-buy-opt="{E(b["option"])}={E(c["name"])}">'
            f'<button type="button" class="sh-img" data-front="{img(i["front"], 1600)}"{side} data-back="{img(i["back"], 1600)}" data-cap="{E(b["title"])} · {E(c["name"])} · {money(b["price"])}" '
            f'data-umami-event="polo-open" data-umami-event-polo="{b["code"]}-{slug.split("-")[-1]}">'
            f'<img src="{img(i["front"], 700)}" width="700" height="700" loading="lazy" decoding="async" draggable="false" alt="Doolittle Scuba {E(b["title"])}, {E(c["name"])}: front, DS mark on the left chest"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(c["name"])}</span><span class="mono bg-code">{b["code"]}</span></span>'
            f'<span class="dz-s">{E(b["title"])} · DS mark embroidered on the left chest</span>'
            f'<span class="bg-buy"><span class="price">{money(b["price"])}</span><a class="txt" href="{SHOP}/products/{b["handle"]}" data-umami-event="polo-shop" data-umami-event-polo="{b["code"]}">In the shop &rarr;</a></span>'
            '<span class="sh-flip" role="group" aria-label="Show front or back"><button type="button" class="on" data-side="front" aria-pressed="true">Front</button>'
            '<button type="button" data-side="back" aria-pressed="false">Back</button></span></figcaption></figure>')


STYLE = '''<style>
/* Polos: brand navy; one card per colour */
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
.bg-set > p{color:var(--muted);max-width:72ch;margin:6px 0 14px}
.bg-specs{margin:0;padding-left:1.1em;max-width:72ch}
.bg-specs li{margin:4px 0}
</style>'''


def main_block():
    n = len(POLOS)
    lead = POLOS[0]
    sets = ''.join(
        f'<div class="bg-set" id="polo-{b["code"].lower()}"><h3>{E(b["title"])} <span class="mono">{len(b["colours"])} colours</span></h3>'
        f'<p>{E(b["what"])}</p><div class="sh-grid bg-grid">{"".join(card(b, c) for c in b["colours"])}</div></div>' for b in POLOS)
    specs = ''.join(
        f'<h3>{E(b["title"])}</h3><ul class="bg-specs">{"".join(f"<li>{E(s)}</li>" for s in b["specs"])}</ul>' if n > 1 else
        f'<ul class="bg-specs">{"".join(f"<li>{E(s)}</li>" for s in b["specs"])}</ul>' for b in POLOS)
    count = 'One polo so far' if n == 1 else f'{n} polos'
    return f'''<main>
  <div class="deep hero-band"><div class="wrap">
    <div class="hero">
      <div class="hero-copy">
        <p class="eyebrow">Doolittle Scuba &middot; Polos</p>
        <h1>Polos.</h1>
        <p class="lede">{E(lead["hook"])}</p>
        <div class="cta">
          <a class="btn" data-umami-event="hero-polos" href="#polos">See the {"polo" if n == 1 else "polos"}</a>
          <a class="btn ghost" data-umami-event="hero-polos-specs" href="#polo-specs">The details</a>
        </div>
      </div>
      <figure class="sheet" style="margin:0">
        <div class="coord mono" aria-label="{E(lead["title"])}, {len(lead["colours"])} colours, {money(lead["price"])}">{E(lead["title"]).upper()} &nbsp;&middot;&nbsp; {len(lead["colours"])} COLOURS &nbsp;&middot;&nbsp; {money(lead["price"])}</div>
        <img src="{img(lead["colours"][0]["img"]["front"], 1200)}" alt="Doolittle Scuba {E(lead["title"])}, {E(lead["colours"][0]["name"])}: front, DS mark on the left chest" width="1200" height="1200">
      </figure>
    </div>
  </div></div>
  <div class="wrap">

    <section id="polos" aria-labelledby="polos-h">
      <div class="head">
        <h2 id="polos-h">The polos</h2>
        <p>{count}, embroidered to order. Tap a picture to see it large, front, side and back. Pick your size when you add it.</p>
      </div>
{sets}
      <p class="tw-shopset" style="margin-top:28px"><a class="btn" href="{SHOP}/collections/polos" data-umami-event="polos-shop-collection">Shop the polos</a></p>
      <p class="dz-note">Photos are Printful mockups. All artwork &copy; 2026 Doolittle Scuba L.L.C. Copying, printing or reuse of any design without written permission is prohibited.</p>
    </section>

    <section id="polo-specs" aria-labelledby="specs-h">
      <div class="head"><h2 id="specs-h">The details</h2></div>
      {specs}
    </section>

    <section id="make" aria-labelledby="make-h">
      <div class="head"><h2 id="make-h">More with the DS mark</h2></div>
      <div class="two">
        <div class="card">
          <h3>Rash guards</h3>
          <p>Signature Series rash guards for the water, in five cuts.</p>
          <a class="btn ghost" href="/rash-guards/" data-umami-event="make-rash-guards">See the rash guards</a>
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


HEAD_TITLE = 'Polos: the embroidered DS mark polo · Do A Little Scuba @ Doolittle Scuba'
DESC = ("The Under Armour women's tech polo with the Doolittle Scuba DS mark embroidered on the left chest, in Black, "
        'Navy, Forest Green, Grey and White, S to 2XL.')


def build():
    src = open(f'{ROOT}/stickers/index.html', encoding='utf-8').read()
    head, rest = src.split('<main>', 1)
    tail = rest.split('</main>', 1)[1]
    lead = POLOS[0]
    head = re.sub(r'<title>.*?</title>', f'<title>{E(HEAD_TITLE)}</title>', head)
    head = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head)
    head = head.replace('https://doolittlescuba.com/stickers/', 'https://doolittlescuba.com/polos/')
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\1Polos: the embroidered DS mark polo', head)
    og = img(lead['colours'][0]['img']['front'], 1200).replace('&', '&amp;')
    head = re.sub(r'(<meta property="og:image" content=")[^"]*', lambda m: m.group(1) + og, head)
    head = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', r'\1The Under Armour women\'s tech polo in Black with the DS mark, front', head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  '<script type="application/ld+json">{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Polos · Do A Little Scuba @ Doolittle Scuba", '
                  '"url": "https://doolittlescuba.com/polos/", "description": "' + DESC.replace('"', '\\"') + '"}</script>', head, flags=re.S)
    head = re.sub(r'<style>\n/\* Stickers:.*?</style>', lambda m: STYLE, head, flags=re.S)
    assert '.bg-grid' in head, 'page style not placed'
    tail = re.sub(r"<script>DS\.lightbox\(\);.*?</script>", '<script>DS.lightbox();</script>', tail)
    os.makedirs(f'{ROOT}/polos', exist_ok=True)
    open(f'{ROOT}/polos/index.html', 'w', encoding='utf-8').write(head + main_block() + tail)
    print('polos/index.html:', len(POLOS), 'polo(s),', sum(len(b['colours']) for b in POLOS), 'cards')


if __name__ == '__main__':
    build()
