#!/usr/bin/env python3
"""Surface Interval: all 59 tees on any of the 16 shirt colours (Eric, 31 Dec 2026: "Yes, open all sixteen").

  tools/si_any.py dry|colours CODES     add the Colour option and the fifteen new colours (90 sizes) to each listing
  tools/si_any.py dry|copy CODES        description, search description and tags
  tools/si_any.py dry|pictures CODES    photos on Chalky Mint and Red (si-any/<slug>-<aqua|red>-<view>.jpg, made by si_any_mockups)
  tools/si_any.py prices CODES[,BW]       set every size to the price in aquatic_designs.json / bubble_watcher.json
  tools/si_any.py check CODES           read back: counts, SKUs, prices, stock, shipping profile, barcodes
CODES: S01,S02 …, or a letter for a whole set (S, W, R, B, C, M), comma separated.

The six sizes on sale before keep their variant ids, SKUs, prices and barcodes; nothing is deleted. New Boat Banter sizes start without stock, so they
can't be bought until Printful is linked (tools/printful_link.py --only aquatic) and its sync puts them in stock. The name tees are made by our own order
job, so they are refused here until the copy of that job on main can read the colour (it runs from main every 15 minutes).
Run: Actions, "Rash guard fit note" on this branch, note = si-any. Report: fit-note-report.json.
"""
import html, json, os, re, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import aquatic_order as AO, aquatic_shopify as AS, printful_aquatic as PA

D = PA.D; REP = {}
RAW_MAIN = 'https://raw.githubusercontent.com/ScubaDoo-AI/doolittlescuba.com/main/tools/aquatic_order.py'
Q = '''query($h: String!) { productByIdentifier(identifier: {handle: $h}) { id title status tags descriptionHtml
  seo { description } options { id name position values } media(first: 50) { nodes { id alt } }
  variants(first: 100) { nodes { id sku price inventoryPolicy inventoryQuantity availableForSale selectedOptions { name value } barcode
    deliveryProfile { name } inventoryItem { tracked } } } } }'''
OPT = '''mutation($p: ID!, $o: [OptionCreateInput!]!) { productOptionsCreate(productId: $p, options: $o, variantStrategy: LEAVE_AS_IS) {
  userErrors { field message } } }'''
ADD = '''mutation($p: ID!, $v: [ProductVariantsBulkInput!]!) { productVariantsBulkCreate(productId: $p, variants: $v) {
  productVariants { id } userErrors { field message } } }'''
UPD = 'mutation($p: ProductUpdateInput!) { productUpdate(product: $p) { product { id } userErrors { field message } } }'


def call(q, v):
    r = next(iter(AO.shopify(q, v).values()))
    if r['userErrors']: raise RuntimeError(json.dumps(r['userErrors'])[:400])
    return r


def pick(arg):
    want = arg.upper().split(',')
    return [d for d in D['designs'] if d['code'] in want or d['code'][0] in want]


def read(d): return AO.shopify(Q, {'h': AS.handle_of(d)})['productByIdentifier'] or sys.exit('no listing ' + AS.handle_of(d))


def rows(d): return [(c, z, PA.any_sku(d, c, z), PA.price(d, z)) for c in PA.colour_order(d) for z in PA.SIZES]


def colours(d, p, go):
    have = {v['sku'] for v in p['variants']['nodes']}; own = PA.colour_order(d)[0]
    if not {PA.any_sku(d, own, z) for z in PA.SIZES} <= have: raise RuntimeError('the six sizes on sale are not the ones expected')
    new = [r for r in rows(d) if r[2] not in have]; opts = [o['name'] for o in p['options']]
    if not go: return f'{len(have)} there, {len(new)} to add, options {opts}'
    if 'Colour' not in opts: call(OPT, {'p': p['id'], 'o': [{'name': 'Colour', 'position': 1, 'values': [{'name': own['name']}]}]})
    if new:
        call(ADD, {'p': p['id'], 'v': [{'optionValues': [{'optionName': 'Colour', 'name': c['name']}, {'optionName': 'Size', 'name': z}],
             'price': f'{pr:.2f}', 'inventoryPolicy': 'DENY', 'taxable': True,
             'inventoryItem': {'sku': s, 'tracked': d['names'] == 0, 'requiresShipping': True, 'measurement': {'weight': {'value': 1, 'unit': 'POUNDS'}}}}
             for c, z, s, pr in new]})
    return check(d, read(d))


INK = ('in any of 16 colors. The inks follow the shirt: navy and red on the bright colors, white and red on Black, True Navy and Graphite, white and navy on Red. '
       'Water-based ink, printed to order.')


def copy(d, p, go):
    h = p['descriptionHtml']; n = h
    n = re.sub(r'(<strong>Back:</strong> the joke, 11 in wide, )white with (.*?) in red\.', r'\1with \2 in the accent color.', n)
    n = re.sub(r'(<strong>Shirt:</strong> Comfort Colors 1717, garment-dyed, )(?:true navy|black|graphite)\. Water-based white and red ink, printed to order\.', lambda m: m[1] + INK, n)
    if 'accent color.' not in n or INK not in n: raise RuntimeError('description not in the expected words')
    s = (p['seo'] or {}).get('description') or ''
    s2 = re.sub(r'(?:True Navy|Black|Graphite)(?:, Comfort Colors 1717)?\.\s*$', 'Any of 16 Comfort Colors shirt colors.', s)
    if go: call(UPD, {'p': {'id': p['id'], 'descriptionHtml': n, 'seo': {'description': s2}, 'tags': sorted(set(p['tags']) | {'any-colour', 'tone:light'})}})
    return {'description_changed': n != h, 'seo': [s, s2]}


def pictures(d, p, go):
    import mockups_hd as MH
    root = os.path.join(os.path.dirname(HERE), 'si-any'); paths, alts = [], []
    line = AS.title_of(d)[:-4]; have = ' '.join(m['alt'] or '' for m in p['media']['nodes'])
    for slug, name in (('aqua', 'Chalky Mint'), ('red', 'Red')):
        if f' in {name}, ' in have: continue
        for v, w in (('front', 'the DS mark over the slogan on the left chest'), ('back', 'the joke'), ('side', 'the right sleeve (Printful mockup)')):
            f = os.path.join(root, f'hd-{d["slug"]}-aquatic-{d["subset"]}-{slug}-{v}-light.jpg')
            if not os.path.exists(f): raise RuntimeError('missing picture ' + os.path.basename(f))
            paths.append(f); alts.append(f'{line} in {name}, {v}: {w}')
    if not go or not paths: return f'{len(paths)} to add'
    ids = [i for _, i in MH.upload(paths, alts, with_ids=True)]
    call(MH.UPD_M, {'files': [{'id': i, 'referencesToAdd': [p['id']]} for i in ids]})
    return f'{len(ids)} added'


SET = '''mutation($p: ID!, $v: [ProductVariantsBulkInput!]!) { productVariantsBulkUpdate(productId: $p, variants: $v) {
  userErrors { field message } } }'''


def prices(h, want, go):
    """Put a listing's sizes on (S-XL, 2XL-3XL) and read them back. Refuses a listing priced in a way it does not know."""
    get = lambda: AO.shopify(Q, {'h': h})['productByIdentifier'] or sys.exit('no listing ' + h)
    goal = lambda v: want[1] if next(o['value'] for o in v['selectedOptions'] if o['name'] == 'Size') in ('2XL', '3XL') else want[0]
    p = get(); V = p['variants']['nodes']; was = sorted({float(v['price']) for v in V})
    if not set(was) <= ({48.0, 51.0} if '-organic-' in h else {45.0, 48.0}) | set(want): raise RuntimeError(f'unexpected prices {was}')
    todo = [{'id': v['id'], 'price': f'{goal(v):.2f}'} for v in V if float(v['price']) != goal(v)]
    if go and todo:
        call(SET, {'p': p['id'], 'v': todo})
        V = get()['variants']['nodes']; left = [v['sku'] for v in V if float(v['price']) != goal(v)]
        if left: raise RuntimeError(f'{len(left)} not changed: {left[:4]}')
    return {'sizes': len(V), 'was': was, 'changed' if go else 'to change': len(todo), 'buyable': sum(v['availableForSale'] for v in V)}


def check(d, p):
    V = {v['sku']: v for v in p['variants']['nodes']}; R = rows(d); bad = []
    for c, z, s, pr in R:
        v = V.get(s)
        if not v: bad.append('missing ' + s); continue
        o = {x['name']: x['value'] for x in v['selectedOptions']}
        if o != {'Colour': c['name'], 'Size': z}: bad.append(f'{s} options {o}')
        if float(v['price']) != pr: bad.append(f'{s} price {v["price"]}')
    prof = {}
    for v in V.values(): k = (v['deliveryProfile'] or {}).get('name'); prof[k] = prof.get(k, 0) + 1
    return {'variants': len(V), 'extra': sorted(set(V) - {r[2] for r in R}), 'faults': bad[:8], 'buyable': sum(v['availableForSale'] for v in V.values()),
            'barcodes': sum(bool(v['barcode']) for v in V.values()), 'profiles': prof, 'photos': len(p['media']['nodes'])}


def main():
    go = sys.argv[1] != 'dry'; what = sys.argv[1] if go else sys.argv[3]; ds = pick(sys.argv[2])
    if go and what == 'colours' and any(d['names'] for d in ds):
        if 'def name_line' not in urllib.request.urlopen(RAW_MAIN, timeout=60).read().decode(): sys.exit('name tees: the order job on main cannot read the shirt colour yet')
    bad = 0
    if what == 'prices':   # name tees by code, and BW = the 18 Bubble Watcher tees
        jobs = [(d['code'], AS.handle_of(d), D['price']['custom' if d['names'] else 'stock']) for d in ds]
        if 'BW' in sys.argv[2].upper().split(','): jobs += [(c, h, PA.BW['price']) for h, c in AO.BW_HANDLE.items()]
        CAT = json.load(open('js/catalog.json'))
        if 'ORG' in sys.argv[2].upper().split(','):   # the organic name tees: the regular price + $3 (Eric, 31 Dec 2026)
            jobs += [(d['code'] + '-TDO', CAT[f"DS-AC{d['code']}-TDO"]['h'], [float(x) + 3 for x in D['price']['custom']]) for d in D['designs'] if d['names']]
        for c, h, w in jobs:
            try: r = prices(h, [float(x) for x in w], go)
            except (Exception, SystemExit) as e: r = 'FAILED ' + str(e)[:300]; bad += 1
            REP[c] = r; print(c, json.dumps(r, ensure_ascii=False), flush=True)
        ds = []
    for d in ds:
        try: r = check(d, read(d)) if what == 'check' else {'colours': colours, 'copy': copy, 'pictures': pictures}[what](d, read(d), go)
        except (Exception, SystemExit) as e: r = 'FAILED ' + str(e)[:300]; bad += 1
        REP[d['code']] = r; print(d['code'], json.dumps(r, ensure_ascii=False), flush=True)
    json.dump(REP, open('fit-note-report.json', 'w'), indent=1, ensure_ascii=False)
    sys.exit(1 if bad else 0)


if __name__ == '__main__': main()
