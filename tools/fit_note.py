"""Rash guard fit note (Eric, 8 Dec 2026: "Make a note to size up rash guards if not preferred tight").

Adds "Fitted to sit close. If you don't want it tight, size up." to every rash guard whose description has no
"size up" line yet (men's short sleeve, youth, kids), after the first sentence of its fit paragraph ("<p>Fitted cut ...").
The long sleeves already say "Runs small: size up for a relaxed fit." and are left alone. Idempotent.
Modes: dry (report only) | apply. Writes fit-note-report.json.
"""
import json, re, sys, time
sys.path.insert(0, 'tools')
from store_seo_audit import gql

NOTE = "Fitted to sit close. If you don't want it tight, size up."
mode = sys.argv[1] if len(sys.argv) > 1 else 'dry'
Q = ('query($a:String){ products(first:100, after:$a, query:"product_type:\'Rash guard\'"){ nodes{ id title status descriptionHtml } '
     'pageInfo{ hasNextPage endCursor } } }')
M = 'mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id } userErrors{ field message } } }'
items, a = [], None
while True:
    d = gql(Q, {'a': a})['products']; items += d['nodes']
    if not d['pageInfo']['hasNextPage']: break
    a = d['pageInfo']['endCursor']
rep = dict(mode=mode, total=len(items), updated=[], already=[], no_fit_paragraph=[], errors=[])

def add(h):
    m = re.search(r'<p>(Fitted[^<]*?\.)( )', h)
    if not m: return None
    return h[:m.end(1)] + ' ' + NOTE + h[m.end(1):]

for p in items:
    h = p['descriptionHtml'] or ''
    if 'size up' in h.lower(): rep['already'].append(p['title']); continue
    new = add(h)
    if not new: rep['no_fit_paragraph'].append(p['title']); continue
    if mode != 'apply': rep['updated'].append(p['title']); continue
    err = None
    for attempt in range(4):
        try:
            r = gql(M, {'p': {'id': p['id'], 'descriptionHtml': new}})['productUpdate']
            err = r['userErrors'] or None; break
        except BaseException as x:
            err = repr(x)[:300]; time.sleep(5 + attempt * 5)
    (rep['errors'].append([p['title'], err]) if err else rep['updated'].append(p['title']))
json.dump(rep, open('fit-note-report.json', 'w'), indent=1)
print(f"{mode}: total {rep['total']}, updated {len(rep['updated'])}, already {len(rep['already'])}, "
      f"no fit paragraph {len(rep['no_fit_paragraph'])}, errors {len(rep['errors'])}")
for t in rep['no_fit_paragraph'] + [e[0] for e in rep['errors']]: print('  check:', t)
