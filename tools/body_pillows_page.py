#!/usr/bin/env python3
"""The body pillows page, /body-pillows/ (Eric, 4 Dec 2026: "Add these and beach blankets and body pillows to DoolittleScuba.com").

22 two-sided 20 x 54 in body pillows (DS-BP-01 … 24; 10 and 20 were dropped), printed to order: 17 animals and five
scenes and gear. Shopify: tag series:ds-bp, collection body-pillows. The list is tools/body_pillows.json (code, title,
handle, live, kind, the product copy's opening lines, the Shopify image file, price). Each image shows the front over the back.

While a pillow is a Shopify draft its card says "Coming soon" and has no shop link; set "live": true in the json (or
rebuild the json from the store) when it goes on sale and re-run.

Copy rule (Eric, 5 Dec 2026): the artwork credit is "made, compiled and edited by Eric"; never mention AI or
computer-generated imagery, and never say "drawn by hand" for this line.

The shell is copied from stickers/index.html, as tools/towels_page.py does.

  tools/body_pillows_page.py      # (re)build body-pillows/index.html, then tools/site_nav.py, tools/search_extra.py, tools/bust.py
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOP = 'https://shop.doolittlescuba.com'
CDN = 'https://cdn.shopify.com/s/files/1/0787/3350/8794/files/'
PILLOWS = json.load(open(os.path.join(ROOT, 'tools', 'body_pillows.json'), encoding='utf-8'))
E = html.escape


def price(p):
    return '$' + str(p['price']).rstrip('0').rstrip('.')


def card(p):
    slug = re.sub(r'[^a-z0-9]+', '-', p['title'].lower()).strip('-') + '-body-pillow'
    full, thumb = f'{CDN}{p["img"]}&width=1600', f'{CDN}{p["img"]}&width=700'
    # the copy opens "<Title>. <hook> <what each side shows>"
    line = re.sub(r'^' + re.escape(p['title']) + r'\.\s*', '', p['desc'])
    buy = (f'<a class="txt" href="{SHOP}/products/{p["handle"]}" data-umami-event="pillow-shop" data-umami-event-pillow="{p["code"]}">In the shop &rarr;</a>'
           if p['live'] else '<span class="bp-soon">Coming soon</span>')
    return (f'<figure class="sh bp" id="d-{slug}" data-kind="pillow" data-line="body-pillows" data-slug="{slug}" data-code="{p["code"]}" data-price="{price(p)}">'
            f'<button type="button" class="sh-img" data-front="{full}" data-cap="{E(p["title"])} body pillow · front over back · 20 × 54 in · {price(p)}" '
            f'data-umami-event="pillow-open" data-umami-event-pillow="{p["code"]}">'
            f'<img src="{thumb}" width="700" height="700" loading="lazy" decoding="async" draggable="false" alt="{E(p["title"])} body pillow: the front above the back"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(p["title"])}</span><span class="mono bp-code">{p["code"]}</span></span>'
            f'<span class="dz-s">{E(line)}</span>'
            f'<span class="bp-buy"><span class="price">{price(p)}</span>{buy}</span></figcaption></figure>')


STYLE = '''<style>
/* Body pillows: brand navy, the previews' own background */
.hero .sheet img{width:100%;height:auto;display:block;border-radius:3px;border:1px solid rgba(255,255,255,.14)}
.bp-grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:26px 22px;max-width:1040px}
@media (max-width:820px){.bp-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 12px}}
@media (max-width:460px){.bp-grid{grid-template-columns:1fr}}
.bp .sh-img{aspect-ratio:1;border:1px solid #1B2C52;border-radius:8px;background:#122A55;box-shadow:0 10px 22px -18px rgba(18,42,85,.5)}
.bp .sh-img img{border-radius:7px;object-fit:cover}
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
</style>'''


def main_block():
    animals = [p for p in PILLOWS if p['kind'] == 'animal']
    scenes = [p for p in PILLOWS if p['kind'] != 'animal']
    n, live = len(PILLOWS), sum(1 for p in PILLOWS if p['live'])
    pr = price(PILLOWS[0])
    state = (f'All {n} are in the shop now.' if live == n else
             f'{live} are in the shop now; the rest are marked Coming soon.' if live else
             'They are not on sale yet, so every one is marked Coming soon.')
    hero = f'{CDN}{PILLOWS[0]["img"]}&width=1200'
    sets = ''.join(f'<div class="bp-set" id="{sid}"><h3>{name} <span class="mono">{len(ps)}</span></h3><p>{blurb}</p>'
                   f'<div class="sh-grid bp-grid">{"".join(card(p) for p in ps)}</div></div>'
                   for sid, name, blurb, ps in [
                       ('animals', 'The animals', 'Nose to tail down the full length of the pillow. The back shows the other side of the animal, head at the same end, with the DS mark on a navy circle in the lower right corner.', animals),
                       ('scenes', 'Scenes and gear', 'These five stand upright, and the back is a different picture: flip the tank, the diver, the mermaid, the kelp forest or the cenote.', scenes)])
    shop = (f'<p class="tw-shopset" style="margin-top:28px"><a class="btn" href="{SHOP}/collections/body-pillows" data-umami-event="pillows-shop-collection">Shop the body pillows</a></p>'
            if live else '')
    return f'''<main>
  <div class="deep hero-band"><div class="wrap">
    <div class="hero">
      <div class="hero-copy">
        <p class="eyebrow">Doolittle Scuba &middot; Body pillows</p>
        <h1>Hug a manatee.</h1>
        <p class="lede">{n} body pillows, 20 &times; 54 in and printed on both sides: a manatee, a whale shark and a giant Pacific octopus stretched the full 54 inches, plus a scuba tank, a hard-hat diver and a mermaid tail. There is a DS mark hidden on the front of every one. {pr} each, insert included.</p>
        <div class="cta">
          <a class="btn" data-umami-event="hero-pillows" href="#animals">The animals</a>
          <a class="btn ghost" data-umami-event="hero-pillows-scenes" href="#scenes">Scenes and gear</a>
        </div>
      </div>
      <figure class="sheet" style="margin:0">
        <div class="coord mono" aria-label="{n} body pillows, 20 by 54 inches, {pr} each">{n} BODY PILLOWS &nbsp;&middot;&nbsp; 20 &times; 54 IN &nbsp;&middot;&nbsp; {pr}</div>
        <img src="{hero}" alt="The {E(PILLOWS[0]["title"])} body pillow: the front above the back" width="1200" height="1200">
      </figure>
    </div>
  </div></div>
  <div class="wrap">

    <section id="pillows" aria-labelledby="pillows-h">
      <div class="head">
        <h2 id="pillows-h">The body pillows</h2>
        <p>Each picture shows the front of the pillow above its back. Tap one to see it large. {state}</p>
      </div>
{sets}
      {shop}
      <p class="dz-note">Previews made from our print files, not photographs. Pictures made, compiled and edited by Eric Doolittle. All artwork &copy; 2026 Doolittle Scuba L.L.C. Copying, printing or reuse of any design without written permission is prohibited.</p>
    </section>

    <section id="pillow-specs" aria-labelledby="specs-h">
      <div class="head"><h2 id="specs-h">The body pillow</h2></div>
      <dl class="bp-specs">
        <dt>Size</dt><dd>20 &times; 54 in</dd>
        <dt>Print</dt><dd>Edge to edge on both sides</dd>
        <dt>Cover</dt><dd>Soft microfiber with a concealed zipper, so it comes off for washing</dd>
        <dt>Insert</dt><dd>Included</dd>
        <dt>Made</dt><dd>Made to order</dd>
        <dt>Price</dt><dd>{pr}</dd>
      </dl>
    </section>

    <section id="make" aria-labelledby="make-h">
      <div class="head"><h2 id="make-h">More from the shop</h2></div>
      <div class="two">
        <div class="card">
          <h3>Blankets and pillows</h3>
          <p>Woven blankets and throw pillows in twelve house designs.</p>
          <a class="btn ghost" href="{SHOP}/collections/woven-home" data-umami-event="make-woven">See them in the shop</a>
        </div>
        <div class="card">
          <h3>Towels</h3>
          <p>Hanging hand towels for the boat rail and beach blanket towels for the sand.</p>
          <a class="btn ghost" href="/towels/" data-umami-event="make-towels">See the towels</a>
        </div>
      </div>
    </section>

  </div>
</main>'''


HEAD_TITLE = 'Body pillows: sea life at full length · Doolittle Scuba'
DESC = ('Two-sided 20 × 54 in body pillows: a manatee, a whale shark, a giant Pacific octopus, a scuba tank, a hard-hat '
        'diver, a mermaid tail and more. Printed edge to edge on both sides, with a hidden DS mark on every front.')


def build():
    src = open(f'{ROOT}/stickers/index.html', encoding='utf-8').read()
    head, rest = src.split('<main>', 1)
    tail = rest.split('</main>', 1)[1]
    head = re.sub(r'<title>.*?</title>', f'<title>{E(HEAD_TITLE)}</title>', head)
    head = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head)
    head = head.replace('https://doolittlescuba.com/stickers/', 'https://doolittlescuba.com/body-pillows/')
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\1Body pillows: sea life at full length', head)
    og = f'{CDN}{PILLOWS[0]["img"]}&amp;width=1200'
    head = re.sub(r'(<meta property="og:image" content=")[^"]*', lambda m: m.group(1) + og, head)
    head = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', r'\1The West Indian Manatee body pillow, front and back, on navy', head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  '<script type="application/ld+json">{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Body pillows · Doolittle Scuba", '
                  '"url": "https://doolittlescuba.com/body-pillows/", "description": "' + DESC.replace('"', '\\"') + '"}</script>', head, flags=re.S)
    head = re.sub(r'<style>\n/\* Stickers:.*?</style>', lambda m: STYLE, head, flags=re.S)
    assert '.bp-grid' in head, 'page style not placed'
    tail = re.sub(r"<script>DS\.lightbox\(\);.*?</script>", '<script>DS.lightbox();</script>', tail)
    os.makedirs(f'{ROOT}/body-pillows', exist_ok=True)
    open(f'{ROOT}/body-pillows/index.html', 'w', encoding='utf-8').write(head + main_block() + tail)
    print('body-pillows/index.html:', len(PILLOWS), 'pillows,', sum(1 for p in PILLOWS if p['live']), 'live')


if __name__ == '__main__':
    build()
