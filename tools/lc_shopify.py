"""Finish the luggage cover drafts in Shopify (8 Dec 2026).

PrintKK publishes each DS-LC design to Shopify as a Draft in the Luggage Covers collection, titled
"Doolittle Scuba <Design> Luggage Cover (DS-LC-NN)", with PrintKK's own description and 8 mockups. This finds every
product in that collection whose title still carries "(DS-LC-NN)" and sets, from tools/luggage_covers.json:
title "<Design> Luggage Cover", our description (the design's own line, the back, the specs, the sizes), type
Luggage Cover, tags, SEO, and adds the front-beside-back preview from the site (alt says "front", so the shop's deck
card leads with it). Status, price, handle, vendor and variants are left alone. Done products (title without the
code) are skipped, so it can be re-run while PrintKK is still publishing. Modes: dry | apply.
"""
import html, json, re, sys, time
sys.path.insert(0, 'tools')
from store_seo_audit import gql

mode = sys.argv[1] if len(sys.argv) > 1 else 'dry'
COLL = 'gid://shopify/Collection/495299166394'
L = {c['code']: c for c in json.load(open('tools/luggage_covers.json', encoding='utf-8'))}
SETS = {'Cargo': 'cargo', 'Official': 'official', 'Dive Gear': 'dive-gear', 'Reef': 'reef', 'Certified-ish': 'certified-ish'}


def desc(c):
    return (f"<p>{html.escape(c['blurb'], quote=False)}</p>"
            "<p>On the back: the Doolittle Scuba mark in the front's colours, and a note for whoever finds it: "
            "<em>If found, it is probably on its way to a dive.</em></p>"
            "<ul><li>Stretch luggage cover in thick, high-stretch polyester with reinforced wrapped seams, printed edge to edge on the front and the back.</li>"
            "<li>Openings for the trolley handle and the top and side handles; a zip and buckle close it along the bottom.</li>"
            "<li>Sizes: S fits 18–21 in suitcases, M 22–24 in, L 25–28 in, XL 29–32 in (height without the wheels). For a soft-shell case, go one size up.</li>"
            "<li>Cover only; the suitcase is not included.</li><li>Made to order.</li></ul>"
            f"<p>{c['code']} · Design © 2026 Doolittle Scuba L.L.C.</p>")


Q = 'query($c:ID!,$a:String){ collection(id:$c){ products(first:100, after:$a){ nodes{ id title } pageInfo{ hasNextPage endCursor } } } }'
M = ('mutation($p:ProductUpdateInput!,$m:[CreateMediaInput!]){ productUpdate(product:$p, media:$m){ product{ id title } '
     'userErrors{ field message } } }')
prods, a = [], None
while True:
    d = gql(Q, {'c': COLL, 'a': a})['collection']['products']
    prods += d['nodes']
    if not d['pageInfo']['hasNextPage']: break
    a = d['pageInfo']['endCursor']
rep = dict(mode=mode, in_collection=len(prods), updated=[], done_already=[], unknown=[], errors=[])
for p in prods:
    m = re.search(r'\((DS-LC-\d\d)\)', p['title'])
    if not m: rep['done_already'].append(p['title']); continue
    c = L.get(m.group(1))
    if not c: rep['unknown'].append(p['title']); continue
    nn = c['code'][-2:]
    pin = {'id': p['id'], 'title': f"{c['design']} Luggage Cover", 'descriptionHtml': desc(c), 'productType': 'Luggage Cover',
           'tags': ['luggage-cover', 'series:ds-lc', f'design:LC{nn}', f"lc-set:{SETS[c['set']]}", 'fulfil:printkk', 'home-goods', 'travel'],
           'seo': {'title': f"{c['design']} Luggage Cover · Doolittle Scuba",
                   'description': f"{c['blurb']} Stretch luggage cover, printed front and back, sizes S to XL."[:320]}}
    media = [{'mediaContentType': 'IMAGE', 'originalSource': f'https://doolittlescuba.com/img/lc/ds-lc-{nn}-front-back.webp',
              'alt': f"{c['design']} luggage cover: the front beside the back (print preview)"}]
    if mode != 'apply': rep['updated'].append(c['code']); continue
    try:
        r = gql(M, {'p': pin, 'm': media})['productUpdate']
        if r.get('userErrors'): rep['errors'].append([c['code'], r['userErrors']])
        else: rep['updated'].append(c['code'])
    except BaseException as x:
        rep['errors'].append([c['code'], repr(x)[:300]])
    time.sleep(0.4)
json.dump(rep, open('lc-report.json', 'w'), indent=1, ensure_ascii=False)
summary = {k: (len(v) if isinstance(v, list) else v) for k, v in rep.items()}
print(json.dumps(summary)); print('updated', rep['updated']); print('errors', rep['errors'])
with open(__import__('os').environ.get('GITHUB_STEP_SUMMARY', '/dev/null'), 'a') as f:
    f.write('## Luggage covers\n\n' + '\n'.join(f'- {k}: {v}' for k, v in summary.items()) + '\n')
if rep['errors']: sys.exit(1)
