#!/usr/bin/env python3
"""The PrintKK swim trio as Shopify listings, Coming soon (Eric, 11 Dec 2026: "Add these items to the shop and website
as coming soon"; prices $49 / $59 / $39).

157 products from tools/kk_swim.json: 74 ruffle one-pieces (one per ruffle style Eric picked), 41 long sleeve two
pieces, 42 coverups, each belonging to one of the 41 His & Hers swim sets in tools/swim.json. Each product is created
ACTIVE with the tag hold:coming-soon (tools/launch_hold.py: the shop shows "Coming soon" instead of the buy buttons),
size as the only option, stock not tracked. The job cannot publish (no write_publications scope): the products were put
on the Online Store channel, and only that one, through the Shopify connector on 11 Dec 2026. They are NOT linked to PrintKK yet: the PrintKK
design code is kept in the metafield doolittle.printkk_design for the day the samples pass.

They carry series:swim-kk, not series:swim-pairs: the pair block on the product page reads the His & Hers Swim
collection 250 products at a time, and 246 are in it already. The description names the set and links the his half
and the other pieces of the set instead.

Images: PrintKK's mockups, faces cut off, on brand navy (tools/kk_swim_img.py). Front first, then back.

  python tools/kk_swim_shopify.py dry   [NN ...]     build the images and contact sheets only (kk-swim-out/)
  python tools/kk_swim_shopify.py apply [NN ...]     create or update the products of those sets (all sets if none)
  python tools/kk_swim_shopify.py dress [NN ...]     create the 41 sets' swim dresses (tools/kk_swim_dress.json) as hidden
                                                     DRAFTS, $59, Coming soon (Eric, 22 Dec 2026: photos to him first)
Writes kk-swim-out/report.json (handle, product id, image URLs) and kk-swim-out/sheet-*.jpg.
"""
import html, io, json, os, re, sys, time, uuid, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'tools')
from PIL import Image
import kk_swim_img as KI
from store_seo_audit import gql

OUT = 'kk-swim-out'
ONLINE_STORE = 'gid://shopify/Publication/226259370170'
SETS = {s['n']: s for s in json.load(open('tools/swim.json', encoding='utf-8'))}
ITEMS = json.load(open('tools/kk_swim.json', encoding='utf-8'))
DRESSES = json.load(open('tools/kk_swim_dress.json', encoding='utf-8'))
E = lambda s: html.escape(s, quote=False)
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

# kind -> (price, sizes, sku part, product type, style tag, [(view index, file suffix, alt suffix)])
KIND = {
    'rop': ('49.00', ['XS', 'S', 'M', 'L', 'XL', '2XL'], 'ROP', 'Swimsuit', 'ruffle-one-piece',
            [(2, 'front', 'front'), (3, 'back', 'back'), (0, 'worn-front', 'worn, front'), (4, 'worn-back', 'worn, back'),
             (5, 'worn-side', 'worn, from the side'), (6, 'worn-beach', 'worn, on the beach')]),
    'ls2': ('59.00', ['S', 'M', 'L', 'XL', '2XL'], 'LS2', 'Swimsuit', 'long-sleeve-two-piece',
            [(0, 'front', 'front'), (3, 'back', 'back'), (1, 'front-2', 'front, arm raised'), (2, 'front-3', 'front, hand on hip')]),
    'cov': ('39.00', ['One size'], 'CVR', 'Coverup', 'coverup',
            [(0, 'front', 'front'), (3, 'back', 'back'), (1, 'front-2', 'front, second view'), (2, 'front-3', 'front, third view')]),
    'sdr': ('59.00', ['S', 'M', 'L', 'XL', '2XL'], 'SDR', 'Swimsuit', 'swim-dress',
            [(0, 'worn-front', 'worn, front'), (2, 'front', 'front'), (3, 'back', 'back')]),
}
SDR_SIZES = [('S', '24.4', '12.4', '15.6'), ('M', '25.1', '13.4', '16.5'), ('L', '25.7', '14.4', '17.5'),
             ('XL', '26.4', '15.4', '18.5'), ('2XL', '27', '16.3', '19.5')]
STYLE_LINE = {
    'A': 'All-Over: the {hers} print on the ruffle and on the body.',
    'B': 'Pinstripe Ruffle: a solid ruffle finished with pinstripes at the hem, over a body in the {hers} print.',
    'C': 'Accent Ruffle: a solid ruffle in an accent colour taken from the print, over a body in the {hers} print.',
    'D': 'Ghost Ruffle: the ruffle carries a soft tonal version of the {hers} print; the body carries it in full colour.',
    'E': 'His-Print Ruffle: the ruffle carries his {his} print and the body carries her {hers} print.',
    'F': 'His Ghost Ruffle: the ruffle carries a soft tonal version of his {his} print over a body in the {hers} print.',
    'G': 'Ghost Body: the ruffle carries the {hers} print in full colour over a body in a soft tonal version of it.',
    'H': 'Solid Body: the ruffle carries the {hers} print over a solid body in the print’s ground colour.',
}
ROP_SIZES = [('XS', '21.3', '13.6', '14.4'), ('S', '21.9', '14.6', '15.4'), ('M', '22.4', '15.6', '16.3'),
             ('L', '23', '16.5', '17.3'), ('XL', '23.6', '17.7', '18.5'), ('2XL', '24.2', '18.9', '19.7')]


def link(e, text):
    return f'<a href="/products/{e["handle"]}">{E(text)}</a>'


def by_set(n, kind):
    return [x for x in ITEMS if x['n'] == n and x['kind'] == kind]


def description(e):
    s = SETS[e['n']]; pair, hers, his = s['pair'], s['hers'], s['his']
    his_links = (f'<a href="/products/{s["p"]["tr"]["handle"]}">{E(his)} swim trunks</a> and '
                 f'<a href="/products/{s["p"]["bs"]["handle"]}">board shorts</a>')
    rops, ls2, covs = by_set(e['n'], 'rop'), by_set(e['n'], 'ls2')[0], by_set(e['n'], 'cov')
    more = []
    if e['kind'] != 'rop': more.append(link(rops[0], 'ruffle one-piece') if len(rops) == 1 else
                                        'ruffle one-piece (' + ', '.join(link(r, r['variant']) for r in rops) + ')')
    if e['kind'] != 'ls2': more.append(link(ls2, 'long sleeve two-piece'))
    more += [link(c, 'coverup' + (f' in his {his} print' if c.get('his') else '')) for c in covs if c is not e]
    more.append(f'<a href="/products/{s["p"]["op"]["handle"]}">one-piece swimsuit</a>')
    more.append(f'<a href="/products/{s["p"]["hw"]["handle"]}">high-waisted</a>, <a href="/products/{s["p"]["st"]["handle"]}">string</a> '
                f'and <a href="/products/{s["p"]["bd"]["handle"]}">bandeau</a> bikinis')
    goes = f'<p>More of the {E(pair)} pair for her: {"; ".join(more)}.</p>'
    foot = f'<p>DS-SWIM-{e["n"]} · Design © 2026 Doolittle Scuba L.L.C.</p>'
    if e['kind'] == 'rop':
        sibs = [r for r in rops if r is not e]
        sib = (f'<p>The same suit in {"another ruffle style" if len(sibs) == 1 else "other ruffle styles"}: '
               + ', '.join(link(r, r['variant']) for r in sibs) + '.</p>') if sibs else ''
        rows = ''.join(f'<tr><td><strong>{a}</strong></td><td>{b}</td><td>{c}</td><td>{d}</td></tr>' for a, b, c, d in ROP_SIZES)
        return (f'<p>Part of the {E(pair)} his-and-hers swim pair by Doolittle Scuba. Hers: the {E(hers)} print on an off-shoulder ruffle one-piece. His: {his_links}.</p>'
                f'<p>{E(STYLE_LINE[e["letter"]].format(hers=hers, his=his))}</p>{sib}{goes}'
                '<ul><li>Off-shoulder one-piece with a ruffle across the neckline, front and back</li>'
                '<li>Printed edge to edge, with a small DS mark at the left hip</li><li>Polyester swim fabric</li>'
                '<li>Sizes XS to 2XL</li><li>Made to order</li></ul>'
                '<p><strong>Size guide</strong> (the suit laid flat, inches)</p><table cellpadding="5"><tbody>'
                '<tr><td> </td><td><strong>LENGTH</strong></td><td><strong>HALF BUST</strong></td><td><strong>HALF HIP</strong></td></tr>'
                f'{rows}</tbody></table>{foot}')
    if e['kind'] == 'ls2':
        return (f'<p>Part of the {E(pair)} his-and-hers swim pair by Doolittle Scuba. Hers: the {E(hers)} print on a long sleeve two-piece. His: {his_links}.</p>{goes}'
                '<ul><li>Long sleeve swim top with a crew neck, cropped at the waist, and high-waisted bottoms</li>'
                '<li>Printed edge to edge, with a small DS mark at the left hip of the bottoms</li><li>Polyester and spandex</li>'
                f'<li>Sizes S to 2XL</li><li>Made to order</li></ul>{foot}')
    if e['kind'] == 'sdr':
        rows = ''.join(f'<tr><td><strong>{a}</strong></td><td>{b}</td><td>{c}</td><td>{d}</td></tr>' for a, b, c, d in SDR_SIZES)
        return (f'<p>Part of the {E(pair)} his-and-hers swim pair by Doolittle Scuba. Hers: the {E(hers)} print on a cross-back swim dress. His: {his_links}.</p>{goes}'
                '<ul><li>Cross-back swim dress with a cutout at the waist and a tie at the back</li>'
                '<li>Printed front and back, with small DS marks</li><li>Sizes S to 2XL</li><li>Made to order</li></ul>'
                '<p><strong>Size guide</strong> (laid flat, inches)</p><table cellpadding="5"><tbody>'
                '<tr><td> </td><td><strong>LENGTH</strong></td><td><strong>HALF WAIST</strong></td><td><strong>HALF HIP</strong></td></tr>'
                f'{rows}</tbody></table>{foot}')
    what = f'in his {E(his)} print' if e.get('his') else 'in the pair’s own patterns and colours'
    return (f'<p>Part of the {E(pair)} his-and-hers swim pair by Doolittle Scuba. Hers: a coverup made to go with the pair, {what}. His: {his_links}.</p>{goes}'
            '<ul><li>Loose V-neck coverup with short open sleeves and side slits; black lace trim at the neckline, sleeves and hem</li>'
            '<li>Printed front and back, with a small DS mark</li><li>Polyester and spandex</li>'
            '<li>One size: 30.3 in long, 30.7 in across the bust and 27.6 in across the hem, laid flat</li><li>Made to order</li></ul>'
            f'{foot}')


def seo_title(e):
    if e['kind'] == 'rop': return f'{SETS[e["n"]]["hers"]} Ruffle One-Piece, {e["variant"]} · Doolittle Scuba'
    return f'{e["title"]} · Doolittle Scuba'


def seo_desc(e):
    s = SETS[e['n']]
    what = {'rop': f'Off-shoulder ruffle one-piece swimsuit in the {s["hers"]} print, {e.get("variant", "")} style. Sizes XS to 2XL.',
            'ls2': f'Long sleeve two-piece swimsuit in the {s["hers"]} print: cropped swim top and high-waisted bottoms. Sizes S to 2XL.',
            'sdr': f'Cross-back swim dress in the {s["hers"]} print, with a cutout at the waist and a tie at the back. Sizes S to 2XL.',
            'cov': f'Swim coverup made to go with the {s["pair"]} pair. One size.'}[e['kind']]
    end = 'Printed front and back, made to order.' if e['kind'] in ('cov', 'sdr') else 'Printed edge to edge, made to order.'
    return f'{what} Part of the {s["pair"]} his-and-hers swim pair by Doolittle Scuba. {end}'[:320]


def fetch(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60) as r:
                return r.read()
        except Exception as x:
            err = x; time.sleep(3 + i * 4)
    raise RuntimeError(f'fetch {url}: {err!r}')


def mockups(e):
    urls = e['images']
    want = {'19CGMB': 9, 'WJMRN': 4, 'VCKPQ1': 5, '35SGJT': 5}[e['printkk']]
    if len(urls) < want:                                   # the state missed them: ask PrintKK
        import printkk as kk
        c, r = kk.call('GET', f'/api/v1/design/{e["design"]}')
        urls = ((r.get('data') or {}).get('designImageUrls') or []) if isinstance(r, dict) else []
    if len(urls) != want: raise RuntimeError(f'{e["key"]}: {len(urls)} mockups, expected {want}')
    return urls


MATTE = {}


def images(e):
    """[(file name, alt, jpeg bytes, PIL image)] for one product, front first."""
    urls = mockups(e); out = []
    base = f'ds-swim-{e["n"]}-' + slug(KIND[e["kind"]][4] + (' ' + e['variant'] if e.get('variant') else '') + (' his print' if e.get('his') else ''))
    for v, suf, alt in KIND[e['kind']][5]:
        name, top = KI.VIEWS[e['printkk']][v]
        im = Image.open(io.BytesIO(fetch(urls[v]))).convert('RGB')
        if im.size != (1200, 1200): raise RuntimeError(f'{e["key"]} view {v}: size {im.size}')
        if name != 'beach':
            k = (e['printkk'], v)
            if k not in MATTE: MATTE[k] = Image.open(f'tools/data/kk_swim_matte/{e["printkk"]}_{v}.png')
            c = KI.check(im, MATTE[k])
            if c < 0.97: raise RuntimeError(f'{e["key"]} view {v} ({name}): background match {c:.3f}, not the expected view')
            im = (KI.cut if e['kind'] == 'sdr' else KI.on_navy)(im, MATTE[k])
        im = KI.crop_sq(im, top)
        b = io.BytesIO(); im.save(b, 'JPEG', quality=90, optimize=True)
        out.append((f'{base}-{suf}.jpg', f'{e["title"]}: {alt}', b.getvalue(), im))
    return out


STAGE_M = '''mutation($input: [StagedUploadInput!]!) { stagedUploadsCreate(input: $input) {
  stagedTargets { url resourceUrl parameters { name value } } userErrors { field message } } }'''
SET_M = '''mutation($i: ProductSetInput!, $h: ProductSetIdentifiers) { productSet(synchronous: true, input: $i, identifier: $h) {
  product { id handle status } userErrors { field message } } }'''
PUB_M = 'mutation($id: ID!, $p: [PublicationInput!]!) { publishablePublish(id: $id, input: $p) { userErrors { field message } } }'
MEDIA_Q = 'query($ids: [ID!]!) { nodes(ids: $ids) { ... on Product { id handle media(first: 10) { nodes { ... on MediaImage { fileStatus image { url } } } } } } }'
FIND_Q = 'query($h: String!) { productByIdentifier(identifier: {handle: $h}) { id } }'


def stage(files):
    ins = [{'filename': n, 'mimeType': 'image/jpeg', 'httpMethod': 'POST', 'resource': 'IMAGE', 'fileSize': str(len(b))} for n, _, b, _ in files]
    st = gql(STAGE_M, {'input': ins})['stagedUploadsCreate']
    if st['userErrors']: raise RuntimeError(f'stagedUploadsCreate: {st["userErrors"]}')
    srcs = []
    for (n, _, b, _), t in zip(files, st['stagedTargets']):
        bd = uuid.uuid4().hex; body = b''
        for x in t['parameters']: body += f'--{bd}\r\nContent-Disposition: form-data; name="{x["name"]}"\r\n\r\n{x["value"]}\r\n'.encode()
        body += f'--{bd}\r\nContent-Disposition: form-data; name="file"; filename="{n}"\r\nContent-Type: image/jpeg\r\n\r\n'.encode() + b + f'\r\n--{bd}--\r\n'.encode()
        for i in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(t['url'], data=body, method='POST', headers={'Content-Type': f'multipart/form-data; boundary={bd}'}), timeout=120) as r:
                    if r.status in (200, 201, 204): break
            except Exception as x:
                if i == 3: raise RuntimeError(f'staged upload {n}: {x!r}')
                time.sleep(3 + i * 3)
        srcs.append(t['resourceUrl'])
    return srcs


def product_input(e, srcs, files):
    price, sizes, part, ptype, style, _ = KIND[e['kind']]
    sku = f'DS-SWIM-{e["n"]}-{part}{e.get("letter", "")}{"2" if e.get("his") else ""}'
    tags = ['swim', 'his-and-hers', 'series:swim-kk', f'set:{e["n"]}', f'style:{style}', 'aop', 'fulfil:printkk', 'hold:coming-soon']
    if e.get('variant'): tags.append('ruffle:' + slug(e['variant']))
    if e.get('his'): tags.append('his-print')
    return {'title': e['title'], 'handle': e['handle'], 'descriptionHtml': description(e), 'vendor': 'Doolittle Scuba Designs',
            'productType': ptype, 'status': 'DRAFT' if e['kind'] == 'sdr' else 'ACTIVE', 'tags': tags,
            'seo': {'title': seo_title(e), 'description': seo_desc(e)},
            'metafields': [{'namespace': 'doolittle', 'key': 'printkk_design', 'type': 'single_line_text_field', 'value': e['design']},
                           {'namespace': 'doolittle', 'key': 'printkk_product', 'type': 'single_line_text_field', 'value': e['printkk']}],
            'productOptions': [{'name': 'Size', 'position': 1, 'values': [{'name': z} for z in sizes]}],
            'variants': [{'optionValues': [{'optionName': 'Size', 'name': z}], 'price': price, 'taxable': True,
                          'sku': sku + ('' if z == 'One size' else f'-{z}'), 'inventoryPolicy': 'CONTINUE',
                          'inventoryItem': {'tracked': False, 'requiresShipping': True}} for z in sizes],
            'files': [{'originalSource': s, 'alt': a, 'filename': n, 'contentType': 'IMAGE'} for s, (n, a, _, _) in zip(srcs, files)]}


def one(e, apply):
    try:
        files = images(e); rec = {'key': e['key'], 'handle': e['handle'], 'thumbs': [f[3].resize((220, 220), Image.LANCZOS) for f in files]}
        if not apply: return rec
        have = gql(FIND_Q, {'h': e['handle']})['productByIdentifier']
        if have:                                                   # made on an earlier run: leave it (images are not re-uploaded)
            rec['existed'] = True; rec['id'] = have['id']; return rec
        r = gql(SET_M, {'i': product_input(e, stage(files), files)})['productSet']
        if r['userErrors']: rec['error'] = str(r['userErrors']); return rec
        rec['id'] = r['product']['id']
        return rec                                                 # publishing to the Online Store is done by hand or through the
                                                                   # Shopify connector: this app has no write_publications scope
    except BaseException as x:
        return {'key': e['key'], 'handle': e['handle'], 'error': repr(x)[:400]}


def sheets(recs):
    for kind in KIND:
        rows = [r for r in recs if r.get('thumbs') and next(x for x in ITEMS + DRESSES if x['key'] == r['key'])['kind'] == kind]
        for i in range(0, len(rows), 20):
            part = rows[i:i + 20]; w = max(len(r['thumbs']) for r in part)
            S = Image.new('RGB', (220 * w, 220 * len(part)), 'white')
            for y, r in enumerate(part):
                for x, t in enumerate(r['thumbs']): S.paste(t, (x * 220, y * 220))
            S.save(f'{OUT}/sheet-{kind}-{i // 20 + 1:02d}.jpg', quality=82)
            open(f'{OUT}/sheet-{kind}-{i // 20 + 1:02d}.txt', 'w').write('\n'.join(r['key'] for r in part))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'dry'; only = set(sys.argv[2:])
    todo = [e for e in (DRESSES if mode == 'dress' else ITEMS) if not only or e['n'] in only]
    os.makedirs(OUT, exist_ok=True)
    with ThreadPoolExecutor(5) as ex: recs = list(ex.map(lambda e: one(e, mode in ('apply', 'dress')), todo))
    sheets(recs)
    if mode in ('apply', 'dress'):                                        # image URLs, once Shopify has processed them
        ids = [r['id'] for r in recs if r.get('id')]; urls = {}
        for attempt in range(12):
            pend = 0
            for i in range(0, len(ids), 40):
                for n in gql(MEDIA_Q, {'ids': ids[i:i + 40]})['nodes']:
                    m = [x for x in n['media']['nodes'] if x]
                    if m and all(x.get('image') for x in m): urls[n['id']] = [x['image']['url'] for x in m]
                    else: pend += 1
            if not pend: break
            time.sleep(10)
        for r in recs:
            if r.get('id'): r['images'] = urls.get(r['id'])
    for r in recs: r.pop('thumbs', None)
    json.dump(recs, open(f'{OUT}/report.json', 'w'), indent=1)
    bad = [r for r in recs if r.get('error') or r.get('publish_error')]
    summary = dict(mode=mode, products=len(recs), created=sum(1 for r in recs if r.get('id') and not r.get('existed')),
                   existed=sum(1 for r in recs if r.get('existed')), errors=len(bad))
    print(json.dumps(summary)); [print(' ', r['key'], r.get('error') or r.get('publish_error')) for r in bad]
    with open(os.environ.get('GITHUB_STEP_SUMMARY', os.devnull), 'a') as f:
        f.write('## PrintKK swim listings\n\n' + '\n'.join(f'- {k}: {v}' for k, v in summary.items()) + '\n'
                + ''.join(f'- {r["key"]}: {r.get("error") or r.get("publish_error")}\n' for r in bad))
    if bad: sys.exit(1)


if __name__ == '__main__':
    main()
