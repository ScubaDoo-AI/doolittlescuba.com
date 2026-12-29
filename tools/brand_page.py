#!/usr/bin/env python3
"""The brand page, /brand/ (Eric, 22 Dec 2026: "Combine all brand only products into a separate set at the end",
"I meant in all locations"). Everything that carries only the Doolittle Scuba marks lives on this one page, the last
group in the Shop menu and the last tile on the home deck. The same list as the shop's brand collections (tags line:brand
and line:house-colors) and the 2027 catalog's last section.

The cards are not rebuilt: they are MOVED here from the page they used to sit on, exactly as that page's generator wrote
them, so photos, data-buy stems and events carry over:
  /caps/              the brand caps, both beanies, the visor and the dad hat
  /organic/           the four organic brand caps and the organic beanie
  /polos/ /jackets/   the polo and the windbreaker (nothing else was on those pages: they now send visitors here)
  /bags/              the Under Armour backpack and its details
  /towels/            the House Colors hand towels
  /blankets-pillows/  the twelve house designs and the photos of the real Diver Down set (mazes and maps stay there)
  /stickers/          the brand packs and the brand singles
Idempotent. A block found on its old page is taken from there; otherwise the copy already on /brand/ is kept. So after a
page generator rewrites one of those pages (polos_page.py, bags_page.py, woven_page.py, stickers_page.py, ...), run this
again and the brand cards move back here. The page copy that changed with the move is in TEXT below.

  tools/brand_page.py     # then tools/home_collections.py, tools/site_nav.py, tools/search_extra.py, tools/bust.py
"""
import html, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOP = 'https://shop.doolittlescuba.com'
CDN = 'https://cdn.shopify.com/s/files/1/0787/3350/8794/files/'
OUT = 'brand/index.html'

CAPS = ['cap-dark-the-mark', 'cap-dark-the-seal', 'cap-dark-the-stack', 'cap-dark-the-wordmark', 'cap-dark-the-side-mark',
        'dad-hat-the-mark', 'visor-do-a-little-scuba', 'beanie-the-mark-cuffed', 'beanie-the-mark']
ORGANIC = ['ds-mrk-co', 'ds-sea-co', 'ds-stk-co', 'ds-wdm-co', 'ds-mrk-bno']
JACKETS = ['jacket-basic-windbreaker-black', 'jacket-basic-windbreaker-navy']
WOVEN = ['02', '03', '06', '09', '11', '12', '13', '14', '15', '21', '22', '24']


def rd(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


def wr(p, s):
    os.makedirs(os.path.dirname(os.path.join(ROOT, p)), exist_ok=True)
    with open(os.path.join(ROOT, p), 'w', encoding='utf-8') as f:
        f.write(s)


def element(s, start):
    """The whole element that opens at `start` (nested tags of the same name counted)."""
    tag = re.match(r'<(\w+)', s[start:]).group(1)
    depth = 0
    for m in re.finditer(rf'<{tag}\b|</{tag}>', s[start:]):
        depth += -1 if m.group(0).startswith('</') else 1
        if depth == 0:
            return s[start:start + m.end()]
    raise ValueError(f'<{tag}> not closed')


class Mover:
    """Takes blocks off their old pages; a block no longer there comes from the current /brand/ page."""

    def __init__(self):
        self.pages = {}
        self.old = rd(OUT) if os.path.exists(os.path.join(ROOT, OUT)) else ''
        self.moved = 0

    def page(self, p):
        if p not in self.pages:
            self.pages[p] = rd(p)
        return self.pages[p]

    def take(self, p, pattern):
        """The element whose opening tag matches `pattern`, removed from page p (or kept from /brand/)."""
        s = self.page(p)
        m = re.search(pattern, s)
        if m:
            el = element(s, m.start())
            self.pages[p] = s[:m.start()] + s[m.start() + len(el):]
            self.moved += 1
            return el
        m = re.search(pattern, self.old)
        if not m:
            sys.exit(f'{pattern}: not on {p} and not on /brand/')
        return element(self.old, m.start())

    def figs(self, p, slugs):
        return ''.join(self.take(p, rf'<figure class="sh\b[^>]*data-slug="{re.escape(x)}"') for x in slugs)

    def save(self):
        for p, s in self.pages.items():
            wr(p, s)


# --- the copy that changed when the brand cards moved: (page, old, new). An old text already replaced is skipped. ---
CAPS_DESC = ('Embroidered caps from Doolittle Scuba: a cap for every dive site we have drawn, and the Home Port cap with your own '
             'coordinates. Flexfit 6277, S/M and L/XL.')
TOWEL_DESC = ('16 × 24 in hanging hand towels for the dive boat: Water Hazard (Dive Briefing Translated, Where the Air Went, Snot Rag '
              'and more), plus beach towels. Sublimated edge to edge, gold grommet and ring, made to order, $28.')
WOVEN_DESC = ('Woven cotton blankets you can get lost in: eight maze blankets with one path to the octopus and one way back out, and six '
              'treasure-map blankets drawn like old sea charts. Three sizes, woven in coloured yarn.')
BAG_DESC = ('Printed gym bags and cylinder duffles from Doolittle Scuba (coming soon): a crate with something looking back through the '
            'vent, a rum barrel, a crab pot, a security scan with one undeclared octopus.')
STICKER_DESC = ('The Achievement Unlocked full set and thirty-one packs of three kiss-cut stickers, themed sets and the classic die-cuts, '
                'plus the singles. Printed vinyl, waterproof, the DS mark on every one.')
BRAND_LINK = '<a href="/brand/{0}" data-umami-event="{1}">{2}</a>'
TEXT = [
    ('caps/index.html', 'Site caps $38, brand caps $36, Home Port $48 with your own coordinates.', 'Site caps $38, Home Port $48 with your own coordinates.'),
    ('caps/index.html', 'the four brand caps carry the marks instead of a site. S/M and L/XL. And one beanie: The Mark on the cuff of a Stanley/Stella rib-knit beanie in French Navy, one size. And a visor: the DS mark and DO A LITTLE SCUBA on a Flexfit visor, five colours, one size. A second beanie: The Mark on a 12 in cuffed knit in six colours, from navy to neon yellow. And a dad hat: The Mark on a soft Under Armour dad hat with the tagline across the back, six colours, one size. The shark mark',
     'S/M and L/XL. The caps with only our marks on them, the beanies, the visor and the dad hat are together in ' + BRAND_LINK.format('#caps', 'caps-brand', 'The brand') + '. The shark mark'),
    ('caps/index.html', 'coordinates; S/M and L/XL.', 'coordinates. S/M and L/XL.'),
    ('caps/index.html', 'Site caps are $38, brand caps $36, the Home Port cap $48', 'Site caps are $38, the Home Port cap $48'),
    ('organic/index.html', 'all five tee series, the caps and the beanie. Same drawings', 'all five tee series and the site caps. Same drawings'),
    ('organic/index.html', 'the caps and the beanie, same art, a few dollars more.', 'and the site caps, same art, a few dollars more.'),
    ('organic/index.html', '223 tees across the five series, and the site caps', '223 tees across the five series and the site caps'),
    ('organic/index.html', 'The caps are Econscious EC7000 organic cotton; the beanie is Atlantis 100% organic rib.',
     'The caps are Econscious EC7000 organic cotton. The organic caps and beanie that carry only our marks are in ' + BRAND_LINK.format('#organic-caps', 'organic-brand', 'The brand') + '.'),
    ('organic/index.html', '["org-hats", "Caps & beanie"]', '["org-hats", "Site caps"]'),
    ('towels/index.html', 'Hanging hand towels: Water Hazard and House Colors · Do A Little Scuba @ Doolittle Scuba', 'Hanging hand towels and beach towels · Do A Little Scuba @ Doolittle Scuba'),
    ('towels/index.html', 'Hanging hand towels for the dive boat: Water Hazard and House Colors', 'Hanging hand towels for the dive boat: Water Hazard'),
    ('towels/index.html', 'from the briefing translated to the snot rag, and twelve House Colors designs in navy, white and red. 16 &times; 24 in', 'from the briefing translated to the snot rag. 16 &times; 24 in'),
    ('towels/index.html', '<a class="btn ghost" data-umami-event="hero-towels-house" href="#house-colors">House Colors</a>\n          ', ''),
    ('towels/index.html', '25 hanging hand towels', '13 hanging hand towels'),
    ('towels/index.html', '25 HAND TOWELS', '13 HAND TOWELS'),
    ('towels/index.html', '<p class="tw-shopset"><a class="btn ghost" href="https://shop.doolittlescuba.com/collections/water-hazard" data-umami-event="towels-shop-water-hazard">Shop the Water Hazard set</a></p>',
     '<p class="tw-shopset"><a class="btn ghost" href="https://shop.doolittlescuba.com/collections/water-hazard" data-umami-event="towels-shop-water-hazard">Shop the Water Hazard set</a></p>\n'
     '      <p class="dz-note">The House Colors hand towels are in ' + BRAND_LINK.format('#house-colors', 'towels-brand', 'The brand') + '.</p>'),
    ('blankets-pillows/index.html', 'Blankets &amp; pillows: woven, not printed', 'Maze and map blankets: woven, not printed'),
    ('blankets-pillows/index.html', '<p class="eyebrow">Doolittle Scuba &middot; Blankets &amp; pillows</p>', '<p class="eyebrow">Doolittle Scuba &middot; Blankets</p>'),
    ('blankets-pillows/index.html', '12 house designs in navy, white and red, each woven in coloured yarn as a blanket and two pillows. Buy one piece, or all three together as the set.',
     'Eight mazes you can lie on and six treasure maps, each woven in coloured yarn as a cotton blanket. Three sizes, from a lap throw to a bed.'),
    ('blankets-pillows/index.html', 'href="#woven">The 12 designs</a>', 'href="#woven">The blankets</a>'),
    ('blankets-pillows/index.html', '<h2 id="woven-h">The blankets and pillows</h2>', '<h2 id="woven-h">The blankets</h2>'),
    ('blankets-pillows/index.html', 'Every design comes four ways: the blanket, pillow A, pillow B, and the set of all three. Tap a picture to see it large, then switch between the woven preview and the artwork.',
     'Tap a picture to see it large, then switch the view. The house designs, with their pillows and sets, are in ' + BRAND_LINK.format('#woven', 'woven-brand', 'The brand') + '.'),
    ('blankets-pillows/index.html', '>Shop the blankets and pillows</a>', '>Shop the blankets</a>'),
    ('blankets-pillows/index.html', '        <dt>Pillows</dt><dd>17 &times; 18 in woven tapestry fabric (58% cotton, 42% polyester), the same design front and back, poly-filled and sewn closed. $44.99 each.</dd>\n', ''),
    ('blankets-pillows/index.html', '        <dt>The set</dt><dd>The 50 &times; 60 in blanket with both of its pillows, $175. Bought on its own, the set ships free in the continental US.</dd>\n', ''),
    ('blankets-pillows/index.html', 'aria-label="12 designs; blankets from $64.99, pillows $44.99, sets $175">12 DESIGNS &nbsp;&middot;&nbsp; BLANKETS FROM $64.99 &nbsp;&middot;&nbsp; SETS $175<',
     'aria-label="10 designs, 3 sizes, blankets from $64.99">10 DESIGNS &nbsp;&middot;&nbsp; 3 SIZES &nbsp;&middot;&nbsp; FROM $64.99<'),
    ('blankets-pillows/index.html', 'alt="Argyle woven set: blanket with pillows A and B" width="1200"', 'alt="Classic maze woven blanket, woven preview" width="1200"'),
    ('blankets-pillows/index.html', '<meta property="og:image:alt" content="Argyle woven set: blanket with pillows A and B">', '<meta property="og:image:alt" content="Classic maze woven blanket, woven preview">'),
    ('bags/index.html', 'Bags: backpack, gym bags and cylinder duffles', 'Bags: gym bags and cylinder duffles'),
    ('bags/index.html', 'Bags: the Doolittle Scuba backpack', 'Bags: gym bags and cylinder duffles'),
    ('bags/index.html', 'Laptop, logbook and a change of clothes for after: a proper Under Armour pack with the DS mark stitched on, for the dive trip and the commute in between.',
     'Gym bags and barrel duffles printed as the thing they are pretending to be: a specimen crate, a rum barrel, a security scan with one undeclared octopus. Coming soon.'),
    ('bags/index.html', 'href="#bags">See the bag</a>', 'href="#bags">See the bags</a>'),
    ('bags/index.html', '\n          <a class="btn ghost" data-umami-event="hero-bags-specs" href="#bag-specs">The details</a>',
     '\n          <a class="btn ghost" data-umami-event="hero-bags-brand" href="/brand/#layers">The backpack</a>'),
    ('bags/index.html', '72 bags: the embroidered backpack, and the printed gym bags and cylinder duffles (coming soon). Tap a picture to see it large.',
     '71 printed gym bags and cylinder duffles, coming soon. Tap a picture to see it large. The embroidered Under Armour backpack is in ' + BRAND_LINK.format('#layers', 'bags-brand', 'The brand') + '.'),
    ('stickers/index.html', '37 packs of three kiss-cut stickers — themed sets drawn for the pack, the classic die-cuts and the brand marks — and the singles.',
     '31 packs of three kiss-cut stickers, themed sets drawn for the pack and the classic die-cuts, and the singles.'),
    ('stickers/index.html', 'Then 37 packs of three', 'Then 31 packs of three'),
    ('stickers/index.html', '37 packs, three stickers each', '31 packs, three stickers each'),
    ('stickers/index.html', '37 PACKS', '31 PACKS'),
    ('stickers/index.html', 'the classic die-cuts; and the brand set. Tap any sticker to see it large.', 'and the classic die-cuts. Tap any sticker to see it large. The marks, as packs and singles, are in ' + BRAND_LINK.format('#stickers', 'stickers-brand', 'The brand') + '.'),
    ('stickers/index.html', 'Sheet 1 of 3', 'Sheet 1 of 2'),
    ('stickers/index.html', 'Sheet 2 of 3', 'Sheet 2 of 2'),
    ('stickers/index.html', "DS.packsCfg({contact:'/#contact'})", "DS.packsCfg({contact:'/#contact',lines:[['themed','Themed'],['classic','Classic die-cuts']]})"),
]
DESCS = {'caps/index.html': CAPS_DESC, 'towels/index.html': TOWEL_DESC, 'blankets-pillows/index.html': WOVEN_DESC,
         'bags/index.html': BAG_DESC, 'stickers/index.html': STICKER_DESC}

STYLE = '''<style>
/* The brand: navy, white and red; the card styles of the pages these products came from */
.hero .sheet img{width:100%;height:auto;display:block;border-radius:3px;border:1px solid rgba(255,255,255,.14)}
.br-jump{display:flex;flex-wrap:wrap;gap:8px 10px;margin:14px 0 0;padding:0;list-style:none}
.br-jump a{display:inline-block;padding:6px 12px;border:1px solid #C9C2B2;border-radius:999px;font-family:var(--f-data,ui-monospace,monospace);font-size:var(--s-1);letter-spacing:.04em;text-transform:uppercase;color:var(--ink);text-decoration:none}
.br-jump a:hover,.br-jump a:focus-visible{border-color:#C8202A;color:#C8202A}
main section[id]{scroll-margin-top:90px}
.bg-set,.pk-group,.wv-set{margin-top:clamp(22px,3.5vw,36px);scroll-margin-top:90px}
.bg-set h3,.pk-group h3,.wv-set h3{font-size:var(--s2);color:var(--ink);display:flex;align-items:baseline;gap:10px}
.bg-set h3 .mono,.pk-group h3 .mono,.wv-set h3 .mono{font-size:var(--s-1);color:var(--muted)}
.bg-set > p,.pk-group > p,.wv-set > p{color:var(--muted);max-width:72ch;margin:6px 0 14px}
.bg-grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:26px 22px;max-width:1040px}
@media (max-width:820px){.bg-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 12px}}
@media (max-width:460px){.bg-grid{grid-template-columns:1fr}}
.bg .sh-img{aspect-ratio:1;border:1px solid #1B2C52;border-radius:8px;background:#122A55;box-shadow:0 10px 22px -18px rgba(18,42,85,.5)}
.bg .sh-img img{border-radius:7px;object-fit:cover}
.bg-code,.tw-code,.wv-code{font-size:var(--s-1);color:var(--muted);margin-left:auto}
.wv-code{white-space:nowrap}
.bg-buy,.tw-buy,.wv-buy{display:flex;align-items:baseline;gap:12px;margin-top:4px;flex-wrap:wrap}
.bg-buy .price,.wv-buy .price{font-weight:700;color:#C8202A}
.tw-buy .price{font-weight:700;color:#B8862B}
.bg-specs{margin:0;padding-left:1.1em;max-width:72ch}
.bg-specs li{margin:4px 0}
.br-specs{margin-top:18px;max-width:72ch}
.br-specs summary{cursor:pointer;font-weight:700;color:var(--ink)}
.br-specs[open] summary{margin-bottom:8px}
.tw-grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:26px 22px;max-width:960px}
@media (max-width:640px){.tw-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 12px}}
.tw .sh-img{aspect-ratio:480/700;border:1px solid var(--rule);border-radius:8px;background:#0C1829;box-shadow:0 10px 22px -18px rgba(18,42,85,.5)}
.tw .sh-img img{border-radius:7px;object-fit:cover}
.wv-grid{grid-template-columns:repeat(4,minmax(0,1fr));gap:22px 18px;max-width:1120px}
@media (max-width:900px){.wv-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 12px}}
.wv .sh-img{aspect-ratio:1;border:1px solid #1B2C52;border-radius:8px;background:#0E1B33;box-shadow:0 10px 22px -18px rgba(18,42,85,.5)}
.wv .sh-img img{border-radius:7px;object-fit:cover}
.wv-specs{display:grid;grid-template-columns:max-content 1fr;gap:6px 18px;margin:0;max-width:72ch}
.wv-specs dt{font-family:var(--f-data,ui-monospace,monospace);font-size:var(--s-1);color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.wv-specs dd{margin:0}
.tw-shopset{margin:22px 0 0}
</style>'''

SCRIPT = r'''<script>
DS.lightbox();
(function(){
  var CARD={
    'dad-hat-the-mark':{kind:'Brand dad hat',cap:'White · Under Armour dad hat mockup, not a photograph',
      blurb:'A soft, unstructured dad hat with the DS mark up front and the tagline on the back. The cap you grab without thinking about it. Black, Navy, Royal Blue, Red, Grey or White.',
      specs:[['Front','DS mark, 1.5 in, embroidered, thread colours matched to each hat'],['Back','DO A LITTLE / SCUBA, embroidered'],['Hat','Under Armour 1369785 Team Chino Cap: unstructured six-panel dad hat, adjustable strap · Black, Navy, Royal Blue, Red, Grey or White'],['Size','One size']]},
    'beanie-the-mark-cuffed':{kind:'Brand beanie',cap:'Navy · Otto Cap cuffed knit beanie mockup, not a photograph',
      blurb:'The DS mark on a 12-inch cuffed knit, in colours from dark green to neon yellow, so you can be found on the dock at dawn.',
      specs:[['Cuff','DS mark, 1.5 in, embroidered, thread colours matched to each beanie'],['Beanie','Otto Cap 82-404 12 in cuffed knit beanie · Black, Navy, Dark Green, Neon Orange, Gold or Neon Yellow'],['Size','One size']]},
    'visor-do-a-little-scuba':{kind:'Brand visor',cap:'White · Flexfit visor mockup, not a photograph',
      blurb:'Sun off your face, air on your head, and the tagline stitched where people can read it. The DS mark and DO A LITTLE SCUBA embroidered on a Flexfit visor; adjustable strap, one size. White, Black, Navy, Royal or Red.',
      specs:[['Front','DS mark and DO A LITTLE SCUBA, embroidered, thread colours matched to each visor'],['Visor','Flexfit visor, adjustable strap · White, Black, Navy, Royal or Red'],['Size','One size']]},
    'beanie-the-mark':{kind:'Brand beanie',cap:'French Navy · Stanley/Stella rib-knit beanie mockup, not a photograph',
      blurb:'The DS mark alone, embroidered on the cuff of a rib-knit beanie. One size, French Navy.',
      specs:[['Cuff','DS mark, embroidered in white and red'],['Beanie','Stanley/Stella STAU295 rib-knit beanie, cuffed · French Navy'],['Size','One size']]}
  };
  function side(v){ return v==='back'?'Back':v==='side'||v==='sleeve'?'Side':'Front'; }
  function plain(it){ return it.sub.replace(/^[^·]*·\s*/,''); }
  DS.deck('caps','ht-grid',{
    lines:[['brand','Caps, beanies + visor']], step:{brand:64}, noun:'piece', price:'$36', openEvent:'hat-open', cls:'deck-hats',
    footNote:'Flexfit 6277 caps, S/M and L/XL · the beanies, the visor and the dad hat one size', facts:false,
    eyebrow:function(it){ return (CARD[it.slug]||{kind:'Brand cap'}).kind; },
    views:function(){ return null; }, sub:plain,
    blurb:function(it){ return CARD[it.slug]?CARD[it.slug].blurb:'A cap built from the marks alone: '+plain(it).replace(/, embroidered$/,'')+', embroidered.'; },
    defaultView:function(){ return 'front'; },
    caption:function(it,v){ return it.slug.indexOf('beanie-')===0?CARD[it.slug].cap:side(v)+' · '+(CARD[it.slug]?CARD[it.slug].cap:'Flexfit 6277 mockup, not a photograph'); },
    specs:function(it){
      var end=[['Finish','Embroidered throughout, raised satin stitch'],['Price',it.price||'$36']], c=CARD[it.slug], q=it.parts;
      if(c) return c.specs.concat(end);
      return [['Front',q.cf&&q.cf!=='none'?(DS.MARK[q.cf]||q.cf)+', embroidered':'plain'],
        ['Side',q.cs&&q.cs!=='none'?(DS.MARK[q.cs]||q.cs)+', embroidered in white and red'+(q.csp?', '+q.csp+' side':''):'plain'],
        ['Back',q.cb&&q.cb!=='none'?(DS.MARK[q.cb]||q.cb)+', embroidered in white':'plain'],
        ['Cap','<span class="sw"></span>Flexfit 6277 structured fitted cap, closed stretch back · '+DS.esc(it.colour)],
        ['Sizes','S/M (6¾–7¼) · L/XL (7⅛–7⅝)']].concat(end);
    }
  });
})();
DS.deck('organic-caps','sh-grid',DS.organicCfg({lines:[['org-hats','Organic caps + beanie']],contact:'/#contact'}));
DS.deck('packs','pk-grid',DS.packsCfg({lines:[['brand','Brand packs']],contact:'/#contact'}));
</script>'''

TITLE = 'The brand: caps, layers, towels, blankets and stickers with the DS mark · Do A Little Scuba @ Doolittle Scuba'
DESC = ('Everything that carries the Doolittle Scuba mark and nothing else: caps and beanies, a polo, a windbreaker, a backpack, House Colors '
        'hand towels, woven blankets and pillows in twelve house designs, and the brand stickers.')


def stub(p, name, frag):
    wr(p, f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>The brand · Do A Little Scuba @ Doolittle Scuba</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="https://doolittlescuba.com/brand/">
<meta http-equiv="refresh" content="0; url=/brand/{frag}">
<script>location.replace('/brand/'+location.search+(location.hash.indexOf('#d-')===0?location.hash:'{frag}'))</script>
</head><body><p>{name} are now part of <a href="/brand/{frag}">The brand</a>.</p></body></html>
''')


def build():
    mv = Mover()
    caps = mv.figs('caps/index.html', CAPS)
    organic = mv.figs('organic/index.html', ORGANIC)
    polo = mv.take('polos/index.html', r'<div class="bg-set" id="polo-')
    polo_specs = mv.take('polos/index.html', r'<ul class="bg-specs">') if '<main>' in mv.page('polos/index.html') else None
    jackets = mv.figs('jackets/index.html', JACKETS)
    bag = mv.take('bags/index.html', r'<div class="bg-set" id="bag-bag-01"')
    if 'id="bag-specs"' in mv.page('bags/index.html'):
        bag_specs = re.search(r'<ul class="bg-specs">.*?</ul>', mv.take('bags/index.html', r'<section id="bag-specs"'), re.S).group(0)
    else:
        bag_specs = None
    house = mv.take('towels/index.html', r'<section id="house-colors"')
    woven = '\n'.join(mv.take('blankets-pillows/index.html', rf'<div class="wv-set" id="wv-ds-{n}"') for n in WOVEN)
    real = mv.take('blankets-pillows/index.html', r'<figure class="wv-real"')
    packs = mv.take('stickers/index.html', r'<div class="pk-group" id="packs-brand"')
    singles = mv.take('stickers/index.html', r'<article class="sk-sheet" aria-labelledby="sk-brand-h"')

    def kept(name, fresh):
        """The detail lists, kept between markers so a re-run finds them."""
        if fresh:
            return f'<!-- {name}:START -->{fresh}<!-- {name}:END -->'
        return re.search(rf'<!-- {name}:START -->.*?<!-- {name}:END -->', mv.old, re.S).group(0)
    polo_specs, bag_specs = kept('POLO-SPECS', polo_specs), kept('BAG-SPECS', bag_specs)
    singles = re.sub(r'Sheet 3 of 3 &middot; ', '', singles)
    house_cards = re.search(r'<div class="sh-grid tw-grid">.*?</div>', house, re.S).group(0)

    main = f'''<main>
  <div class="deep hero-band"><div class="wrap">
    <div class="hero">
      <div class="hero-copy">
        <p class="eyebrow">Doolittle Scuba &middot; The brand</p>
        <h1>The brand.</h1>
        <p class="lede">No dive site, no joke, just us: everything that carries the Doolittle Scuba mark on its own, in one place. Caps and beanies, a polo, a windbreaker, a backpack, hand towels, woven blankets and pillows, and the stickers.</p>
        <div class="cta">
          <a class="btn" data-umami-event="hero-brand" href="#caps">Start with the caps</a>
          <a class="btn ghost" data-umami-event="hero-brand-shop" href="{SHOP}/collections/brand">Shop the brand</a>
        </div>
      </div>
      <figure class="sheet" style="margin:0">
        <div class="coord mono">CAPS &nbsp;&middot;&nbsp; LAYERS &nbsp;&middot;&nbsp; TOWELS &nbsp;&middot;&nbsp; BLANKETS &nbsp;&middot;&nbsp; STICKERS</div>
        <img src="{CDN}ds-woven-24-set.jpg?v=1796226603&amp;width=1200" alt="Argyle woven set: blanket with pillows A and B" width="1200" height="1200">
      </figure>
    </div>
  </div></div>
  <div class="wrap">

    <section id="caps" aria-labelledby="caps-h">
      <div class="head">
        <ul class="br-jump" aria-label="Jump to a part of the page"><li><a href="#caps" data-umami-event="brand-jump">Caps &amp; beanies</a></li><li><a href="#organic-caps" data-umami-event="brand-jump">Organic caps</a></li><li><a href="#layers" data-umami-event="brand-jump">Polo, windbreaker &amp; backpack</a></li><li><a href="#house-colors" data-umami-event="brand-jump">Hand towels</a></li><li><a href="#woven" data-umami-event="brand-jump">Blankets &amp; pillows</a></li><li><a href="#stickers" data-umami-event="brand-jump">Stickers</a></li></ul>
        <h2 id="caps-h">Caps and beanies</h2>
        <p>The marks instead of a site: The Mark, The Seal, The Stack and The Wordmark across the front of a Flexfit 6277 cap, and The Side Mark for a plain front. Plus a soft dad hat, a visor and two beanies. All embroidered, nothing printed.</p>
      </div>
      <div class="sh-grid" id="ht-grid">{caps}</div>
      <p class="dz-note">These are mockups, not photographs. The caps with a dive site on them are on <a href="/caps/" data-umami-event="brand-site-caps">the caps page</a>.</p>
    </section>

    <section id="organic-caps" aria-labelledby="organic-caps-h">
      <div class="head">
        <h2 id="organic-caps-h">Organic caps and beanie</h2>
        <p>The same four marks on an Econscious EC7000 organic cotton cap, and The Mark on an Atlantis organic rib beanie.</p>
      </div>
      <div class="sh-grid" id="sh-grid">{organic}</div>
    </section>

    <section id="layers" aria-labelledby="layers-h">
      <div class="head">
        <h2 id="layers-h">Polo, windbreaker and backpack</h2>
        <p>One mark, stitched on. Tap a picture to see it large.</p>
      </div>
{polo}
      <details class="br-specs"><summary>Polo details</summary>{polo_specs}</details>
<div class="bg-set" id="windbreaker"><h3>SOL&rsquo;S Basic Windbreaker <span class="mono">2 colours &middot; $45</span></h3><p>A light shell for the boat ride home, Black or Navy, with the DS mark embroidered about an inch and a half wide on the left chest in white and red. Full zip, with a hood that folds into a pocket. S to 2XL ($48 in 2XL).</p><div class="sh-grid bg-grid" id="jk-grid">{jackets}</div></div>
{bag}
      <details class="br-specs"><summary>Backpack details</summary>{bag_specs}</details>
    </section>

    <section id="house-colors" class="tw-house" aria-labelledby="house-h">
      <div class="head">
        <h2 id="house-h">House Colors hand towels</h2>
        <p>Doolittle Scuba in navy, white and red: stripes, tartan, argyle, the diver-down flag and the seal, on a 16 &times; 24 in microfiber hanging hand towel with a gold grommet and ring. Twelve designs, $28 each. Tap a towel to see it large; switch a card to <em>Artwork</em> for the print itself.</p>
      </div>
      {house_cards}
      <p class="tw-shopset"><a class="btn" href="{SHOP}/collections/house-colors" data-umami-event="towels-shop-house-colors">Shop the towels</a></p>
    </section>

    <section id="woven" aria-labelledby="woven-h">
      <div class="head">
        <h2 id="woven-h">Blankets and pillows</h2>
        <p>Twelve house designs in navy, white and red, woven in coloured yarn, not printed. Every design comes four ways: the blanket, pillow A, pillow B, and the set of all three.</p>
      </div>
{woven}
      <p class="tw-shopset"><a class="btn" href="{SHOP}/collections/brand-woven" data-umami-event="woven-shop-collection">Shop the blankets and pillows</a></p>
      {real}
      <p class="dz-note">Woven previews are made from our weave files, not photographs; real woven colour comes out a shade darker than it looks on screen.</p>
      <dl class="wv-specs" style="margin-top:22px">
        <dt>Blanket</dt><dd>100% cotton, the design woven in coloured yarn, with a 2 in fringe. The back shows the colour negative of the front.</dd>
        <dt>Blanket sizes</dt><dd>37 &times; 52, 50 &times; 60 and 60 &times; 80 in: $64.99 to $119.99. Finished size can vary by about 0.5&ndash;1 in after washing.</dd>
        <dt>Pillows</dt><dd>17 &times; 18 in woven tapestry fabric (58% cotton, 42% polyester), the same design front and back, poly-filled and sewn closed. $44.99 each.</dd>
        <dt>The set</dt><dd>The 50 &times; 60 in blanket with both of its pillows, $175. Bought on its own, the set ships free in the continental US.</dd>
      </dl>
    </section>

    <section id="stickers" aria-labelledby="stickers-h">
      <div class="head">
        <h2 id="stickers-h">Stickers</h2>
        <p>Six packs of three on a 4 &times; 6 in kiss-cut sheet, $10 a pack, and the marks one at a time. Printed vinyl, waterproof. All coming soon.</p>
      </div>
      <div id="packs"><div id="pk-grid">
{packs}
</div></div>
      <div class="sk-sheets" style="margin-top:28px">
        {singles}
      </div>
      <p class="dz-note">All artwork &copy; 2026 Doolittle Scuba L.L.C. Copying, printing or reuse of any design without written permission is prohibited.</p>
    </section>

  </div>
</main>'''

    # the shell: head, header and footer of /caps/
    src = mv.page('caps/index.html')
    head, rest = src.split('<main>', 1)
    tail = rest.split('</main>', 1)[1]
    E = html.escape
    head = re.sub(r'<title>.*?</title>', f'<title>{TITLE}</title>', head)
    head = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head)
    head = head.replace('https://doolittlescuba.com/caps/', 'https://doolittlescuba.com/brand/')
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\1The brand: everything with the DS mark', head)
    head = re.sub(r'(<meta property="og:image" content=")[^"]*', lambda m: m.group(1) + CDN + 'ds-woven-24-set.jpg?v=1796226603&amp;width=1200', head)
    head = re.sub(r'(<meta property="og:image:height" content=")[^"]*', r'\g<1>1200', head)
    head = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', r'\1Argyle woven set: blanket with pillows A and B', head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  lambda m: '<script type="application/ld+json">{"@context": "https://schema.org", "@type": "CollectionPage", "name": "The brand · Do A Little Scuba @ Doolittle Scuba", '
                  '"url": "https://doolittlescuba.com/brand/", "description": "' + DESC + '"}</script>', head, flags=re.S)
    head = head.replace('<!-- WIDE:START -->', STYLE + '\n<!-- WIDE:START -->', 1)
    tail = re.sub(r'<script>\s*DS\.lightbox\(\);.*?</script>', lambda m: SCRIPT, tail, count=1, flags=re.S)
    assert SCRIPT in tail and STYLE in head, 'shell not patched'

    # the pages the cards left
    for p, old, new in TEXT:
        s = mv.page(p)
        if old in s and not (new and old in new and new in s):
            mv.pages[p] = s.replace(old, new)
        elif new and new not in s:
            print('  copy to check by hand:', p, '|', old[:70])
    for p, d in DESCS.items():
        s = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m.group(1) + E(d, quote=True), mv.page(p))
        mv.pages[p] = re.sub(r'("@type": "CollectionPage".*?"description": ")[^"]*', lambda m: m.group(1) + d, s, count=1)
    s = mv.page('blankets-pillows/index.html')
    s = re.sub(r'<li><a href="#wv-ds-.*?</li>', '', s, flags=re.S)
    s = re.sub(r'(<meta property="og:image" content=")[^"]*ds-woven-24-set[^"]*', r'\1https://doolittlescuba.com/img/woven/mazes/ds-maze-01-woven.webp', s)
    mv.pages['blankets-pillows/index.html'] = re.sub(r'(<img src=")https://cdn[^"]*ds-woven-24-set[^"]*', r'\1/img/woven/mazes/ds-maze-01-woven.webp', s)
    s = mv.page('bags/index.html')
    m = re.search(r'<figure class="sheet".*?</figure>', s, re.S)
    if 'under-armour-backpack' in m.group(0):   # the hero showed the backpack: now the first printed bag
        first = re.search(r'<figure class="sh\b[^>]*data-slug="live-specimen-cylinder-duffle".*?</figure>', s, re.S).group(0)
        pic = re.search(r'data-front="([^"]*)"', first).group(1)
        alt = re.search(r'<img[^>]*alt="([^"]*)"', first).group(1)
        s = s.replace(m.group(0), f'''<figure class="sheet" style="margin:0">
        <div class="coord mono">71 BAGS &nbsp;&middot;&nbsp; GYM &nbsp;&middot;&nbsp; CYLINDER &nbsp;&middot;&nbsp; COMING SOON</div>
        <img src="{pic}" alt="{alt}" width="1200" height="1200">
      </figure>''')
        full = pic if pic.startswith('http') else 'https://doolittlescuba.com' + pic
        s = re.sub(r'(<meta property="og:image" content=")[^"]*', lambda x: x.group(1) + full, s)
        s = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', lambda x: x.group(1) + alt, s)
        mv.pages['bags/index.html'] = s
    # the caps deck keeps one line, the site caps
    s = mv.page('caps/index.html')
    cfg = '''DS.deck('hats','ht-grid',{
    lines:[['site','Site caps']], step:{site:56}, noun:'cap', price:'$38', openEvent:'hat-open', cls:'deck-hats',
    footNote:'Flexfit 6277 · S/M and L/XL', facts:false,
    eyebrow:function(){ return 'Site cap'; }, views:function(){ return null; },
    sub:function(it){ return it.site?it.site.place:it.slug==='cap-dark-home-port'?'Newnan, Georgia':it.sub.replace(/^[^·]*·\\s*/,''); },
    blurb:function(){ return 'Home port for Doolittle Scuba: the Newnan block, dive flag and home-port coordinates on the front.'; },
    defaultView:function(){ return 'front'; },
    caption:function(it,v){ return (v==='back'?'Back':'Front')+' · Flexfit 6277 mockup, not a photograph'; },
    specs:function(it){'''
    s = re.sub(r"DS\.deck\('hats','ht-grid',\{.*?specs:function\(it\)\{.*?(?= ?var q=it\.parts)", lambda x: cfg, s, count=1, flags=re.S)
    mv.pages['caps/index.html'] = s

    for p in ('polos/index.html', 'jackets/index.html'):
        mv.pages.pop(p)
    mv.save()
    wr(OUT, head + main + tail)
    stub('polos/index.html', 'The polos', '#layers')
    stub('jackets/index.html', 'The jackets', '#layers')
    print(f'{OUT}: {mv.moved} blocks moved here,', len(re.findall(r'<figure class="sh\b', main)), 'cards')


if __name__ == '__main__':
    build()
