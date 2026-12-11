#!/usr/bin/env python3
"""The masks page, /masks/ (Eric, 11 Dec 2026: "Add these masks and balaclavas to the shop and website as coming soon").

The sea characters, printed to order by PrintKK on two blanks:
  DS-MASK-NN  full-head mesh face mask ("Mesh Funny Face Mask", one size)      13 characters
  DS-BAL-NN   balaclava with an open eye slot ("Funny Balaclava Ski Mask")     6 characters (no eye-joke characters:
              the open slot removes the joke, Eric 10 Dec 2026)
The list is tools/masks.json (code, design, kind mask|balaclava, blurb, PrintKK design code, live, handle, price).
Images: img/masks/ds-mask-NN-front-back.webp and ds-bal-NN-front-back.webp (the front panel beside the back panel, cut
from the print files; the balaclava preview shows the open eye slot), each with a -t thumbnail.

While a piece is held in the shop (tag hold:coming-soon) its card says "Coming soon" and has no shop link; set
"live": true in the json when its sample passes and re-run.

The shell is copied from stickers/index.html, as tools/luggage_covers_page.py does.

  tools/masks_page.py      # (re)build masks/index.html, then tools/site_nav.py, tools/search_extra.py, tools/bust.py
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOP = 'https://shop.doolittlescuba.com'
ITEMS = json.load(open(os.path.join(ROOT, 'tools', 'masks.json'), encoding='utf-8'))
E = html.escape
KINDS = [('mask', 'mesh-masks', 'Mesh face masks', 'mesh face mask',
          'A stretch mesh mask that covers the whole head. The face is printed on the front and the back of the head on the back.'),
         ('balaclava', 'balaclavas', 'Balaclavas', 'balaclava',
          'The same characters on a stretch balaclava with an open eye slot, so the eyes looking out are yours.')]


def price(c):
    p = c.get('price')
    return ('$' + str(p).rstrip('0').rstrip('.') if isinstance(p, float) else '$' + str(p)) if p else ''


def card(c):
    kind = next(k for k in KINDS if k[0] == c['kind'])
    n = c['code'].lower()
    slug = re.sub(r'[^a-z0-9]+', '-', c['design'].lower()).strip('-') + '-' + kind[3].replace(' ', '-')
    pr = price(c)
    buy = (f'<a class="txt" href="{SHOP}/products/{c["handle"]}" data-umami-event="mask-shop" data-umami-event-mask="{c["code"]}">In the shop &rarr;</a>'
           if c.get('live') and c.get('handle') else '<span class="bp-soon">Coming soon</span>')
    cap = f'{E(c["design"])} {kind[3]}' + (f' · {pr}' if pr else '')
    return (f'<figure class="sh mk" id="d-{slug}" data-kind="{c["kind"]}" data-line="masks" data-slug="{slug}" data-code="{c["code"]}"'
            + (f' data-price="{pr}"' if pr else '') + '>'
            f'<button type="button" class="sh-img" data-front="/img/masks/{n}-front-back.webp" data-cap="{cap} · front and back" '
            f'data-umami-event="mask-open" data-umami-event-mask="{c["code"]}">'
            f'<img src="/img/masks/{n}-front-back-t.webp" width="800" height="600" loading="lazy" decoding="async" draggable="false" alt="{E(c["design"])} {kind[3]}: the front beside the back"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(c["design"])}</span><span class="mono bp-code">{c["code"]}</span></span>'
            f'<span class="dz-s">{E(c["blurb"])}</span>'
            f'<span class="bp-buy">' + (f'<span class="price">{pr}</span>' if pr else '') + f'{buy}</span></figcaption></figure>')


STYLE = '''<style>
/* Masks: brand navy; each card is the front panel beside the back panel */
.hero .sheet img{width:100%;height:auto;display:block;border-radius:3px;border:1px solid rgba(255,255,255,.14)}
.bp-grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:26px 22px;max-width:1040px}
@media (max-width:820px){.bp-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 12px}}
@media (max-width:460px){.bp-grid{grid-template-columns:1fr}}
.mk .sh-img{aspect-ratio:4/3;border:1px solid #1B2C52;border-radius:8px;background:#0E1B33;box-shadow:0 10px 22px -18px rgba(18,42,85,.5)}
.mk .sh-img img{border-radius:7px;object-fit:contain}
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
    n, live = len(ITEMS), sum(1 for c in ITEMS if c.get('live'))
    by = {k[0]: [c for c in ITEMS if c['kind'] == k[0]] for k in KINDS}
    assert sum(len(v) for v in by.values()) == n, 'a piece has no kind'
    nm, nb = len(by['mask']), len(by['balaclava'])
    state = (f'All {n} are in the shop now.' if live == n else
             f'{live} are in the shop now; the rest are marked Coming soon.' if live else
             'The first samples are on their way to us, so every one is marked Coming soon until they pass.')
    jump = ''.join(f'<a class="chip" href="#{sid}" data-umami-event="mask-set" data-umami-event-set="{sid}">{name} <span class="mono">{len(by[k])}</span></a>'
                   for k, sid, name, _, _ in KINDS)
    sets = ''.join(f'<div class="bp-set" id="{sid}"><h3>{name} <span class="mono">{len(by[k])}</span></h3><p>{blurb}</p>'
                   f'<div class="sh-grid bp-grid">{"".join(card(c) for c in by[k])}</div></div>'
                   for k, sid, name, _, blurb in KINDS)
    shop = (f'<p class="tw-shopset" style="margin-top:28px"><a class="btn" href="{SHOP}/collections/masks" data-umami-event="mask-shop-collection">Shop the masks</a></p>'
            if live else '')
    pm, pb = price(by['mask'][0]), price(by['balaclava'][0])
    return f'''<main>
  <div class="deep hero-band"><div class="wrap">
    <div class="hero">
      <div class="hero-copy">
        <p class="eyebrow">Doolittle Scuba &middot; Masks</p>
        <h1>Come up as somebody else.</h1>
        <p class="lede">{nm} sea characters to pull over your head: a merman king, a siren, an admiral in a powdered wig, a pirate with two eye patches and the keeper of the locker himself. Each one is a full-head mesh mask with the face on the front and the back of the head on the back. {nb} of them also come as a balaclava with an open eye slot.</p>
        <div class="cta">
          <a class="btn" data-umami-event="hero-masks" href="#masks">See the characters</a>
          <a class="btn ghost" data-umami-event="hero-masks-specs" href="#mask-specs">The details</a>
        </div>
      </div>
      <figure class="sheet" style="margin:0">
        <div class="coord mono" aria-label="{nm} mesh face masks and {nb} balaclavas, one size">{nm} MASKS &nbsp;&middot;&nbsp; {nb} BALACLAVAS &nbsp;&middot;&nbsp; ONE SIZE</div>
        <img src="/img/masks/ds-mask-01-front-back.webp" alt="The Merman King mesh face mask: the front beside the back" width="1600" height="1200" style="background:#0E1B33">
      </figure>
    </div>
  </div></div>
  <div class="wrap">

    <section id="masks" aria-labelledby="masks-h">
      <div class="head">
        <h2 id="masks-h">The sea characters</h2>
        <p>Each card shows the front of the piece beside its back. Tap one to see it large. {state}</p>
      </div>
      <div class="lc-jump">{jump}</div>
{sets}
      {shop}
      <p class="dz-note">Previews made from our print files, not photographs. Pictures made, compiled and edited by Eric Doolittle. All artwork &copy; 2026 Doolittle Scuba L.L.C. Copying, printing or reuse of any design without written permission is prohibited.</p>
    </section>

    <section id="mask-specs" aria-labelledby="specs-h">
      <div class="head"><h2 id="specs-h">The details</h2></div>
      <dl class="bp-specs">
        <dt>Mesh mask</dt><dd>Stretch mesh that covers the whole head, printed on the front and the back</dd>
        <dt>Balaclava</dt><dd>Stretch balaclava with an open eye slot, printed on the front and the back</dd>
        <dt>Size</dt><dd>One size, for most adults</dd>
        <dt>Mark</dt><dd>The DS mark sits low on the back of every piece</dd>
        <dt>Made</dt><dd>Made to order</dd>
        <dt>Price</dt><dd>Planned: mesh mask {pm}, balaclava {pb}</dd>
        <dt>Use</dt><dd>For dressing up on dry land and on the boat. Not a dive mask.</dd>
      </dl>
    </section>

    <section id="make" aria-labelledby="make-h">
      <div class="head"><h2 id="make-h">More from the shop</h2></div>
      <div class="two">
        <div class="card">
          <h3>Caps &amp; beanies</h3>
          <p>The other thing we make for your head: embroidered caps, beanies and a visor.</p>
          <a class="btn ghost" href="/caps/" data-umami-event="make-caps">See the caps</a>
        </div>
        <div class="card">
          <h3>Luggage covers</h3>
          <p>Stretch covers that make the dive bag look like something else on carousel 3.</p>
          <a class="btn ghost" href="/luggage-covers/" data-umami-event="make-luggage">See the luggage covers</a>
        </div>
      </div>
    </section>

  </div>
</main>'''


HEAD_TITLE = 'Sea character masks and balaclavas · Doolittle Scuba'
DESC = ('Full-head mesh face masks and balaclavas printed front and back with sea characters: a merman king, a siren, '
        'an admiral, pirates and the keeper of the locker. One size. Coming soon.')


def build():
    src = open(f'{ROOT}/stickers/index.html', encoding='utf-8').read()
    head, rest = src.split('<main>', 1)
    tail = rest.split('</main>', 1)[1]
    head = re.sub(r'<title>.*?</title>', f'<title>{E(HEAD_TITLE)}</title>', head)
    head = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head)
    head = head.replace('https://doolittlescuba.com/stickers/', 'https://doolittlescuba.com/masks/')
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\1Sea character masks and balaclavas', head)
    head = re.sub(r'(<meta property="og:image" content=")[^"]*', r'\1https://doolittlescuba.com/img/masks/ds-mask-01-front-back.webp', head)
    head = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', r'\1The Merman King mesh face mask: the front beside the back', head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  '<script type="application/ld+json">{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Masks · Doolittle Scuba", '
                  '"url": "https://doolittlescuba.com/masks/", "description": "' + DESC.replace('"', '\\"') + '"}</script>', head, flags=re.S)
    head = re.sub(r'<style>\n/\* Stickers:.*?</style>', lambda m: STYLE, head, flags=re.S)
    assert '.bp-grid' in head, 'page style not placed'
    tail = re.sub(r"<script>DS\.lightbox\(\);.*?</script>", '<script>DS.lightbox();</script>', tail)
    os.makedirs(f'{ROOT}/masks', exist_ok=True)
    open(f'{ROOT}/masks/index.html', 'w', encoding='utf-8').write(head + main_block() + tail)
    print('masks/index.html:', len(ITEMS), 'pieces,', sum(1 for c in ITEMS if c.get('live')), 'live')


if __name__ == '__main__':
    build()
