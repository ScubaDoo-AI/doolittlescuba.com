#!/usr/bin/env python3
"""The luggage covers page, /luggage-covers/ (Eric, 8 Dec 2026: the DS-LC handoff, "Site page + shop drafts",
"Own page under Goods").

Stretch luggage covers (DS-LC-01 … 51, no 41), printed to order by PrintKK ("Thickened Luggage Cover", sizes S M L XL), in
six sets: Cargo, Official, Dive Gear, Reef, Certified-ish, The Good Life (added 11 Dec 2026). The front is the joke; the back is the brand back in the
front's colours ("If found, it is probably on its way to a dive."). The list is tools/luggage_covers.json (code, design,
set, blurb, PrintKK design code, live, handle, price S/M, price_big L/XL; Eric 8 Dec 2026: $32 and $36). Images: img/lc/ds-lc-NN-front-back.webp (front beside back, from
the handoff's 1200 x 1800 faces) and img/lc/ds-lc-NN-cover.webp (PrintKK's mockup on a suitcase; only DS-LC-01's is used, as the hero: the handoff's mockups mix suitcase fronts with
PrintKK's handle, zipper and size-chart shots).

While a cover is a Shopify draft its card says "Coming soon" and has no shop link; set "live": true and its handle in the
json when it goes on sale and re-run.

The shell is copied from stickers/index.html, as tools/body_pillows_page.py does.

  tools/luggage_covers_page.py      # (re)build luggage-covers/index.html, then tools/site_nav.py, tools/search_extra.py, tools/bust.py
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOP = 'https://shop.doolittlescuba.com'
COVERS = json.load(open(os.path.join(ROOT, 'tools', 'luggage_covers.json'), encoding='utf-8'))
E = html.escape
SETS = [('cargo', 'Cargo', 'Crates, containers and treasure: what the bag is pretending to carry.'),
        ('official', 'Official', 'Tags, notices, passes and paperwork, all of it slightly off.'),
        ('dive-gear', 'Dive Gear', 'The flag, the gauge, the cylinder and the chamber.'),
        ('reef', 'Reef', 'Coral, sharks, an aquarium and an octopus on its way out of the zipper.'),
        ('certified-ish', 'Certified-ish', 'The Certified-ish course drawings and their paperwork, issued to the bag.'),
        ('the-good-life', 'The Good Life', 'The bag dressed as the luggage it wishes it was: a monogram steamer trunk, first-class quilting, rattan, mahogany and mother of pearl, printed round the sides so the whole case reads as the trunk.')]


def price(c):
    p = c.get('price')
    return ('From $' + str(p).rstrip('0').rstrip('.')) if p else ''


def card(c):
    n = c['code'].lower()
    slug = re.sub(r'[^a-z0-9]+', '-', c['design'].lower()).strip('-') + '-luggage-cover'
    pr = price(c)
    buy = (f'<a class="txt" href="{SHOP}/products/{c["handle"]}" data-umami-event="lc-shop" data-umami-event-lc="{c["code"]}">In the shop &rarr;</a>'
           if c.get('live') and c.get('handle') else '<span class="bp-soon">Coming soon</span>')
    cap = f'{E(c["design"])} luggage cover' + (f' · {pr}' if pr else '')
    return (f'<figure class="sh lc" id="d-{slug}" data-kind="luggage-cover" data-line="luggage-covers" data-slug="{slug}" data-code="{c["code"]}"'
            + (f' data-price="{pr}"' if pr else '') + '>'
            f'<button type="button" class="sh-img" data-front="/img/lc/{n}-front-back.webp" data-cap="{cap} · front and back" '
            f'data-umami-event="lc-open" data-umami-event-lc="{c["code"]}">'
            f'<img src="/img/lc/{n}-front-back-t.webp" width="800" height="600" loading="lazy" decoding="async" draggable="false" alt="{E(c["design"])} luggage cover: the front beside the back"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(c["design"])}</span><span class="mono bp-code">{c["code"]}</span></span>'
            f'<span class="dz-s">{E(c["blurb"])}</span>'
            f'<span class="bp-buy">' + (f'<span class="price">{pr}</span>' if pr else '') + f'{buy}</span></figcaption></figure>')


STYLE = '''<style>
/* Luggage covers: brand navy; PrintKK's suitcase mockup, flip to the front beside the back */
.hero .sheet img{width:100%;height:auto;display:block;border-radius:3px;border:1px solid rgba(255,255,255,.14)}
.bp-grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:26px 22px;max-width:1040px}
@media (max-width:820px){.bp-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 12px}}
@media (max-width:460px){.bp-grid{grid-template-columns:1fr}}
.lc .sh-img{aspect-ratio:4/3;border:1px solid #1B2C52;border-radius:8px;background:#0E1B33;box-shadow:0 10px 22px -18px rgba(18,42,85,.5)}
.lc .sh-img img{border-radius:7px;object-fit:contain}
.bp-code{font-size:var(--s-1);color:var(--muted);margin-left:auto}
.bp-buy{display:flex;align-items:baseline;gap:12px;margin-top:4px}
.bp-buy .price{font-weight:700;color:#C8202A}
.bp-soon{font-family:var(--f-data,ui-monospace,monospace);font-size:var(--s-1);text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.bp-specs{display:grid;grid-template-columns:max-content 1fr;gap:6px 18px;margin:0;max-width:72ch}
.bp-specs dt{font-family:var(--f-data,ui-monospace,monospace);font-size:var(--s-1);color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.bp-specs dd{margin:0}
.bp-set{margin-top:clamp(22px,3.5vw,36px)}
.bp-set h3{font-size:var(--s2);color:var(--ink);display:flex;align-items:baseline;gap:10px}
.bp-set h3 .mono{font-size:var(--s-1);color:var(--muted)}
.bp-set > p{color:var(--muted);max-width:72ch;margin:6px 0 14px}
.lc-jump{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 6px}
</style>'''


def main_block():
    n, live = len(COVERS), sum(1 for c in COVERS if c.get('live'))
    pr = price(COVERS[0])
    state = (f'All {n} are in the shop now.' if live == n else
             f'{live} are in the shop now; the rest are marked Coming soon.' if live else
             'They are not on sale yet, so every one is marked Coming soon.')
    by = {sid: [c for c in COVERS if re.sub(r'[^a-z]+', '-', c['set'].lower()) == sid] for sid, _, _ in SETS}
    jump = ''.join(f'<a class="chip" href="#{sid}" data-umami-event="lc-set" data-umami-event-set="{sid}">{name} <span class="mono">{len(by[sid])}</span></a>'
                   for sid, name, _ in SETS)
    sets = ''.join(f'<div class="bp-set" id="{sid}"><h3>{name} <span class="mono">{len(by[sid])}</span></h3><p>{blurb}</p>'
                   f'<div class="sh-grid bp-grid">{"".join(card(c) for c in by[sid])}</div></div>'
                   for sid, name, blurb in SETS)
    assert sum(len(v) for v in by.values()) == n, 'a cover is in no set'
    shop = (f'<p class="tw-shopset" style="margin-top:28px"><a class="btn" href="{SHOP}/collections/luggage-covers" data-umami-event="lc-shop-collection">Shop the luggage covers</a></p>'
            if live else '')
    hero = '/img/lc/ds-lc-01-cover.webp'
    price_line = ' $32 in S and M, $36 in L and XL.' if pr else ''
    return f'''<main>
  <div class="deep hero-band"><div class="wrap">
    <div class="hero">
      <div class="hero-copy">
        <p class="eyebrow">Doolittle Scuba &middot; Luggage covers</p>
        <h1>Spot your bag on carousel 3.</h1>
        <p class="lede">{n} stretch luggage covers for the dive bag that always comes out last: a crate with something looking back through the vent, a 49.9 lb heavy tag, a security scan with one undeclared octopus, the Certified-ish drawings issued to the bag, and The Good Life: a monogram steamer trunk, mahogany, rattan and mother of pearl. The back says where it is going.{price_line}</p>
        <div class="cta">
          <a class="btn" data-umami-event="hero-lc" href="#covers">See the covers</a>
          <a class="btn ghost" data-umami-event="hero-lc-sizes" href="#lc-specs">Sizes</a>
        </div>
      </div>
      <figure class="sheet" style="margin:0">
        <div class="coord mono" aria-label="{n} luggage covers, sizes S to XL">{n} LUGGAGE COVERS &nbsp;&middot;&nbsp; S &ndash; XL</div>
        <img src="{hero}" alt="The Live Specimen luggage cover on a suitcase" width="900" height="900" style="background:#fff">
      </figure>
    </div>
  </div></div>
  <div class="wrap">

    <section id="covers" aria-labelledby="covers-h">
      <div class="head">
        <h2 id="covers-h">The luggage covers</h2>
        <p>Each card shows the front of the cover beside its back. Tap one to see it large. {state}</p>
      </div>
      <div class="lc-jump">{jump}</div>
{sets}
      {shop}
      <p class="dz-note">Previews made from our print files, not photographs. Pictures made, compiled and edited by Eric Doolittle. All artwork &copy; 2026 Doolittle Scuba L.L.C. Copying, printing or reuse of any design without written permission is prohibited.</p>
    </section>

    <section id="lc-specs" aria-labelledby="specs-h">
      <div class="head"><h2 id="specs-h">The luggage cover</h2></div>
      <dl class="bp-specs">
        <dt>Sizes</dt><dd>S fits 18&ndash;21 in suitcases, M 22&ndash;24 in, L 25&ndash;28 in, XL 29&ndash;32 in (height without the wheels). For a soft-shell case, go one size up.</dd>
        <dt>Print</dt><dd>Front and back, edge to edge</dd>
        <dt>Cover</dt><dd>Thick stretch fabric that slips over the case, with openings for the handles and wheels</dd>
        <dt>Made</dt><dd>Made to order</dd>
        <dt>Price</dt><dd>$32 in S and M, $36 in L and XL</dd>
      </dl>
    </section>

    <section id="make" aria-labelledby="make-h">
      <div class="head"><h2 id="make-h">More from the shop</h2></div>
      <div class="two">
        <div class="card">
          <h3>Bags</h3>
          <p>An Under Armour backpack with the DS mark, name and tagline embroidered on the front.</p>
          <a class="btn ghost" href="/bags/" data-umami-event="make-bags">See the bags</a>
        </div>
        <div class="card">
          <h3>Certified-ish</h3>
          <p>The course drawings on tees, for the diver who is certified, more or less.</p>
          <a class="btn ghost" href="/certified-ish/" data-umami-event="make-certified-ish">See Certified-ish</a>
        </div>
      </div>
    </section>

  </div>
</main>'''


HEAD_TITLE = 'Luggage covers for the dive bag · Do A Little Scuba @ Doolittle Scuba'
DESC = ('Stretch luggage covers for divers, printed front and back: a live specimen crate, a 49.9 lb heavy tag, a security '
        'scan with an undeclared octopus, coral, sharks and the Certified-ish drawings. Sizes S to XL.')


def build():
    src = open(f'{ROOT}/stickers/index.html', encoding='utf-8').read()
    head, rest = src.split('<main>', 1)
    tail = rest.split('</main>', 1)[1]
    head = re.sub(r'<title>.*?</title>', f'<title>{E(HEAD_TITLE)}</title>', head)
    head = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head)
    head = head.replace('https://doolittlescuba.com/stickers/', 'https://doolittlescuba.com/luggage-covers/')
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\1Luggage covers for the dive bag', head)
    head = re.sub(r'(<meta property="og:image" content=")[^"]*', r'\1https://doolittlescuba.com/img/lc/ds-lc-01-cover.webp', head)
    head = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', r'\1The Live Specimen luggage cover on a suitcase', head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  '<script type="application/ld+json">{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Luggage covers · Do A Little Scuba @ Doolittle Scuba", '
                  '"url": "https://doolittlescuba.com/luggage-covers/", "description": "' + DESC.replace('"', '\\"') + '"}</script>', head, flags=re.S)
    head = re.sub(r'<style>\n/\* Stickers:.*?</style>', lambda m: STYLE, head, flags=re.S)
    assert '.bp-grid' in head, 'page style not placed'
    tail = re.sub(r"<script>DS\.lightbox\(\);.*?</script>", '<script>DS.lightbox();</script>', tail)
    os.makedirs(f'{ROOT}/luggage-covers', exist_ok=True)
    open(f'{ROOT}/luggage-covers/index.html', 'w', encoding='utf-8').write(head + main_block() + tail)
    print('luggage-covers/index.html:', len(COVERS), 'covers,', sum(1 for c in COVERS if c.get('live')), 'live')


if __name__ == '__main__':
    build()
