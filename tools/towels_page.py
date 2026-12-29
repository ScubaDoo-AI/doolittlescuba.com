#!/usr/bin/env python3
"""The hand towels page, /towels/: Water Hazard (13, with the WHF3 Snot Rag) and House Colors (12, 3 Dec 2026). First built (Eric, 22 Nov 2026: "Add towels to the website and shop").

Twelve 16 x 24 in sublimated hanging hand towels (Eric, 25 Nov: "Change the current 12 towels to hanging hand towels, beach towels line is in progress") in two sets of six, plus the WHF3 Snot Rag (3 Dec), and the twelve House Colors brand towels (3 Dec: TWL-02 … TWL-24 and WHF1), all made to order by Printful (product 1423), $28 each. House Colors and Snot Rag mockups are the Shopify product images (MOCK); their artwork webps are downscaled from DS-TWL_Brand_Golf_Towel_Print_Files.zip.
The shell (head, status banner, nav, footer, scripts) is copied from stickers/index.html so the shared tools keep it in
step; the main block is written from TOWELS below. Each card carries data-sku = the Printful variant SKU, which
tools/catalog_map.py turns into data-buy for the cart.

Images live in img/towels/: <slug>.webp (Printful mockup), <slug>-art.webp (the artwork), and -t.webp thumbnails.

  tools/towels_page.py      # (re)build towels/index.html, then tools/catalog_map.py and tools/bust.py
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOP = 'https://shop.doolittlescuba.com'
PRICE = '$28'

# code, title, slug, handle stem (handle = stem + -hand-towel since 25 Nov; earlier -water-hazard-towel and -golf-towel, Shopify redirects the old ones), Printful SKU, one line about it
TOWELS = [
    ('WH01', 'Dive Boat Bingo', 'dive-boat-bingo', 'dive-boat-bingo', '4057324_44137', 'A five-by-five SCUBA card of things every dive boat sees. Free square: neoprene smell.'),
    ('WH02', 'Mood Gauge', 'mood-gauge', 'mood-gauge', '5291045_44137', 'How I’m feeling, in psi: a tank gauge, mood-rated, from marine-biology career at 3000 to “a little tight at the end.”'),
    ('WH03', 'Today’s Departures', 'todays-departures', 'todays-departures', '5936979_44137', 'An airport departures board for the ride out. Nobody is seasick at sixty feet.'),
    ('WH04', 'Local Forecast', 'local-forecast', 'local-forecast', '6551131_44137', 'Forty feet, 10:42 a.m.: a warm front, sudden and extremely local. Everyone is looking at the new guy.'),
    ('WH05', 'Approved Uses', 'approved-uses', 'approved-uses', '1633154_44137', 'What this towel is for on a dive boat, zone by zone. Not approved: waving it overhead.'),
    ('WH06', 'Property of the Ocean', 'property-of-the-ocean', 'property-of-the-ocean', '7946276_44137', 'The sea’s lost-and-found ledger: one left fin, three pairs of sunglasses, a snorkel that was “clipped on.”'),
    ('WH07', 'Dive Briefing, Translated', 'dive-briefing-translated', 'dive-briefing-translated', '8396729_44137', 'What the divemaster says, and what it means. “Mild current.” You’ll see the whole reef. Quickly.'),
    ('WH08', 'Surface Interval', 'surface-interval', 'surface-interval', '1530371_44137', 'The hour between dives, minute by minute. Nitrogen leaves slowly. Snacks do not.'),
    ('WH09', 'Safety Stop', 'safety-stop', 'safety-stop', '1170981_44137', 'A dive computer frozen at 2:59. Meanwhile, the best fish swims by.'),
    ('WH10', 'Where the Air Went', 'where-the-air-went', 'where-the-air-went', '7214799_44137', 'One tank, 3,000 psi, fully accounted for. It was a grouper.'),
    ('WH11', 'Signal Flags', 'signal-flags', 'signal-flags', '9875933_44137', 'Six dive-boat flags. Only the first one is real. Respect the first one.'),
    ('WH12', 'House Rules', 'house-rules', 'house-rules', '6503382_44137', 'Dive boat. Effective immediately. Last one up the ladder buys the first round.'),
    # 3 Dec 2026: the flag towel, Water Hazard but coded WHF3 (Shopify tag design:whf3); mockups from the Shopify product
    ('WHF3', 'Snot Rag', 'snot-rag', 'snot-rag', '9420913_44137', 'Every diver knows the move: mask off, nose a faucet, and one towel in reach. Free defog.'),
]
# Shopify product images (front mockup, white back) for towels whose mockups are not in img/towels/
CDN = 'https://cdn.shopify.com/s/files/1/0787/3350/8794/files/'
MOCK = {'snot-rag': 'golf-towel-16x24-front-6b106303a57ec.jpg?v=1796306939'}

# House Colors (3 Dec 2026): the brand towels, Doolittle Scuba in navy, white and red. $28, same blank (Printful 1423).
# code, title, slug, handle stem, Printful SKU, one line, Shopify front mockup
HOUSE = [
    ('TWL-02', 'Breton Stripe', 'breton-stripe', 'breton-stripe', '7758179_44137', 'Navy sailor stripes, the seal in a red-ringed medallion and a braided rope border.', 'golf-towel-16x24-front-6b105e3e950c2.jpg?v=1796306938'),
    ('TWL-06', 'Diver Down', 'diver-down', 'diver-down', '5496059_44137', 'The red-and-white diver-down flag with the octopus mark on watch.', 'golf-towel-16x24-front-6b105eb78fd7f.jpg?v=1796306938'),
    ('TWL-09', 'Tartan', 'tartan', 'tartan', '7176176_44137', 'Navy and red tartan, for the diver who owns a good wool sweater and a better drysuit.', 'golf-towel-16x24-front-6b105f29de485.jpg?v=1796306938'),
    ('TWL-11', 'Life Ring', 'life-ring', 'life-ring', '1971802_44137', 'A ring buoy and a flotilla of inner tubes. In case of emergency, dry hands.', 'golf-towel-16x24-front-6b105f8b767b7.jpg?v=1796306938'),
    ('TWL-12', 'Compass Rose', 'compass-rose', 'compass-rose', '9208839_44137', 'A navy compass rose; hung from the grommet, north points straight up.', 'golf-towel-16x24-front-6b105ff008f67.jpg?v=1796306939'),
    ('TWL-13', 'Bubbles', 'bubbles', 'bubbles', '6660568_44137', 'Rising bubbles on navy, small at the bottom and big at the top. Thank you, Boyle.', 'golf-towel-16x24-front-6b10604aad048.jpg?v=1796306939'),
    ('TWL-14', 'Waves', 'waves', 'waves', '2643466_44137', 'Red, white and navy waves, the octopus breaking the surface.', 'golf-towel-16x24-front-6b1060a7d8d94.jpg?v=1796306939'),
    ('TWL-15', 'Checker Border', 'checker-border', 'checker-border', '5917814_44137', 'A navy checker border around a clean white field: the finish flag for the safety stop.', 'golf-towel-16x24-front-6b1060ff967c8.jpg?v=1796306939'),
    ('TWL-21', 'Stamp', 'stamp', 'stamp', '5609021_44137', 'The seal on a postage stamp, franked Dive Post · Surface Mail.', 'golf-towel-16x24-front-6b106158cfac9.jpg?v=1796306939'),
    ('TWL-22', 'Racing Stripes', 'racing-stripes', 'racing-stripes', '3356052_44137', 'Twin red racing stripes on navy. Won’t help your air consumption.', 'golf-towel-16x24-front-6b1061b43c522.jpg?v=1796306939'),
    ('TWL-24', 'Argyle', 'argyle', 'argyle', '7952669_44137', 'Navy and red argyle. The golf course called; we said no, we’re diving.', 'golf-towel-16x24-front-6b10624629d26.jpg?v=1796306939'),
    ('WHF1', 'Diver Down Classic', 'diver-down-classic', 'diver-down-classic', '9228407_44137', 'No jokes, no slogans: just the flag and the octopus on the stripe.', 'golf-towel-16x24-front-6b1062a4a4f13.jpg?v=1796306939'),
]
MOCK.update({h[2]: h[6] for h in HOUSE})
SETS = [('set-1', 'Set one', 'The first six: bingo, the mood gauge, the departures board, the forecast, the approved uses and the lost-property tag.', TOWELS[:6]),
        ('set-2', 'Set two', 'Six more for the bag: the briefing translated, the surface interval, the safety stop, the air, the flags and the house rules.', TOWELS[6:12]),
        ('flag', 'The flag towel', 'One for the mask: the diver-down flag, and everyone knows where it’s been.', TOWELS[12:])]

E = html.escape

# Beach blanket towels (4 Dec 2026, Eric: "Add these and beach blankets and body pillows to DoolittleScuba.com"): the
# 36 x 72 in illusion and life-size towels (Shopify collection beach-towels, tag series:ds-oi, $59, Printful). The list
# is tools/beach_blankets.json: code, title, handle, live (Active in the shop), the design line, and the Shopify image
# file names for the flat and the hanging mockup. Drafts say "Coming soon" and carry no shop link; archived designs are left out.
BEACH = json.load(open(os.path.join(ROOT, 'tools', 'beach_blankets.json'), encoding='utf-8'))
BEACH_PRICE = '$59'


def beach_card(b):
    slug = b['handle'].replace('-beach-towel', '') + '-beach-blanket-towel'
    flat, hang, thumb = f'{CDN}{b["flat"]}&width=1400', f'{CDN}{b["hang"]}&width=1400', f'{CDN}{b["flat"]}&width=600'
    buy = (f'<a class="txt" href="{SHOP}/products/{b["handle"]}" data-umami-event="towel-shop" data-umami-event-towel="{b["code"]}">In the shop &rarr;</a>'
           if b['live'] else '<span class="bt-soon">Coming soon</span>')
    return (f'<figure class="sh tw bt" id="d-{slug}" data-kind="towel" data-line="beach-blanket" data-slug="{slug}" data-code="{b["code"]}" data-price="{BEACH_PRICE}">'
            f'<button type="button" class="sh-img" data-front="{flat}" data-back="{hang}" '
            f'data-cap="{E(b["title"])} — beach blanket towel · 36 × 72 in · {BEACH_PRICE}" data-umami-event="towel-open" data-umami-event-towel="{b["code"]}">'
            f'<img src="{thumb}" width="600" height="600" loading="lazy" decoding="async" draggable="false" alt="{E(b["title"])} beach blanket towel laid flat: Printful mockup"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(b["title"])}</span><span class="mono tw-code">{b["code"]}</span></span>'
            f'<span class="dz-s">{E(b["line"])}</span>'
            f'<span class="tw-buy"><span class="price">{BEACH_PRICE}</span>{buy}</span>'
            f'<span class="sh-flip" role="group" aria-label="Show the towel flat or hanging"><button type="button" class="on" data-side="front" aria-pressed="true">Flat</button>'
            f'<button type="button" data-side="back" aria-pressed="false">Hanging</button></span></figcaption></figure>')


# Signature Series beach towels (16 Dec 2026, Eric: "Add these to the shop as coming soon and website"): the 14 painted
# Signature Series plates on the standard 30 x 60 in Printful beach towel (DS-SSC-1, Shopify tag series:ds-ssc, $49,
# active with hold:coming-soon). The list is tools/signature_towels.json: code, title, site (the /sites/ guide), handle,
# live, place, and the Shopify image file names for the flat and the hanging mockup. Set "live": true when the sample
# passes and the hold tag comes off, then re-run.
SIG = json.load(open(os.path.join(ROOT, 'tools', 'signature_towels.json'), encoding='utf-8'))
SIG_PRICE = '$49'


def sig_card(b):
    slug = b['handle']
    flat, hang, thumb = f'{CDN}{b["flat"]}&width=1400', f'{CDN}{b["hang"]}&width=1400', f'{CDN}{b["flat"]}&width=600'
    buy = (f'<a class="txt" href="{SHOP}/products/{b["handle"]}" data-umami-event="towel-shop" data-umami-event-towel="{b["code"]}">In the shop &rarr;</a>'
           if b['live'] else '<span class="bt-soon">Coming soon</span>')
    return (f'<figure class="sh tw bt" id="s-{b["site"]}" data-kind="towel" data-line="signature-beach" data-slug="{slug}" data-code="{b["code"]}" data-price="{SIG_PRICE}">'
            f'<button type="button" class="sh-img" data-front="{flat}" data-back="{hang}" '
            f'data-cap="{E(b["title"])} — Signature Series beach towel · 30 × 60 in · {SIG_PRICE}" data-umami-event="towel-open" data-umami-event-towel="{b["code"]}">'
            f'<img src="{thumb}" width="600" height="600" loading="lazy" decoding="async" draggable="false" alt="{E(b["title"])} Signature Series beach towel laid flat: Printful mockup"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(b["title"])}</span><span class="mono tw-code">{b["code"]}</span></span>'
            f'<span class="dz-s">{E(b["place"])} &middot; <a href="/sites/{b["site"]}/">site guide</a></span>'
            f'<span class="tw-buy"><span class="price">{SIG_PRICE}</span>{buy}</span>'
            f'<span class="sh-flip" role="group" aria-label="Show the towel flat or hanging"><button type="button" class="on" data-side="front" aria-pressed="true">Flat</button>'
            f'<button type="button" data-side="back" aria-pressed="false">Hanging</button></span></figcaption></figure>')



# Dive & Seek seek-and-find beach towels (16 Dec 2026, Eric: "These pass put them on the shop and website as coming soon"):
# 19 editions OI32-OI50 on the 36 x 72 in Printful beach towel (Shopify tag series:ds-oi, $59, active with hold:coming-soon).
# The list is tools/seek_towels.json: code, title, kind (portrait | landscape | photo), handle, live, line, img (stem in
# img/towels/seek/: <img>.webp the whole towel, <img>-detail.webp a close-up, -t.webp thumbnails).
SEEK = json.load(open(os.path.join(ROOT, 'tools', 'seek_towels.json'), encoding='utf-8'))
SEEK_PRICE = '$59'


def seek_card(b):
    img = lambda n: f'/img/towels/seek/{n}.webp?v={ver(f"img/towels/seek/{n}.webp")}'
    buy = (f'<a class="txt" href="{SHOP}/products/{b["handle"]}" data-umami-event="towel-shop" data-umami-event-towel="{b["code"]}">In the shop &rarr;</a>'
           if b['live'] else '<span class="bt-soon">Coming soon</span>')
    hang = 'hung lengthwise' if b['kind'] == 'portrait' else 'hung sideways'
    return (f'<figure class="sh tw bt" id="s-{b["img"]}" data-kind="towel" data-line="dive-seek" data-slug="{b["handle"]}" data-code="{b["code"]}" data-price="{SEEK_PRICE}">'
            f'<button type="button" class="sh-img" data-front="{img(b["img"])}" data-back="{img(b["img"] + "-detail")}" '
            f'data-cap="Dive &amp; Seek™: {E(b["title"])} — seek-and-find beach towel · 36 × 72 in · {SEEK_PRICE}" data-umami-event="towel-open" data-umami-event-towel="{b["code"]}">'
            f'<img src="{img(b["img"] + "-t")}" width="600" height="600" loading="lazy" decoding="async" draggable="false" alt="Dive &amp; Seek {E(b["title"])} seek-and-find beach towel artwork, {hang}"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(b["title"])}</span><span class="mono tw-code">{b["code"]}</span></span>'
            f'<span class="dz-s">{E(b["line"])}</span>'
            f'<span class="tw-buy"><span class="price">{SEEK_PRICE}</span>{buy}</span>'
            f'<span class="sh-flip" role="group" aria-label="Show the whole towel or a close-up"><button type="button" class="on" data-side="front" aria-pressed="true">Towel</button>'
            f'<button type="button" data-side="back" aria-pressed="false">Close-up</button></span></figcaption></figure>')


# Coastal map beach towels (16 Dec 2026, Eric: "Add to shopify and shop and website"): 28 coasts of NC, SC, GA, FL and AL,
# each in two looks (Satellite, Night Lights) and two sizes (30 x 60 in $49, 36 x 72 in $59). Shopify tag series:ds-ctw,
# active with hold:coming-soon. The list is tools/coastal_towels.json: code, place, state, img (stem in img/towels/coastal/:
# <img>-sat.webp / <img>-night.webp the whole towel, -t.webp thumbnails), handle_sat, handle_night, live.
COAST = json.load(open(os.path.join(ROOT, 'tools', 'coastal_towels.json'), encoding='utf-8'))
COAST_PRICE = '$49 · $59'


def coast_card(b):
    img = lambda n: f'/img/towels/coastal/{n}.webp?v={ver(f"img/towels/coastal/{n}.webp")}'
    if b['live']:
        # 19 Dec 2026: on sale. Each look is two products (36 x 72 in handle, 30 x 60 in handle + "-30x60"), so link both sizes.
        def look(name, h, tag):
            return (f'<span class="ct-look">{name}: '
                    f'<a class="txt" href="{SHOP}/products/{h}-30x60" data-umami-event="towel-shop" data-umami-event-towel="{b["code"]}-{tag}-30">30&times;60</a> &middot; '
                    f'<a class="txt" href="{SHOP}/products/{h}" data-umami-event="towel-shop" data-umami-event-towel="{b["code"]}-{tag}-36">36&times;72 &rarr;</a></span> ')
        buy = look('Satellite', b['handle_sat'], 'SAT') + look('Night Lights', b['handle_night'], 'NIGHT')
    else:
        buy = '<span class="bt-soon">Coming soon</span>'
    return (f'<figure class="sh tw bt" id="c-{b["img"]}" data-kind="towel" data-line="coastal-map" data-slug="{b["handle_sat"]}" data-code="{b["code"]}" data-price="$49">'
            f'<button type="button" class="sh-img" data-front="{img(b["img"] + "-sat")}" data-back="{img(b["img"] + "-night")}" '
            f'data-cap="{E(b["place"])} — coastal map beach towel, Satellite and Night Lights · 30 × 60 in $49 · 36 × 72 in $59" data-umami-event="towel-open" data-umami-event-towel="{b["code"]}">'
            f'<img src="{img(b["img"] + "-sat-t")}" width="600" height="600" loading="lazy" decoding="async" draggable="false" alt="{E(b["place"])} coastal map beach towel: the coast from satellite photos with towns, landmarks and dive sites marked"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(b["place"])}</span><span class="mono tw-code">{b["code"]}</span></span>'
            f'<span class="dz-s">{E(b["state"])}</span>'
            f'<span class="tw-buy"><span class="price">{COAST_PRICE}</span>{buy}</span>'
            f'<span class="sh-flip" role="group" aria-label="Show the Satellite or the Night Lights towel"><button type="button" class="on" data-side="front" aria-pressed="true">Satellite</button>'
            f'<button type="button" data-side="back" aria-pressed="false">Night Lights</button></span></figcaption></figure>')


# Classics beach towels (20 Dec 2026, Eric: page 84 towels to active): 25 designs on the standard 30 x 60 in Printful
# beach towel (Shopify tag series:ds-cl, $49), five families of five. tools/classic_towels.json: code, title, family,
# img (stem in img/towels/classics/: <img>.webp the whole towel, <img>-detail.webp a close-up, -t.webp thumbnail), handle, live.
CLASSIC = json.load(open(os.path.join(ROOT, 'tools', 'classic_towels.json'), encoding='utf-8'))
CLASSIC_PRICE = '$49'


def classic_card(b):
    img = lambda n: f'/img/towels/classics/{n}.webp?v={ver(f"img/towels/classics/{n}.webp")}'
    buy = (f'<a class="txt" href="{SHOP}/products/{b["handle"]}" data-umami-event="towel-shop" data-umami-event-towel="{b["code"]}">In the shop &rarr;</a>'
           if b['live'] else '<span class="bt-soon">Coming soon</span>')
    return (f'<figure class="sh tw bt" id="cl-{b["img"]}" data-kind="towel" data-line="classics" data-slug="{b["handle"]}" data-code="{b["code"]}" data-price="{CLASSIC_PRICE}">'
            f'<button type="button" class="sh-img" data-front="{img(b["img"])}" data-back="{img(b["img"] + "-detail")}" '
            f'data-cap="{E(b["title"])} — Classics beach towel · 30 × 60 in · {CLASSIC_PRICE}" data-umami-event="towel-open" data-umami-event-towel="{b["code"]}">'
            f'<img src="{img(b["img"] + "-t")}" width="600" height="600" loading="lazy" decoding="async" draggable="false" alt="{E(b["title"])} Classics beach towel artwork"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(b["title"])}</span><span class="mono tw-code">{b["code"]}</span></span>'
            f'<span class="dz-s">Classics &middot; {E(b["family"])}</span>'
            f'<span class="tw-buy"><span class="price">{CLASSIC_PRICE}</span>{buy}</span>'
            f'<span class="sh-flip" role="group" aria-label="Show the whole towel or a close-up"><button type="button" class="on" data-side="front" aria-pressed="true">Towel</button>'
            f'<button type="button" data-side="back" aria-pressed="false">Close-up</button></span></figcaption></figure>')


# The Good Life (20 Dec 2026): 11 designs, each a 36 x 72 in beach blanket towel ($59) and a 30 x 60 in wrap towel ($49)
# on the Printful beach towels (series:ds-glt). tools/goodlife_towels.json: code, title, img (stem in img/towels/goodlife/:
# <img>-bt.webp the blanket, <img>-wr.webp the wrap, -t.webp thumbnails), handle_blanket, handle_wrap, live.
GOODLIFE = json.load(open(os.path.join(ROOT, 'tools', 'goodlife_towels.json'), encoding='utf-8'))
GOODLIFE_PRICE = '$59 · $49'


def goodlife_card(b):
    img = lambda n: f'/img/towels/goodlife/{n}.webp?v={ver(f"img/towels/goodlife/{n}.webp")}'
    if b['live']:
        buy = (f'<span class="ct-look"><a class="txt" href="{SHOP}/products/{b["handle_blanket"]}" data-umami-event="towel-shop" data-umami-event-towel="{b["code"]}-BT">Beach blanket 36&times;72</a> &middot; '
               f'<a class="txt" href="{SHOP}/products/{b["handle_wrap"]}" data-umami-event="towel-shop" data-umami-event-towel="{b["code"]}-WR">Wrap 30&times;60 &rarr;</a></span>')
    else:
        buy = '<span class="bt-soon">Coming soon</span>'
    return (f'<figure class="sh tw bt" id="gl-{b["img"]}" data-kind="towel" data-line="good-life" data-slug="{b["handle_blanket"]}" data-code="{b["code"]}" data-price="$59">'
            f'<button type="button" class="sh-img" data-front="{img(b["img"] + "-bt")}" data-back="{img(b["img"] + "-wr")}" '
            f'data-cap="{E(b["title"])} — The Good Life · beach blanket towel 36 × 72 in $59 · wrap towel 30 × 60 in $49" data-umami-event="towel-open" data-umami-event-towel="{b["code"]}">'
            f'<img src="{img(b["img"] + "-bt-t")}" width="600" height="600" loading="lazy" decoding="async" draggable="false" alt="{E(b["title"])}, The Good Life beach blanket towel artwork"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(b["title"])}</span><span class="mono tw-code">{b["code"]}</span></span>'
            f'<span class="dz-s">The Good Life</span>'
            f'<span class="tw-buy"><span class="price">{GOODLIFE_PRICE}</span>{buy}</span>'
            f'<span class="sh-flip" role="group" aria-label="Show the beach blanket towel or the wrap towel"><button type="button" class="on" data-side="front" aria-pressed="true">Blanket</button>'
            f'<button type="button" data-side="back" aria-pressed="false">Wrap</button></span></figcaption></figure>')


def ver(rel):
    """the ?v= hash bust.py would give; bust.py rewrites it anyway"""
    import hashlib
    return hashlib.sha1(open(f'{ROOT}/{rel}', 'rb').read()).hexdigest()[:8]


def card(t, series='water-hazard', label='Water Hazard'):
    code, title, slug, handle, sku, line = t[:6]
    img = lambda n: f'/img/towels/{n}.webp?v={ver(f"img/towels/{n}.webp")}'
    if slug in MOCK:  # the mockup is the Shopify product image; Shopify sizes and crops it
        front, thumb = f'{CDN}{MOCK[slug]}&width=1400', f'{CDN}{MOCK[slug]}&width=480&height=700&crop=center'
    else:
        front, thumb = img(slug), img(slug + '-t')
    url = f'{SHOP}/products/{handle}-hand-towel'
    return (f'<figure class="sh tw" id="t-{slug}" data-kind="towel" data-line="{series}" data-slug="{slug}" data-code="{code}" data-sku="{sku}" data-price="{PRICE}" data-colour="Navy" data-hex="#102A54">'
            f'<button type="button" class="sh-img" data-front="{front}" data-back="{img(slug + "-art")}" '
            f'data-cap="{E(title)} — {label} hanging hand towel · 16 × 24 in · {PRICE}" data-umami-event="towel-open" data-umami-event-towel="{code}">'
            f'<img src="{thumb}" width="480" height="700" loading="lazy" decoding="async" draggable="false" alt="{E(title)} {label} hanging hand towel: Printful mockup"></button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(title)}</span><span class="mono tw-code">{code}</span></span>'
            f'<span class="dz-s">{E(line)}</span>'
            f'<span class="tw-buy"><span class="price">{PRICE}</span><a class="txt" href="{url}" data-umami-event="towel-shop" data-umami-event-towel="{code}">In the shop &rarr;</a></span>'
            f'<span class="sh-flip" role="group" aria-label="Show the towel or the artwork"><button type="button" class="on" data-side="front" aria-pressed="true">Towel</button>'
            f'<button type="button" data-side="back" aria-pressed="false">Artwork</button></span></figcaption></figure>')


STYLE = '''<style>
/* Water Hazard towels: navy and gold, the towels' own colours */
.hero .sheet img{width:100%;height:auto;display:block;border-radius:3px;border:1px solid rgba(255,255,255,.14)}
.tw-set{margin-top:clamp(22px,3.5vw,36px)}
.tw-set h3{font-size:var(--s2);color:var(--ink);display:flex;align-items:baseline;gap:10px}
.tw-set h3 .mono{font-size:var(--s-1);color:var(--muted)}
.tw-set > p{color:var(--muted);max-width:72ch;margin:6px 0 14px}
.tw-grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:26px 22px;max-width:960px}
@media (max-width:640px){.tw-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 12px}}
.tw .sh-img{aspect-ratio:480/700;border:1px solid var(--rule);border-radius:8px;background:#fff;box-shadow:0 10px 22px -18px rgba(18,42,85,.5)}
.tw .sh-img img{border-radius:7px;object-fit:cover}
.tw-code{font-size:var(--s-1);color:var(--muted);margin-left:auto}
.tw-buy{display:flex;align-items:baseline;gap:12px;margin-top:4px}
.tw-buy .price{font-weight:700;color:#B8862B}
.tw-buy:has(.ct-look){flex-wrap:wrap;gap:2px 12px}
.ct-look{flex:1 0 100%;font-size:.92em;opacity:.9}
.tw-specs{display:grid;grid-template-columns:max-content 1fr;gap:6px 18px;margin:0;max-width:72ch}
.tw-specs dt{font-family:var(--f-data,ui-monospace,monospace);font-size:var(--s-1);color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.tw-specs dd{margin:0}
.tw-house .sh-img{background:#0C1829}
.tw-shopset{margin:18px 0 0}
.bt .sh-img{aspect-ratio:1;background:#122A55;border-color:#1B2C52}
.bt-soon{font-family:var(--f-data,ui-monospace,monospace);font-size:var(--s-1);text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.tw-next{margin:18px 0 0;padding:12px 16px;border-left:3px solid #B8862B;background:rgba(184,134,43,.08);max-width:72ch}
</style>'''


def main_block():
    sets = ''.join(f'<div class="tw-set" id="{sid}"><h3>{name} <span class="mono">{len(ts)}</span></h3><p>{E(blurb)}</p>'
                   f'<div class="sh-grid tw-grid">{"".join(card(t) for t in ts)}</div></div>' for sid, name, blurb, ts in SETS)
    hero = f'/img/towels/hero-trio.webp?v={ver("img/towels/hero-trio.webp")}'
    return f'''<main>
  <div class="deep hero-band"><div class="wrap">
    <div class="hero">
      <div class="hero-copy">
        <p class="eyebrow">Doolittle Scuba &middot; Water Hazard</p>
        <h1>Hang one on the boat rail.</h1>
        <p class="lede">Hanging hand towels for the dive boat: thirteen Water Hazard jokes, from the briefing translated to the snot rag, and twelve House Colors designs in navy, white and red. 16 &times; 24 in microfiber, printed edge to edge on navy, with a gold grommet and ring. {PRICE} each.</p>
        <div class="cta">
          <a class="btn" data-umami-event="hero-towels" href="#towels">Water Hazard</a>
          <a class="btn ghost" data-umami-event="hero-towels-house" href="#house-colors">House Colors</a>
          <a class="btn ghost" data-umami-event="hero-towels-signature" href="#signature-beach-towels">Signature beach towels</a>
          <a class="btn ghost" data-umami-event="hero-towels-beach" href="#beach-blanket-towels">Beach blanket towels</a>
          <a class="btn ghost" data-umami-event="hero-towels-seek" href="#dive-and-seek">Dive &amp; Seek™</a>
          <a class="btn ghost" data-umami-event="hero-towels-coastal" href="#coastal-map-towels">Coastal map towels</a>
          <a class="btn ghost" data-umami-event="hero-towels-goodlife" href="#good-life-towels">The Good Life</a>
          <a class="btn ghost" data-umami-event="hero-towels-classics" href="#classics-towels">Classics</a>
        </div>
      </div>
      <figure class="sheet" style="margin:0">
        <div class="coord mono" aria-label="25 hanging hand towels, 16 by 24 inches, $28 each">25 HAND TOWELS &nbsp;&middot;&nbsp; 16 &times; 24 IN &nbsp;&middot;&nbsp; {PRICE}</div>
        <img src="{hero}" alt="Three Water Hazard towels side by side: Dive Briefing Translated, Dive Boat Bingo and Signal Flags" width="1800" height="900">
      </figure>
    </div>
  </div></div>
  <div class="wrap">

    <section id="towels" aria-labelledby="towels-h">
      <div class="head">
        <h2 id="towels-h">Water Hazard</h2>
        <p>Water Hazard: two sets of six and the flag towel, {PRICE} each. Tap a towel to see it large; switch a card to <em>Artwork</em> for the print itself.</p>
      </div>
{sets}
      <p class="tw-shopset"><a class="btn ghost" href="{SHOP}/collections/water-hazard" data-umami-event="towels-shop-water-hazard">Shop the Water Hazard set</a></p>
    </section>

    <section id="house-colors" class="tw-house" aria-labelledby="house-h">
      <div class="head">
        <h2 id="house-h">House Colors</h2>
        <p>Doolittle Scuba in navy, white and red: stripes, tartan, argyle, the diver-down flag and the seal, on the same hanging hand towel. Twelve designs, {PRICE} each. Tap a towel to see it large; switch a card to <em>Artwork</em> for the print itself.</p>
      </div>
      <div class="sh-grid tw-grid">{"".join(card(h, 'house-colors', 'House Colors') for h in HOUSE)}</div>
      <p class="tw-shopset"><a class="btn" href="{SHOP}/collections/house-colors" data-umami-event="towels-shop-house-colors">Shop the set</a></p>
      <p class="dz-note">Printful&rsquo;s mockups of our print files, not photographs. All artwork &copy; 2026 Doolittle Scuba L.L.C. Copying, printing or reuse of any design without written permission is prohibited.</p>
    </section>

    <section id="signature-beach-towels" aria-labelledby="sig-h">
      <div class="head">
        <h2 id="sig-h">Signature Series beach towels</h2>
        <p>All fourteen Signature Series dive sites on a standard 30 &times; 60 in beach towel: Eric&rsquo;s hand-drawn plate with loose brushed colour behind it, the site name, coordinates and dive flag down one side. {len(SIG)} designs, {SIG_PRICE} each{"" if any(b["live"] for b in SIG) else "; coming soon, while the samples are checked"}. Tap a towel to see it large; switch a card to <em>Hanging</em> for the other view.</p>
      </div>
      <div class="sh-grid tw-grid">{"".join(sig_card(b) for b in SIG)}</div>
      <dl class="tw-specs" style="margin-top:18px">
        <dt>Size</dt><dd>30 &times; 60 in</dd>
        <dt>Fabric</dt><dd>Soft, smooth polyester face over a cotton terry back</dd>
        <dt>Print</dt><dd>Edge to edge on the face; the back stays white</dd>
        <dt>Made</dt><dd>Made to order by Printful</dd>
        <dt>Price</dt><dd>{SIG_PRICE}</dd>
      </dl>
    </section>

    <section id="dive-and-seek" aria-labelledby="seek-h">
      <div class="head">
        <h2 id="seek-h">Dive &amp; Seek™ beach towels</h2>
        <p>Seek-and-find on a 36 &times; 72 in beach towel: a crowded dive scene with forty things hiding in it, and the list of what to find printed right on the towel. Twenty-four things, from a teapot to a garden gnome, and sixteen sea creatures in hats or holding something. {len(SEEK)} scenes, {SEEK_PRICE} each{"" if any(b["live"] for b in SEEK) else "; coming soon, while the samples are checked"}. Tap a towel to see it large; switch a card to <em>Close-up</em> to see how small the hiding gets. Stuck on the last one? <a href="/answers/#dive-and-seek" data-umami-event="towels-answers">The answers are here</a>, hidden until you tap.</p>
      </div>
      <h3 style="margin:26px 0 10px">Lengthwise</h3>
      <div class="sh-grid tw-grid">{"".join(seek_card(b) for b in SEEK if b["kind"] == "portrait")}</div>
      <h3 style="margin:26px 0 10px">Sideways</h3>
      <div class="sh-grid tw-grid">{"".join(seek_card(b) for b in SEEK if b["kind"] == "landscape")}</div>
      <h3 style="margin:26px 0 10px">Photo editions</h3>
      <div class="sh-grid tw-grid">{"".join(seek_card(b) for b in SEEK if b["kind"] == "photo")}</div>
      <dl class="tw-specs" style="margin-top:18px">
        <dt>Size</dt><dd>36 &times; 72 in</dd>
        <dt>Fabric</dt><dd>Soft, smooth polyester face over a cotton terry back</dd>
        <dt>Print</dt><dd>Edge to edge on the face</dd>
        <dt>Finds</dt><dd>40 per towel, each one different, with the word list on the towel</dd>
        <dt>Made</dt><dd>Made to order by Printful</dd>
        <dt>Price</dt><dd>{SEEK_PRICE}</dd>
      </dl>
    </section>

    <section id="coastal-map-towels" aria-labelledby="coast-h">
      <div class="head">
        <h2 id="coast-h">Coastal map beach towels</h2>
        <p>Twenty-eight beach towns and coasts from the Outer Banks to Mobile Bay, mapped from cloud-free satellite passes: the real coastline, sandbars and shallows, with the towns, landmarks and nearby dive sites marked. Each comes in two looks, <em>Satellite</em> by day and <em>Night Lights</em> with the towns lit up, and two sizes. {len(COAST)} coasts{"" if any(b["live"] for b in COAST) else "; coming soon, while the samples are checked"}. Tap a towel to see it large; switch a card to <em>Night Lights</em> for the other look.</p>
      </div>
      <div class="sh-grid tw-grid">{"".join(coast_card(b) for b in COAST)}</div>
      <dl class="tw-specs" style="margin-top:18px">
        <dt>Sizes</dt><dd>30 &times; 60 in ($49) or 36 &times; 72 in ($59)</dd>
        <dt>Looks</dt><dd>Satellite (day) and Night Lights</dd>
        <dt>Fabric</dt><dd>Soft, smooth polyester face over a cotton terry back</dd>
        <dt>Print</dt><dd>Edge to edge on the face</dd>
        <dt>Map</dt><dd>Made, compiled and edited by Eric. Contains modified Copernicus Sentinel data 2023&ndash;2026; night lights NASA Earth Observatory / NASA GIBS (VIIRS Black Marble); map data U.S. Census Bureau TIGER/Line</dd>
        <dt>Made</dt><dd>Made to order by Printful</dd>
      </dl>
    </section>

    <section id="good-life-towels" aria-labelledby="gl-h">
      <div class="head">
        <h2 id="gl-h">The Good Life</h2>
        <p>Luxury-house dive towels: a monogram trunk, a black card, a private island, a bottle of Surface Interval Brut R&eacute;serve. Each design comes as a 36 &times; 72 in beach blanket towel and a 30 &times; 60 in wrap towel laid out to read when it is tied on. {len(GOODLIFE)} designs, beach blanket $59, wrap $49. Tap a towel to see it large; switch a card to <em>Wrap</em> for the wrap towel.</p>
      </div>
      <div class="sh-grid tw-grid">{"".join(goodlife_card(b) for b in GOODLIFE)}</div>
      <dl class="tw-specs" style="margin-top:18px">
        <dt>Sizes</dt><dd>Beach blanket 36 &times; 72 in ($59), wrap 30 &times; 60 in ($49)</dd>
        <dt>Fabric</dt><dd>Soft, smooth polyester face over a cotton terry back</dd>
        <dt>Print</dt><dd>Edge to edge on the face</dd>
        <dt>Made</dt><dd>Made to order by Printful</dd>
      </dl>
    </section>

    <section id="classics-towels" aria-labelledby="cl-h">
      <div class="head">
        <h2 id="cl-h">Classics</h2>
        <p>Beach and poolside classics on the standard 30 &times; 60 in towel, in five families: stripes, resort, geometric, sea and retro, and motifs. Cabana and Breton stripes, gingham, Greek key, the diver-down flag, one fish swimming against the current. {len(CLASSIC)} designs, {CLASSIC_PRICE} each. Tap a towel to see it large; switch a card to <em>Close-up</em> for the detail.</p>
      </div>
      <div class="sh-grid tw-grid">{"".join(classic_card(b) for b in CLASSIC)}</div>
      <dl class="tw-specs" style="margin-top:18px">
        <dt>Size</dt><dd>30 &times; 60 in</dd>
        <dt>Fabric</dt><dd>Soft, smooth polyester face over a cotton terry back</dd>
        <dt>Print</dt><dd>Edge to edge on the face; the back stays white</dd>
        <dt>Made</dt><dd>Made to order by Printful</dd>
        <dt>Price</dt><dd>{CLASSIC_PRICE}</dd>
      </dl>
    </section>

    <section id="beach-blanket-towels" aria-labelledby="beach-h">
      <div class="head">
        <h2 id="beach-h">Beach blanket towels</h2>
        <p>The big ones: 36 &times; 72 in, soft enough to stretch out on, with the art printed edge to edge. Lay one down and the sand turns into a sinkhole, a maze or a life-size sea turtle. {len(BEACH)} designs, {BEACH_PRICE} each; {"all in the shop now" if all(b["live"] for b in BEACH) else str(sum(1 for b in BEACH if b["live"])) + " are in the shop now"}. Three of them, Mini Golf Holes 1&ndash;3, 4&ndash;6 and 7&ndash;9, lay out a full nine-hole course. Tap a towel to see it large; switch a card to <em>Hanging</em> for the other view.</p>
      </div>
      <div class="sh-grid tw-grid">{"".join(beach_card(b) for b in BEACH)}</div>
      <p class="tw-shopset"><a class="btn" href="{SHOP}/collections/beach-towels" data-umami-event="towels-shop-beach-blankets">Shop the beach blanket towels</a></p>
      <dl class="tw-specs" style="margin-top:18px">
        <dt>Size</dt><dd>36 &times; 72 in</dd>
        <dt>Fabric</dt><dd>Soft, smooth polyester face over a cotton terry back</dd>
        <dt>Print</dt><dd>Edge to edge on the face</dd>
        <dt>Made</dt><dd>Made to order by Printful</dd>
        <dt>Price</dt><dd>{BEACH_PRICE}</dd>
      </dl>
    </section>

    <section id="towel-specs" aria-labelledby="specs-h">
      <div class="head"><h2 id="specs-h">The hand towel</h2></div>
      <dl class="tw-specs">
        <dt>Size</dt><dd>16 &times; 24 in</dd>
        <dt>Fabric</dt><dd>Microfiber, 80% polyester, 20% polyamide; absorbent and quick-drying, about 4 oz</dd>
        <dt>Print</dt><dd>Sublimated on the front, edge to edge; white back</dd>
        <dt>Hardware</dt><dd>Gold grommet and ring in the corner, for the boat rail or the BC</dd>
        <dt>Made</dt><dd>Made to order by Printful &middot; machine wash cold</dd>
        <dt>Price</dt><dd>{PRICE}</dd>
      </dl>
    </section>

    <section id="make" aria-labelledby="make-h">
      <div class="head"><h2 id="make-h">More from the shop</h2></div>
      <div class="two">
        <div class="card">
          <h3>The shirts</h3>
          <p>Five collections, each on a page of its own: Signature Series, Certified-ish, Off-World Hunt Club, 1N73LL1G3NC3 and Surface Interval.</p>
          <a class="btn ghost" href="/#lines" data-umami-event="make-collections">See the collections</a>
        </div>
        <div class="card">
          <h3>The stickers</h3>
          <p>Thirty-seven packs of three, the Achievement Unlocked set and the singles.</p>
          <a class="btn ghost" href="/stickers/" data-umami-event="make-stickers">See the stickers</a>
        </div>
      </div>
    </section>

  </div>
</main>'''


HEAD_TITLE = 'Hanging hand towels: Water Hazard and House Colors · Do A Little Scuba @ Doolittle Scuba'
DESC = '16 × 24 in hanging hand towels for the dive boat: Water Hazard (Dive Briefing Translated, Where the Air Went, Snot Rag and more) and House Colors (Breton Stripe, Diver Down, Tartan, Argyle and more). Sublimated edge to edge, gold grommet and ring, made to order, $28.'


def build():
    src = open(f'{ROOT}/stickers/index.html', encoding='utf-8').read()
    head, rest = src.split('<main>', 1)
    tail = rest.split('</main>', 1)[1]
    # head: title, description, canonical, og, json-ld, page style
    head = re.sub(r'<title>.*?</title>', f'<title>{E(HEAD_TITLE)}</title>', head)
    head = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head)
    head = head.replace('https://doolittlescuba.com/stickers/', 'https://doolittlescuba.com/towels/')
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\1Hanging hand towels for the dive boat: Water Hazard and House Colors', head)
    head = re.sub(r'(<meta property="og:image" content=")[^"]*', r'\1https://doolittlescuba.com/img/og/towels.jpg', head)
    head = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', r'\1Three Water Hazard towels on navy', head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  '<script type="application/ld+json">{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Hanging hand towels · Do A Little Scuba @ Doolittle Scuba", '
                  '"url": "https://doolittlescuba.com/towels/", "description": "' + DESC.replace('"', '\\"') + '"}</script>', head, flags=re.S)
    head = re.sub(r'<style>\n/\* Stickers:.*?</style>', lambda m: STYLE, head, flags=re.S)
    tail = re.sub(r"<script>DS\.lightbox\(\);.*?</script>", '<script>DS.lightbox();</script>', tail)
    out = head + main_block() + tail
    os.makedirs(f'{ROOT}/towels', exist_ok=True)
    open(f'{ROOT}/towels/index.html', 'w', encoding='utf-8').write(out)
    print('towels/index.html:', len(TOWELS), 'Water Hazard +', len(HOUSE), 'House Colors +', len(SIG), 'Signature beach towels +', len(SEEK), 'Dive & Seek +', len(COAST), 'coastal map +', len(BEACH), 'beach blanket towels +', len(GOODLIFE), 'Good Life +', len(CLASSIC), 'Classics')


if __name__ == '__main__':
    build()
