#!/usr/bin/env python3
"""The His & Hers Swim page, /swim/ (Eric, 4 Dec 2026: "Add these and beach blankets and body pillows to DoolittleScuba.com").

41 pairs, each a women's one-piece (hers) with men's swim trunks and board shorts (his) in a complementary pattern:
123 products, all-over printed to order by Printful (272, 571, 1483). Since 6 Dec 2026 the hers print is also on three
bikini sets (high-waisted 468, string 667, bandeau 870), 123 more products, so each pair shows six pieces. Every piece
is shown the same way: one front and one back mockup on navy (Eric, 6 Dec 2026). Shopify: tag series:swim-pairs, pairs share
set:NN, collection his-and-hers-swim. The list is tools/swim.json (pair name, hers / his design names, product handles,
Shopify image file names, trim colour); the images are the Shopify product mockups on the brand navy background.

11 Dec 2026 (Eric: "Add these items to the shop and website as coming soon"): three more pieces for her in every pair,
made to order by PrintKK and not on sale yet: an off-shoulder ruffle one-piece (one card per ruffle style Eric picked,
74 in all), a long sleeve two-piece (41) and a coverup (42; pair 29 has a second one in his print). The list is
tools/kk_swim.json; their Shopify images are in tools/kk_swim_images.json (written from the listing job's report).
Their cards say "Coming soon" and link to the shop listing, which says the same (tag hold:coming-soon). These pieces
are shown worn, with no face in the picture (Eric, 10 Dec 2026); the ruffle one-piece leads with its flat front and back.

12 Dec 2026 (Eric: "All approved add to all standard stock and site products applicable"): the Printful pieces got
Printful's own model photos, cropped below the chin and set on the store navy (tools/onbody_add.py, run on the
onbody-assets branch). In swim.json their img has wf / wb (worn front / back) beside the flat front / back; a card shows
the worn pair when it has one. Board shorts have no model photo on Printful and keep the flat mockups.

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
# 11 Dec 2026: the Coming soon pieces. key, garment, price, sizes
KK = json.load(open(os.path.join(ROOT, 'tools', 'kk_swim.json'), encoding='utf-8'))
# 22 Dec 2026 (Eric: "Publish all 41"): the swim dress in every pair, $59, Coming soon
KK += json.load(open(os.path.join(ROOT, 'tools', 'kk_swim_dress.json'), encoding='utf-8'))
KKIMG = json.load(open(os.path.join(ROOT, 'tools', 'kk_swim_images.json'), encoding='utf-8'))
# 23 Dec 2026 (Eric: "publish all"): the Freedom Of series, 12 sets, Keyhole among them; the 41 pairs are now "A Tale Of"
FREE = json.load(open(os.path.join(ROOT, 'tools', 'freedom_of.json'), encoding='utf-8'))
KK_KINDS = {'rop': ('Ruffle one-piece', '$49', 'XS–2XL'), 'ls2': ('Long sleeve two-piece', '$59', 'S–2XL'), 'sdr': ('Swim dress', '$59', 'S–2XL'), 'cov': ('Swim coverup', '$39', 'One size')}
STYLE_KEYS = [k[0] for k in KINDS] + list(KK_KINDS)
E = html.escape


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def card(s, key, garment, price, top, sizes):
    p = s['p'][key]
    who, name = ('His', s['his']) if key in ('tr', 'bs') else ('Hers', s['hers'])
    # 12 Dec 2026: pieces with on-body photos (no face shown) open on the worn front, like the shop listing; 13 Dec (Eric:
    # "These images should be added in addition to the other product images") the flat front and back stay on the card
    # beside them. Board shorts have no Printful model photo and keep the flat mockups only.
    I = p['img']; W = bool(I.get('wf'))
    front, back = (f'{CDN}{I[v]}&width=1400' for v in ('front', 'back'))
    worn = f' data-worn="{CDN}{I["wf"]}&width=1400" data-wornback="{CDN}{I["wb"]}&width=1400" data-side="worn"' if W else ''
    thumb = f'{CDN}{I["wf" if W else "front"]}&width=600'
    view = 'worn, front' if W else 'front mockup'
    flip = ((f'<button type="button" class="on" data-side="worn" aria-pressed="true">Worn</button>'
             f'<button type="button" data-side="wornback" aria-pressed="false">Worn back</button>'
             f'<button type="button" data-side="front" aria-pressed="false">Front</button>') if W else
            f'<button type="button" class="on" data-side="front" aria-pressed="true">Front</button>')
    url = f'{SHOP}/products/{p["handle"]}'
    cid = f'{slug(name)}-{key}'
    return (f'<figure class="sh sw" id="d-{cid}" data-kind="swim" data-line="swim" data-slug="{cid}" data-code="SWIM-{s["n"]}" data-set="{s["n"]}" data-style="{key}" data-price="{price}">'
            f'<button type="button" class="sh-img" data-front="{front}" data-back="{back}"{worn} '
            f'data-cap="{E(name)} — {garment.lower()} · {E(s["pair"])} · from {price}" data-umami-event="swim-open" data-umami-event-swim="{s["n"]}-{key}">'
            f'<img src="{thumb}" width="600" height="600" loading="lazy" decoding="async" draggable="false" alt="{E(name)} {garment.lower()}, {who.lower()} half of the {E(s["pair"])} pair: {view}"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(name)}</span><span class="mono sw-who">{who}</span></span>'
            f'<span class="dz-s">{garment} · {sizes}</span>'
            f'<span class="sw-buy"><span class="price">{price}–{top}</span><a class="txt" href="{url}" data-umami-event="swim-shop" data-umami-event-swim="{s["n"]}-{key}">In the shop &rarr;</a></span>'
            f'<span class="sh-flip" role="group" aria-label="Show the suit worn, or the front or back mockup">{flip}'
            f'<button type="button" data-side="back" aria-pressed="false">Back</button></span></figcaption></figure>')


def kk_card(s, e):
    """A Coming soon piece: same card as the others, with the Coming soon tag beside the shop link."""
    garment, price, sizes = KK_KINDS[e['kind']]
    name = s['his'] if e.get('his') else s['hers']
    what = garment + (f', {e["variant"]}' if e.get('variant') else '') + (' in his print' if e.get('his') else '')
    front, back = (f'{CDN}{u}&width=1400' for u in KKIMG[e['key']])
    thumb = f'{CDN}{KKIMG[e["key"]][0]}&width=600'
    url = f'{SHOP}/products/{e["handle"]}'
    cid = slug(name) + '-' + e['kind'] + (('-' + slug(e['variant'])) if e.get('variant') else '')
    ev = f'{s["n"]}-{e["kind"]}{e.get("letter", "")}'
    view = 'front' if e['kind'] == 'rop' else 'worn, front'
    return (f'<figure class="sh sw" id="d-{cid}" data-kind="swim" data-line="swim" data-slug="{cid}" data-code="SWIM-{s["n"]}" data-set="{s["n"]}" data-style="{e["kind"]}" data-price="{price}">'
            f'<button type="button" class="sh-img" data-front="{front}" data-back="{back}" '
            f'data-cap="{E(name)} — {E(what.lower())} · {E(s["pair"])} · {price} · coming soon" data-umami-event="swim-open" data-umami-event-swim="{ev}">'
            f'<img src="{thumb}" width="600" height="600" loading="lazy" decoding="async" draggable="false" alt="{E(name)} {E(what.lower())}, part of the {E(s["pair"])} pair: {view}"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(name)}</span><span class="mono sw-who">Hers</span></span>'
            f'<span class="dz-s">{E(what)} · {sizes}</span>'
            f'<span class="sw-buy"><span class="price">{price}</span><span class="sw-soon">Coming soon</span><a class="txt" href="{url}" data-umami-event="swim-shop" data-umami-event-swim="{ev}">In the shop &rarr;</a></span>'
            f'<span class="sh-flip" role="group" aria-label="Show the front or the back"><button type="button" class="on" data-side="front" aria-pressed="true">Front</button>'
            f'<button type="button" data-side="back" aria-pressed="false">Back</button></span></figcaption></figure>')


def tale(pair):
    """'Plunder & Pearl' -> 'A Tale of Plunder & Pearl' (the same rule as tools/swim_series.py)."""
    return 'A Tale of ' + re.sub(r'(^|& )The ', r'\1the ', pair)


def free_card(t, e):
    """One suit of a Freedom Of set: the kk_card look. All Coming soon."""
    his = e['kind'] in ('tr', 'bs')
    who, name = ('His', t['his']) if his else ('Hers', t['hers'])
    front, back = (f'{CDN}{u}&width=1400' for u in e['img'])
    price = e['price'] + (f'–{e["top"]}' if e.get('top') else '')
    what = e['garment'] + (f', {e["variant"]}' if e.get('variant') else '')
    cid = slug(name) + '-' + e['kind'] + (('-' + slug(e['variant'])) if e.get('variant') else '')
    ev = f'f{t["n"]}-{cid}'
    view = 'front' if e['kind'] in ('bs', 'rop', 'sdr') else 'worn, front'
    return (f'<figure class="sh sw" id="d-{cid}" data-kind="swim" data-line="swim" data-slug="{cid}" data-code="PAT-{t["n"]}" data-set="f{t["n"]}" data-style="{e["kind"]}" data-price="{e["price"]}">'
            f'<button type="button" class="sh-img" data-front="{front}" data-back="{back}" '
            f'data-cap="{E(name)} — {E(what.lower())} · {E(t["title"])} · {price} · coming soon" data-umami-event="swim-open" data-umami-event-swim="{ev}">'
            f'<img src="{CDN}{e["img"][0]}&width=600" width="600" height="600" loading="lazy" decoding="async" draggable="false" alt="{E(name)} {E(what.lower())}, part of the {E(t["title"])} set: {view}"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(name)}</span><span class="mono sw-who">{who}</span></span>'
            f'<span class="dz-s">{E(what)} · {e["sizes"]}</span>'
            f'<span class="sw-buy"><span class="price">{price}</span><span class="sw-soon">Coming soon</span><a class="txt" href="{SHOP}/products/{e["handle"]}" data-umami-event="swim-shop" data-umami-event-swim="{ev}">In the shop &rarr;</a></span>'
            f'<span class="sh-flip" role="group" aria-label="Show the front or the back"><button type="button" class="on" data-side="front" aria-pressed="true">Front</button>'
            f'<button type="button" data-side="back" aria-pressed="false">Back</button></span></figcaption></figure>')


def _each(suffix):
    return ','.join(f'#pairs[data-style="{k}"]{suffix}' for k in STYLE_KEYS)


STYLE = '''<style>
/* His & Hers Swim: brand navy, the mockups' own background */
.hero .sheet img{width:100%;height:auto;display:block;border-radius:3px;border:1px solid rgba(255,255,255,.14)}
.sw-pair{margin-top:clamp(26px,4vw,44px);scroll-margin-top:90px}
.sw-pair h3{font-size:var(--s2);color:var(--ink);display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
.sw-pair h3 .mono{font-size:var(--s-1);color:var(--muted)}
.sw-pair > p{color:var(--muted);max-width:72ch;margin:6px 0 14px}
.sw-grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:22px 20px;max-width:960px}
@media (max-width:640px){.sw-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 12px}.sw .sh-flip{flex-wrap:wrap;border-radius:14px;max-width:100%}.sw .sh-flip button{padding:6px 8px;flex:1 0 auto}}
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
%%HIDE%%
#pairs[data-style] .sw-pair{margin-top:0}
#pairs[data-style] .sw-pair > p,#pairs[data-style] .sw-index{display:none}
#pairs[data-style] .sw-pair h3{font-size:var(--s1);margin-top:22px}
/* one cut: a single grid of every pair's piece, not 41 one-card rows */
%%ONE%%{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:22px 20px}
%%ONE_ALL%%{grid-column:1/-1}
%%ONE_PAIR%%,%%ONE_GRID%%{display:contents}
%%ONE_H3%%{display:none}
@media (max-width:900px){%%ONE%%{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:640px){%%ONE%%{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 12px}}
/* 23 Dec 2026: the two series */
.sw-series{margin:clamp(34px,5vw,60px) 0 0;scroll-margin-top:90px;display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}
.sw-series .mono{font-size:var(--s-1);color:var(--muted)}
.sw-series-p{color:var(--muted);max-width:72ch;margin:6px 0 0}
#pairs[data-style] .sw-series-p{display:none}
#keyhole{position:absolute;scroll-margin-top:90px}
/* 11 Dec 2026: the Coming soon pieces */
.sw-soon{font-family:var(--f-data,ui-monospace,monospace);font-size:var(--s-1);text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.sw-pair > p.sw-soon-h{font-family:var(--f-data,ui-monospace,monospace);font-size:var(--s-1);text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin:22px 0 12px}
.sw-three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px;max-width:960px}
@media (max-width:760px){.sw-three{grid-template-columns:1fr}}
.sw-three h3{font-size:var(--s1);margin:0 0 8px}
</style>'''
STYLE = (STYLE.replace('%%HIDE%%', ','.join(f'#pairs[data-style="{k}"] .sw:not([data-style="{k}"])' for k in STYLE_KEYS)
                                    + ',#pairs[data-style="bikini"] .sw:not([data-style="hw"]):not([data-style="st"]):not([data-style="bd"]){display:none}')
         .replace('%%ONE_ALL%%', _each(' > *')).replace('%%ONE_PAIR%%', _each(' .sw-pair')).replace('%%ONE_GRID%%', _each(' .sw-grid'))
         .replace('%%ONE_H3%%', _each(' .sw-pair h3')).replace('%%ONE%%', _each('')))


def main_block():
    n = len(SETS)
    pairs = ''.join(
        f'<div class="sw-pair" id="pair-{s["n"]}"><h3>{E(tale(s["pair"]))} <span class="mono">pair {s["n"]}</span></h3>'
        f'<p>Hers: {E(s["hers"])}, as a one-piece or one of three bikini sets. His: {E(s["his"])}, as swim trunks or board shorts.</p>'
        f'<div class="sh-grid sw-grid">{"".join(card(s, *k) for k in KINDS)}</div>'
        f'<p class="sw-soon-h">Coming soon for her</p>'
        f'<div class="sh-grid sw-grid">{"".join(kk_card(s, e) for e in KK if e["n"] == s["n"])}</div></div>' for s in SETS)
    index = ''.join(f'<li><a href="#pair-{s["n"]}">{E(s["pair"])}</a></li>' for s in SETS)
    free = ''.join(
        f'<div class="sw-pair" id="freedom-{t["n"]}">{"<span id=keyhole></span>" if t["n"] == "09" else ""}<h3>{E(t["title"])}</h3><p>{E(t["line"])}</p>'
        f'<div class="sh-grid sw-grid">{"".join(free_card(t, e) for e in t["pieces"])}</div></div>' for t in FREE)
    findex = ''.join(f'<li><a href="#freedom-{t["n"]}">{E(t["title"])}</a></li>' for t in FREE)
    nf = sum(len(t['pieces']) for t in FREE)
    h = SETS[0]
    hero = f'{CDN}{h["p"]["op"]["img"]["front"]}&width=900'
    hero2 = f'{CDN}{h["p"]["bs"]["img"]["front"]}&width=900'
    return f'''<main>
  <div class="deep hero-band"><div class="wrap">
    <div class="hero">
      <div class="hero-copy">
        <p class="eyebrow">Doolittle Scuba &middot; His &amp; Hers Swim</p>
        <h1>Matched, not matching.</h1>
        <p class="lede">A Tale Of is {n} swim pairs for two: a one-piece or a bikini for her and swim trunks or board shorts for him, in patterns that belong together without being the same. Pirates and mermaids, the kraken and the fleet, the wreck and the reef. Now also Freedom Of: {len(FREE)} more sets for two, coming soon. Printed edge to edge and made to order, with a small DS mark on every piece.</p>
        <div class="cta">
          <a class="btn" data-umami-event="hero-swim" href="#pairs">See the pairs</a>
          <a class="btn ghost" data-umami-event="hero-swim-freedom" href="#freedom">See Freedom Of</a>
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
        <h2 id="pairs-h">The sets</h2>
        <p>Two series: <a href="#tales">A Tale Of</a>, {n} pairs, and <a href="#freedom">Freedom Of</a>, {len(FREE)} sets. In A Tale Of, each pair is six pieces: her pattern on a one-piece and on high-waisted, string and bandeau bikini sets, and his pattern on swim trunks and on board shorts. Buy one piece or both halves. Coming soon for her in every pair: an off-shoulder ruffle one-piece, a long sleeve two-piece, a swim dress and a coverup made to go with them. Tap a piece to see it large; switch a card to <em>Back</em> for the other side.</p>
      </div>
      <ul class="sw-styles" aria-label="Shop by style"><li><a href="/swim/#pairs" data-style="" data-umami-event="swim-style" data-umami-event-style="all">All sets</a></li><li><a href="/swim/?style=op#pairs" data-style="op" data-umami-event="swim-style" data-umami-event-style="op">One-piece swimsuits</a></li><li><a href="/swim/?style=rop#pairs" data-style="rop" data-umami-event="swim-style" data-umami-event-style="rop">Ruffle one-pieces</a></li><li><a href="/swim/?style=bikini#pairs" data-style="bikini" data-umami-event="swim-style" data-umami-event-style="bikini">Bikinis</a></li><li><a href="/swim/?style=hw#pairs" data-style="hw" data-umami-event="swim-style" data-umami-event-style="hw">High-waisted</a></li><li><a href="/swim/?style=st#pairs" data-style="st" data-umami-event="swim-style" data-umami-event-style="st">String</a></li><li><a href="/swim/?style=bd#pairs" data-style="bd" data-umami-event="swim-style" data-umami-event-style="bd">Bandeau</a></li><li><a href="/swim/?style=ls2#pairs" data-style="ls2" data-umami-event="swim-style" data-umami-event-style="ls2">Long sleeve two-pieces</a></li><li><a href="/swim/?style=sdr#pairs" data-style="sdr" data-umami-event="swim-style" data-umami-event-style="sdr">Swim dresses</a></li><li><a href="/swim/?style=cov#pairs" data-style="cov" data-umami-event="swim-style" data-umami-event-style="cov">Coverups</a></li><li><a href="/swim/?style=tr#pairs" data-style="tr" data-umami-event="swim-style" data-umami-event-style="tr">Swim trunks</a></li><li><a href="/swim/?style=bs#pairs" data-style="bs" data-umami-event="swim-style" data-umami-event-style="bs">Board shorts</a></li></ul>
      <h2 class="sw-series" id="tales">A Tale Of <span class="mono">{n} pairs</span></h2>
      <ul class="sw-index" aria-label="Jump to a pair">{index}</ul>
{pairs}
      <h2 class="sw-series" id="freedom">Freedom Of <span class="mono">{len(FREE)} sets &middot; {nf} pieces &middot; coming soon</span></h2>
      <p class="sw-series-p">Every set has all ten styles: eight for her, trunks and board shorts for him. Several come in more than one fabric. They are listed in the shop so you can see them, and not open for orders yet.</p>
      <ul class="sw-index" aria-label="Jump to a Freedom Of set">{findex}</ul>
{free}
      <p class="tw-shopset" style="margin-top:28px"><a class="btn" href="{SHOP}/collections/his-and-hers-swim" data-umami-event="swim-shop-collection">Shop all {n} pairs</a></p>
      <p class="dz-note">Printful&rsquo;s mockups of our print files, not photographs; the Coming soon pieces are shown worn, in their maker&rsquo;s mockups. Patterns made, compiled and edited by Eric Doolittle. All artwork &copy; 2026 Doolittle Scuba L.L.C. Copying, printing or reuse of any design without written permission is prohibited.</p>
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
      <div class="head" style="margin-top:28px"><h2 id="soon-h">Coming soon</h2><p>Four more pieces for her in every pair. They are listed in the shop so you can see them, and open for orders once their samples pass. Every Freedom Of suit is coming soon too, in the same cuts, sizes and prices.</p></div>
      <div class="sw-three">
        <div>
          <h3>Ruffle one-piece</h3>
          <dl class="sw-specs">
            <dt>Sizes</dt><dd>XS to 2XL</dd>
            <dt>Fit</dt><dd>Off the shoulder, with a ruffle across the neckline front and back</dd>
            <dt>Styles</dt><dd>One to three styles a pair, such as a pinstripe ruffle, an accent-colour ruffle, his print on the ruffle or a solid body</dd>
            <dt>Fabric</dt><dd>Polyester swim fabric</dd>
            <dt>Price</dt><dd>$49</dd>
          </dl>
        </div>
        <div>
          <h3>Long sleeve two-piece</h3>
          <dl class="sw-specs">
            <dt>Sizes</dt><dd>S to 2XL</dd>
            <dt>Fit</dt><dd>Long sleeve swim top cropped at the waist, with high-waisted bottoms</dd>
            <dt>Fabric</dt><dd>Polyester and spandex</dd>
            <dt>Price</dt><dd>$59</dd>
          </dl>
        </div>
        <div>
          <h3>Swim dress</h3>
          <dl class="sw-specs">
            <dt>Sizes</dt><dd>S to 2XL</dd>
            <dt>Fit</dt><dd>Cross-back swim dress with a cutout at the waist and a tie at the back</dd>
            <dt>Price</dt><dd>$59</dd>
          </dl>
        </div>
        <div>
          <h3>Swim coverup</h3>
          <dl class="sw-specs">
            <dt>Sizes</dt><dd>One size, 30 in long</dd>
            <dt>Fit</dt><dd>Loose V-neck with short open sleeves and side slits; black lace trim</dd>
            <dt>Fabric</dt><dd>Polyester and spandex</dd>
            <dt>Price</dt><dd>$39</dd>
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
        'patterns from pirates and mermaids to the wreck and the reef. Two series, A Tale Of and Freedom Of, printed edge to edge and made to order, from $49.')


SWIM_JS = r'''<script>DS.lightbox();
(function(){var sec=document.getElementById('pairs'),links=document.querySelectorAll('.sw-styles a');
function set(k){if(k)sec.setAttribute('data-style',k);else sec.removeAttribute('data-style');
for(var i=0;i<links.length;i++){if(links[i].getAttribute('data-style')===k)links[i].setAttribute('aria-current','true');else links[i].removeAttribute('aria-current');}}
var ok={op:1,bikini:1,hw:1,st:1,bd:1,tr:1,bs:1,rop:1,ls2:1,sdr:1,cov:1},q=(/[?&]style=([a-z]+)/.exec(location.search)||[])[1]||'';set(ok[q]?q:'');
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
    print('swim/index.html:', len(SETS), 'pairs,', len(SETS) * len(KINDS), 'pieces,', len(KK), 'coming soon')


if __name__ == '__main__':
    build()
