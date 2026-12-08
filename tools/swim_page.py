#!/usr/bin/env python3
"""The His & Hers Swim page, /swim/ (Eric, 4 Dec 2026: "Add these and beach blankets and body pillows to DoolittleScuba.com").

41 pairs, each a women's one-piece (hers) with men's swim trunks and board shorts (his) in a complementary pattern:
123 products, all-over printed to order by Printful (272, 571, 1483). Since 6 Dec 2026 the hers print is also on three
bikini sets (high-waisted 468, string 667, bandeau 870), 123 more products, so each pair shows six pieces. Every piece
is shown the same way: one front and one back mockup on navy (Eric, 6 Dec 2026). Shopify: tag series:swim-pairs, pairs share
set:NN, collection his-and-hers-swim. The list is tools/swim.json (pair name, hers / his design names, product handles,
Shopify image file names, trim colour); the images are the Shopify product mockups on the brand navy background.

Copy rule (Eric, 5 Dec 2026): the artwork credit is "made, compiled and edited by Eric"; never mention AI or
computer-generated imagery, and never say "drawn by hand" for this line.

The shell (head, status banner, nav, footer, scripts) is copied from stickers/index.html, as tools/towels_page.py does.
Cards link to the shop product pages; they carry no data-sku (sizes are picked in the shop).

  tools/swim_page.py      # (re)build swim/index.html, then tools/site_nav.py, tools/search_extra.py and tools/bust.py
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOP = 'https://shop.doolittlescuba.com'
CDN = 'https://cdn.shopify.com/s/files/1/0787/3350/8794/files/'
SETS = json.load(open(os.path.join(ROOT, 'tools', 'swim.json'), encoding='utf-8'))
# key, garment, price from, price to, sizes
KINDS = [('op', 'One-piece swimsuit', '$49', '$53', 'XS–3XL'),
         ('hw', 'High-waisted bikini', '$59', '$63', 'XS–3XL'),
         ('st', 'String bikini', '$49', '$59', '2XS–6XL'),
         ('bd', 'Bandeau bikini', '$55', '$65', '2XS–6XL'),
         ('tr', 'Swim trunks', '$68', '$78', '2XS–6XL'),
         ('bs', 'Board shorts', '$72', '$82', '2XS–6XL')]
E = html.escape


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def card(s, key, garment, price, top, sizes):
    p = s['p'][key]
    who, name = ('His', s['his']) if key in ('tr', 'bs') else ('Hers', s['hers'])
    front, back = (f'{CDN}{p["img"][v]}&width=1400' for v in ('front', 'back'))
    thumb = f'{CDN}{p["img"]["front"]}&width=600'
    url = f'{SHOP}/products/{p["handle"]}'
    cid = f'{slug(name)}-{key}'
    return (f'<figure class="sh sw" id="d-{cid}" data-kind="swim" data-line="swim" data-slug="{cid}" data-code="SWIM-{s["n"]}" data-set="{s["n"]}" data-style="{key}" data-price="{price}">'
            f'<button type="button" class="sh-img" data-front="{front}" data-back="{back}" '
            f'data-cap="{E(name)} — {garment.lower()} · {E(s["pair"])} · from {price}" data-umami-event="swim-open" data-umami-event-swim="{s["n"]}-{key}">'
            f'<img src="{thumb}" width="600" height="600" loading="lazy" decoding="async" draggable="false" alt="{E(name)} {garment.lower()}, {who.lower()} half of the {E(s["pair"])} pair: front mockup"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(name)}</span><span class="mono sw-who">{who}</span></span>'
            f'<span class="dz-s">{garment} · {sizes}</span>'
            f'<span class="sw-buy"><span class="price">{price}–{top}</span><a class="txt" href="{url}" data-umami-event="swim-shop" data-umami-event-swim="{s["n"]}-{key}">In the shop &rarr;</a></span>'
            f'<span class="sh-flip" role="group" aria-label="Show the front or the back"><button type="button" class="on" data-side="front" aria-pressed="true">Front</button>'
            f'<button type="button" data-side="back" aria-pressed="false">Back</button></span></figcaption></figure>')


STYLE = '''<style>
/* His & Hers Swim: brand navy, the mockups' own background */
.hero .sheet img{width:100%;height:auto;display:block;border-radius:3px;border:1px solid rgba(255,255,255,.14)}
.sw-pair{margin-top:clamp(26px,4vw,44px);scroll-margin-top:90px}
.sw-pair h3{font-size:var(--s2);color:var(--ink);display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
.sw-pair h3 .mono{font-size:var(--s-1);color:var(--muted)}
.sw-pair > p{color:var(--muted);max-width:72ch;margin:6px 0 14px}
.sw-grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:22px 20px;max-width:960px}
@media (max-width:640px){.sw-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 12px}}
.sw .sh-img{aspect-ratio:1;border:1px solid #1B2C52;border-radius:8px;background:#122A55;box-shadow:0 10px 22px -18px rgba(18,42,85,.5)}
.sw .sh-img img{border-radius:7px;object-fit:cover}
.sw-who{font-size:var(--s-1);color:var(--muted);margin-left:auto;text-transform:uppercase;letter-spacing:.06em}
.sw-buy{display:flex;align-items:baseline;gap:12px;margin-top:4px;flex-wrap:wrap}
.sw-buy .price{font-weight:700;color:#C8202A}
.sw-index{display:flex;flex-wrap:wrap;gap:8px 10px;margin:14px 0 0;padding:0;list-style:none;max-width:960px}
.sw-index a{display:inline-block;padding:5px 11px;border:1px solid var(--rule);border-radius:999px;font-size:var(--s-1);text-decoration:none;color:var(--ink)}
.sw-index a:hover{border-color:#C8202A;color:#C8202A}
.sw-specs{display:grid;grid-template-columns:max-content 1fr;gap:6px 18px;margin:0;max-width:72ch}
.sw-specs dt{font-family:var(--f-data,ui-monospace,monospace);font-size:var(--s-1);color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.sw-specs dd{margin:0}
/* 8 Dec 2026 (Eric: swim by style): the style row narrows every pair to one cut; ?style=tr opens that way */
.sw-styles{display:flex;flex-wrap:wrap;gap:8px 10px;margin:14px 0 0;padding:0;list-style:none;max-width:960px}
.sw-styles a{display:inline-block;padding:7px 14px;border:1px solid var(--rule);border-radius:999px;font-size:var(--s-1);text-decoration:none;color:var(--ink);font-weight:600}
.sw-styles a:hover{border-color:#C8202A;color:#C8202A}
.sw-styles a[aria-current="true"]{background:#C8202A;border-color:#C8202A;color:#fff}
#pairs[data-style="op"] .sw:not([data-style="op"]),#pairs[data-style="hw"] .sw:not([data-style="hw"]),#pairs[data-style="st"] .sw:not([data-style="st"]),
#pairs[data-style="bd"] .sw:not([data-style="bd"]),#pairs[data-style="tr"] .sw:not([data-style="tr"]),#pairs[data-style="bs"] .sw:not([data-style="bs"]),
#pairs[data-style="bikini"] .sw:not([data-style="hw"]):not([data-style="st"]):not([data-style="bd"]){display:none}
#pairs[data-style] .sw-pair{margin-top:0}
#pairs[data-style] .sw-pair > p,#pairs[data-style] .sw-index{display:none}
#pairs[data-style] .sw-pair h3{font-size:var(--s1);margin-top:22px}
/* one cut: a single grid of every pair's piece, not 41 one-card rows */
#pairs[data-style="op"],#pairs[data-style="hw"],#pairs[data-style="st"],#pairs[data-style="bd"],#pairs[data-style="tr"],#pairs[data-style="bs"]{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:22px 20px}
#pairs[data-style="op"] > *,#pairs[data-style="hw"] > *,#pairs[data-style="st"] > *,#pairs[data-style="bd"] > *,#pairs[data-style="tr"] > *,#pairs[data-style="bs"] > *{grid-column:1/-1}
#pairs[data-style="op"] .sw-pair,#pairs[data-style="hw"] .sw-pair,#pairs[data-style="st"] .sw-pair,#pairs[data-style="bd"] .sw-pair,#pairs[data-style="tr"] .sw-pair,#pairs[data-style="bs"] .sw-pair,#pairs[data-style="op"] .sw-grid,#pairs[data-style="hw"] .sw-grid,#pairs[data-style="st"] .sw-grid,#pairs[data-style="bd"] .sw-grid,#pairs[data-style="tr"] .sw-grid,#pairs[data-style="bs"] .sw-grid{display:contents}
#pairs[data-style="op"] .sw-pair h3,#pairs[data-style="hw"] .sw-pair h3,#pairs[data-style="st"] .sw-pair h3,#pairs[data-style="bd"] .sw-pair h3,#pairs[data-style="tr"] .sw-pair h3,#pairs[data-style="bs"] .sw-pair h3{display:none}
@media (max-width:900px){#pairs[data-style="op"],#pairs[data-style="hw"],#pairs[data-style="st"],#pairs[data-style="bd"],#pairs[data-style="tr"],#pairs[data-style="bs"]{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:640px){#pairs[data-style="op"],#pairs[data-style="hw"],#pairs[data-style="st"],#pairs[data-style="bd"],#pairs[data-style="tr"],#pairs[data-style="bs"]{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 12px}}
.sw-three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px;max-width:960px}
@media (max-width:760px){.sw-three{grid-template-columns:1fr}}
.sw-three h3{font-size:var(--s1);margin:0 0 8px}
</style>'''


def main_block():
    n = len(SETS)
    pairs = ''.join(
        f'<div class="sw-pair" id="pair-{s["n"]}"><h3>{E(s["pair"])} <span class="mono">pair {s["n"]}</span></h3>'
        f'<p>Hers: {E(s["hers"])}, as a one-piece or one of three bikini sets. His: {E(s["his"])}, as swim trunks or board shorts.</p>'
        f'<div class="sh-grid sw-grid">{"".join(card(s, *k) for k in KINDS)}</div></div>' for s in SETS)
    index = ''.join(f'<li><a href="#pair-{s["n"]}">{E(s["pair"])}</a></li>' for s in SETS)
    h = SETS[0]
    hero = f'{CDN}{h["p"]["op"]["img"]["front"]}&width=900'
    hero2 = f'{CDN}{h["p"]["bs"]["img"]["front"]}&width=900'
    return f'''<main>
  <div class="deep hero-band"><div class="wrap">
    <div class="hero">
      <div class="hero-copy">
        <p class="eyebrow">Doolittle Scuba &middot; His &amp; Hers Swim</p>
        <h1>Matched, not matching.</h1>
        <p class="lede">{n} swim pairs for two: a one-piece or a bikini for her and swim trunks or board shorts for him, in patterns that belong together without being the same. Pirates and mermaids, the kraken and the fleet, the wreck and the reef. Printed edge to edge and made to order, with a small DS mark on every piece.</p>
        <div class="cta">
          <a class="btn" data-umami-event="hero-swim" href="#pairs">See the pairs</a>
          <a class="btn ghost" data-umami-event="hero-swim-shop" href="{SHOP}/collections/his-and-hers-swim">Shop the collection</a>
        </div>
      </div>
      <figure class="sheet" style="margin:0">
        <div class="coord mono" aria-label="{n} pairs, {n * len(KINDS)} pieces, from $49">{n} PAIRS &nbsp;&middot;&nbsp; {n * len(KINDS)} PIECES &nbsp;&middot;&nbsp; FROM $49</div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">
          <img src="{hero}" alt="The {E(h["hers"])} one-piece swimsuit, front" width="900" height="900">
          <img src="{hero2}" alt="The {E(h["his"])} board shorts, front" width="900" height="900">
        </div>
      </figure>
    </div>
  </div></div>
  <div class="wrap">

    <section id="pairs" aria-labelledby="pairs-h">
      <div class="head">
        <h2 id="pairs-h">The pairs</h2>
        <p>Each pair is six pieces: her pattern on a one-piece and on high-waisted, string and bandeau bikini sets, and his pattern on swim trunks and on board shorts. Buy one piece or both halves. Tap a piece to see it large; switch a card to <em>Back</em> for the other side.</p>
      </div>
      <ul class="sw-styles" aria-label="Shop by style"><li><a href="/swim/#pairs" data-style="" data-umami-event="swim-style" data-umami-event-style="all">All pairs</a></li><li><a href="/swim/?style=op#pairs" data-style="op" data-umami-event="swim-style" data-umami-event-style="op">One-piece swimsuits</a></li><li><a href="/swim/?style=bikini#pairs" data-style="bikini" data-umami-event="swim-style" data-umami-event-style="bikini">Bikinis</a></li><li><a href="/swim/?style=hw#pairs" data-style="hw" data-umami-event="swim-style" data-umami-event-style="hw">High-waisted</a></li><li><a href="/swim/?style=st#pairs" data-style="st" data-umami-event="swim-style" data-umami-event-style="st">String</a></li><li><a href="/swim/?style=bd#pairs" data-style="bd" data-umami-event="swim-style" data-umami-event-style="bd">Bandeau</a></li><li><a href="/swim/?style=tr#pairs" data-style="tr" data-umami-event="swim-style" data-umami-event-style="tr">Swim trunks</a></li><li><a href="/swim/?style=bs#pairs" data-style="bs" data-umami-event="swim-style" data-umami-event-style="bs">Board shorts</a></li></ul>
      <ul class="sw-index" aria-label="Jump to a pair">{index}</ul>
{pairs}
      <p class="tw-shopset" style="margin-top:28px"><a class="btn" href="{SHOP}/collections/his-and-hers-swim" data-umami-event="swim-shop-collection">Shop all {n} pairs</a></p>
      <p class="dz-note">Printful&rsquo;s mockups of our print files, not photographs. Patterns made, compiled and edited by Eric Doolittle. All artwork &copy; 2026 Doolittle Scuba L.L.C. Copying, printing or reuse of any design without written permission is prohibited.</p>
    </section>

    <section id="swim-specs" aria-labelledby="specs-h">
      <div class="head"><h2 id="specs-h">The six pieces</h2></div>
      <div class="sw-three">
        <div>
          <h3>One-piece swimsuit</h3>
          <dl class="sw-specs">
            <dt>Sizes</dt><dd>XS to 3XL</dd>
            <dt>Fit</dt><dd>Scoop neck, low scoop back, cheeky cut</dd>
            <dt>Fabric</dt><dd>Polyester and elastane, four-way stretch, chlorine-resistant; double-layer front</dd>
            <dt>Price</dt><dd>$49 (2XL $51, 3XL $53)</dd>
          </dl>
        </div>
        <div>
          <h3>High-waisted bikini</h3>
          <dl class="sw-specs">
            <dt>Sizes</dt><dd>XS to 3XL</dd>
            <dt>Fit</dt><dd>Scoop top with removable pads, high-waisted bottom</dd>
            <dt>Fabric</dt><dd>Polyester and elastane, double-layered</dd>
            <dt>Price</dt><dd>$59 (2XL $61, 3XL $63)</dd>
          </dl>
        </div>
        <div>
          <h3>String bikini</h3>
          <dl class="sw-specs">
            <dt>Sizes</dt><dd>2XS to 6XL</dd>
            <dt>Fit</dt><dd>Triangle top with removable pads; ties you can style several ways</dd>
            <dt>Fabric</dt><dd>Polyester and elastane, double-layered, UPF 50+</dd>
            <dt>Price</dt><dd>$49, plus $2 a size above XL</dd>
          </dl>
        </div>
        <div>
          <h3>Bandeau bikini</h3>
          <dl class="sw-specs">
            <dt>Sizes</dt><dd>2XS to 6XL</dd>
            <dt>Fit</dt><dd>Strapless top, V-cut bottom with a high leg</dd>
            <dt>Fabric</dt><dd>Polyester and elastane, soft and stretchy, UPF 50+</dd>
            <dt>Price</dt><dd>$55, plus $2 a size above XL</dd>
          </dl>
        </div>
        <div>
          <h3>Swim trunks</h3>
          <dl class="sw-specs">
            <dt>Sizes</dt><dd>2XS to 6XL</dd>
            <dt>Fit</dt><dd>Elastic waist with drawcord, mesh liner, mesh pockets</dd>
            <dt>Fabric</dt><dd>Recycled polyester and spandex, quick-drying, UPF 50+</dd>
            <dt>Price</dt><dd>$68, plus $2 a size above XL</dd>
          </dl>
        </div>
        <div>
          <h3>Board shorts</h3>
          <dl class="sw-specs">
            <dt>Sizes</dt><dd>2XS to 6XL</dd>
            <dt>Fit</dt><dd>Longer leg, drawcord waist, side pockets and a flap pocket at the back</dd>
            <dt>Fabric</dt><dd>Polyester and spandex, quick-drying</dd>
            <dt>Price</dt><dd>$72, plus $2 a size above XL</dd>
          </dl>
        </div>
      </div>
      <p class="dz-note" style="margin-top:16px">All six are printed to order by Printful. Board shorts take longer to arrive than the other two. Light and white areas of any printed swimwear can be less opaque when wet.</p>
    </section>

    <section id="make" aria-labelledby="make-h">
      <div class="head"><h2 id="make-h">More from the shop</h2></div>
      <div class="two">
        <div class="card">
          <h3>Rash guards</h3>
          <p>The Signature Series dive sites, all-over printed on five cuts of rash guard.</p>
          <a class="btn ghost" href="/rash-guards/" data-umami-event="make-rash-guards">See the rash guards</a>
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


HEAD_TITLE = 'His & Hers Swim: matched swim pairs · Doolittle Scuba'
DESC = ('Swim pairs for two: a one-piece or bikini for her and swim trunks or board shorts for him, in complementary '
        'patterns from pirates and mermaids to the wreck and the reef. 41 pairs, printed edge to edge and made to order, from $49.')


SWIM_JS = r'''<script>DS.lightbox();
(function(){var sec=document.getElementById('pairs'),links=document.querySelectorAll('.sw-styles a');
function set(k){if(k)sec.setAttribute('data-style',k);else sec.removeAttribute('data-style');
for(var i=0;i<links.length;i++){if(links[i].getAttribute('data-style')===k)links[i].setAttribute('aria-current','true');else links[i].removeAttribute('aria-current');}}
var ok={op:1,bikini:1,hw:1,st:1,bd:1,tr:1,bs:1},q=(/[?&]style=([a-z]+)/.exec(location.search)||[])[1]||'';set(ok[q]?q:'');
for(var i=0;i<links.length;i++)links[i].addEventListener('click',function(e){e.preventDefault();var k=this.getAttribute('data-style');set(k);
try{history.replaceState(null,'',k?'/swim/?style='+k:'/swim/');}catch(x){}});})();</script>'''


def build():
    src = open(f'{ROOT}/stickers/index.html', encoding='utf-8').read()
    head, rest = src.split('<main>', 1)
    tail = rest.split('</main>', 1)[1]
    head = re.sub(r'<title>.*?</title>', f'<title>{E(HEAD_TITLE)}</title>', head)
    head = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head)
    head = head.replace('https://doolittlescuba.com/stickers/', 'https://doolittlescuba.com/swim/')
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\1His &amp; Hers Swim: matched swim pairs', head)
    og = f'{CDN}{SETS[0]["p"]["op"]["img"]["front"]}&amp;width=1200'
    head = re.sub(r'(<meta property="og:image" content=")[^"]*', lambda m: m.group(1) + og, head)
    head = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', r'\1The Mermaid Treasury one-piece swimsuit on navy', head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  '<script type="application/ld+json">{"@context": "https://schema.org", "@type": "CollectionPage", "name": "His & Hers Swim · Doolittle Scuba", '
                  '"url": "https://doolittlescuba.com/swim/", "description": "' + DESC.replace('"', '\\"') + '"}</script>', head, flags=re.S)
    head = re.sub(r'<style>\n/\* Stickers:.*?</style>', lambda m: STYLE, head, flags=re.S)
    assert '.sw-pair' in head, 'page style not placed'
    tail = re.sub(r"<script>DS\.lightbox\(\);.*?</script>", lambda m: SWIM_JS, tail)
    os.makedirs(f'{ROOT}/swim', exist_ok=True)
    open(f'{ROOT}/swim/index.html', 'w', encoding='utf-8').write(head + main_block() + tail)
    print('swim/index.html:', len(SETS), 'pairs,', len(SETS) * len(KINDS), 'pieces')


if __name__ == '__main__':
    build()
