"""Woven line descriptions from the Diver Down sample (Eric, 9 Dec 2026, care label photos and "colors will be darker").

Blankets and sets (the blanket line):
  - "100% cotton, with the design woven" -> "100% cotton, woven in the USA of globally sourced yarns, with the design woven"
  - care -> "Machine wash cold on a gentle cycle with a mild detergent. Non-chlorine bleach only when needed. Tumble dry low. Do not wring."
Every woven product (blankets, pillows, sets):
  - "Woven colour reads slightly softer than it does on screen." -> the darker-colour note
Idempotent. Modes: dry | apply. Writes woven-desc-report.json.
"""
import json, sys, time
sys.path.insert(0, 'tools')
from store_seo_audit import gql

mode = sys.argv[1] if len(sys.argv) > 1 else 'dry'
COLOUR_OLD = 'Woven colour reads slightly softer than it does on screen.'
COLOUR_NEW = 'Woven colour comes out a shade darker than the previews: the red weaves as a deep burgundy.'
SUBS_BLANKET = [
    ('100% cotton, with the design woven in coloured yarn', '100% cotton, woven in the USA of globally sourced yarns, with the design woven in coloured yarn'),
    ('Machine wash cold on a gentle cycle. Do not bleach or wring.',
     'Machine wash cold on a gentle cycle with a mild detergent. Non-chlorine bleach only when needed. Tumble dry low. Do not wring.'),
    ('Blanket: machine wash cold on a gentle cycle. Do not bleach or wring.',
     'Blanket: machine wash cold on a gentle cycle with a mild detergent. Non-chlorine bleach only when needed. Tumble dry low. Do not wring.'),
]
Q = ('query($a:String){ products(first:100, after:$a, query:"product_type:\'Woven Blanket\' OR product_type:\'Woven Pillow\' OR product_type:\'Woven Set\'")'
     '{ nodes{ id title productType descriptionHtml } pageInfo{ hasNextPage endCursor } } }')
M = 'mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id } userErrors{ field message } } }'
items, a = [], None
while True:
    d = gql(Q, {'a': a})['products']; items += d['nodes']
    if not d['pageInfo']['hasNextPage']: break
    a = d['pageInfo']['endCursor']
rep = dict(mode=mode, total=len(items), updated=[], unchanged=[], errors=[])
for p in items:
    h = h0 = p['descriptionHtml'] or ''
    h = h.replace(COLOUR_OLD, COLOUR_NEW)
    if p['productType'] in ('Woven Blanket', 'Woven Set') and 'woven in the USA' not in h:
        for o, n in SUBS_BLANKET:
            if o in h and n not in h: h = h.replace(o, n, 1)
    if 'made in the USA' not in h:   # pillow law tag (Eric 9 Dec 18:07): cover made in the US, 1.65 lb all-new fill
        if p['productType'] == 'Woven Pillow':
            h = h.replace('the same design on front and back.</li>', 'the same design on front and back. Cover made in the USA.</li>', 1)
            h = h.replace('Poly-filled and sewn closed.', 'Filled with 1.65 lb of all-new poly fill and sewn closed.', 1)
        elif p['productType'] == 'Woven Set':
            h = h.replace('the same design on front and back, poly-filled and sewn closed.',
                          'the same design on front and back, covers made in the USA, each filled with 1.65 lb of all-new poly fill and sewn closed.', 1)
    if h == h0: rep['unchanged'].append(p['title']); continue
    if mode != 'apply': rep['updated'].append(p['title']); continue
    err = None
    for attempt in range(4):
        try:
            r = gql(M, {'p': {'id': p['id'], 'descriptionHtml': h}})['productUpdate']; err = r['userErrors'] or None; break
        except BaseException as x:
            err = repr(x)[:300]; time.sleep(5 + attempt * 5)
    (rep['errors'].append([p['title'], err]) if err else rep['updated'].append(p['title']))
json.dump(rep, open('woven-desc-report.json', 'w'), indent=1)
print(f"{mode}: total {rep['total']}, updated {len(rep['updated'])}, unchanged {len(rep['unchanged'])}, errors {len(rep['errors'])}")
for t in rep['unchanged'] + [e[0] for e in rep['errors']]: print('  check:', t)
