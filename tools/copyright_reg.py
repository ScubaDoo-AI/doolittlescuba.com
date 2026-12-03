#!/usr/bin/env python3
"""Copyright registration lines (Eric, 3 Dec 2026: "Add copyright registered, VAu to suggested locations").

US Copyright Office, Group of Unpublished Works, effective 13 Oct 2026 (see project doc site/COPYRIGHT-REGISTRATIONS-2026.md):
  VAu 1-608-122  Bali, Blue Water Park, Black Bart, Blue Grotto, Bridge Span 14, Dive Land Park, Hovercraft (LLCAT),
                 Rainbow River, The Thistlegorm, Thurmond Dam
  VAu 1-608-121  Shark and Signature Logo, Dampier Strait, Rainbow Reef, Somosomo Strait, Vuna Reef

  tools/copyright_reg.py site           signature/index.html + the 14 covered sites/<slug>/ pages (local files)
  tools/copyright_reg.py shop dry|apply  appends one line to every Shopify product tagged site:<slug> of a covered site
Idempotent: anything already holding "VAu 1-608" is left alone. Report: copyright-report.json (shop mode).
"""
import json, os, re, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = {'1-608-122': ['bali', 'blue-water-park', 'black-bart', 'blue-grotto', 'bridge-span-14', 'dive-land-park', 'navy-llcat',
                     'rainbow-river', 'thistlegorm', 'the-thistlegorm', 'thurmond-dam'],
       '1-608-121': ['dampier-strait', 'rainbow-reef', 'somosomo-strait', 'vuna-reef']}
SITE_REG = {s: r for r, ss in REG.items() for s in ss}
MARK = 'VAu 1-608'


def line(reg):
    return f'Artwork registered with the U.S. Copyright Office, VAu {reg}.'


def site():
    n = 0
    for slug, reg in SITE_REG.items():
        p = os.path.join(ROOT, 'sites', slug, 'index.html')
        if not os.path.exists(p): continue
        s = open(p, encoding='utf-8').read()
        if MARK in s: continue
        s2 = s.replace('<p>Artwork &copy; 2026 Doolittle Scuba L.L.C. All rights reserved.</p>',
                       f'<p>Artwork &copy; 2026 Doolittle Scuba L.L.C. All rights reserved. {line(reg)}</p>', 1)
        if s2 != s: open(p, 'w', encoding='utf-8').write(s2); n += 1; print('site', slug, reg)
        else: print('NO FOOTER LINE', slug)
    p = os.path.join(ROOT, 'signature', 'index.html'); s = open(p, encoding='utf-8').read()
    if MARK not in s:
        note = ('All fourteen plates are registered with the U.S. Copyright Office: VAu 1-608-122 (Bali, Blue Water Park, Black Bart, '
                'Blue Grotto, Bridge Span 14, Dive Land Park, Navy LLCAT, Rainbow River, The Thistlegorm, Thurmond Dam) and '
                'VAu 1-608-121 (Dampier Strait, Rainbow Reef, Somosomo Strait, Vuna Reef).')
        s2 = s.replace('Copying, printing or reuse of any design without written permission is prohibited.',
                       'Copying, printing or reuse of any design without written permission is prohibited. ' + note, 1)
        s2 = s2.replace('<p>Designs &copy; 2026 Doolittle Scuba L.L.C. All rights reserved.</p>',
                        '<p>Designs &copy; 2026 Doolittle Scuba L.L.C. All rights reserved. Registered: VAu 1-608-122, VAu 1-608-121.</p>', 1)
        if s2 != s: open(p, 'w', encoding='utf-8').write(s2); n += 1; print('signature page')
    print(n, 'page(s) updated')


def shop(mode):
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    from store_seo_audit import gql
    Q = ('query($q:String!,$a:String){ products(first:100, after:$a, query:$q){ pageInfo{ hasNextPage endCursor } '
         'nodes{ id title status tags descriptionHtml } } }')
    M = 'mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id } userErrors{ field message } } }'
    rep = dict(mode=mode, updated=[], already=[], errors=[], per_site={})
    for slug, reg in SITE_REG.items():
        a, got = None, []
        while True:
            d = gql(Q, {'q': f'tag:"site:{slug}"', 'a': a})['products']
            got += [p for p in d['nodes'] if f'site:{slug}' in p['tags']]
            if not d['pageInfo']['hasNextPage']: break
            a = d['pageInfo']['endCursor']
        rep['per_site'][slug] = len(got)
        for p in got:
            h = p['descriptionHtml'] or ''
            if MARK in h: rep['already'].append(p['title']); continue
            new = h.rstrip() + f'\n<p class="ds-reg"><small>{line(reg)}</small></p>'
            if mode != 'apply': rep['updated'].append(p['title']); continue
            err = None
            for attempt in range(4):
                try:
                    r = gql(M, {'p': {'id': p['id'], 'descriptionHtml': new}})['productUpdate']
                    err = r.get('userErrors') or None; break
                except BaseException as x:
                    err = repr(x)[:300]; time.sleep(5 + attempt * 5)
            (rep['errors'] if err else rep['updated']).append(p['title'] if not err else [p['title'], err])
            time.sleep(0.25)
    json.dump(rep, open('copyright-report.json', 'w'), indent=1, ensure_ascii=False)
    summary = {k: (len(v) if isinstance(v, list) else v) for k, v in rep.items()}
    print(json.dumps(summary))
    with open(os.environ.get('GITHUB_STEP_SUMMARY', '/dev/null'), 'a') as f:
        f.write('## Copyright lines\n\n```\n' + json.dumps(summary, indent=1) + '\n```\n')
    if rep['errors']: sys.exit(1)


if __name__ == '__main__':
    if sys.argv[1:2] == ['site']: site()
    elif sys.argv[1:2] == ['shop']: shop(sys.argv[2] if len(sys.argv) > 2 else 'dry')
    else: sys.exit(__doc__)
