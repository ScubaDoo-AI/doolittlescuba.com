"""Eric's own fit note on the men's rash guards, long and short sleeve (Eric, 29 Dec 2026: "good information on my shop and website
as owner/operator insights", then "Short sleeve as well").

Puts one paragraph, class ds-owner-fit, before "<p>Printed to order.</p>" on the 56 Signature Series men's rash guards
(28 long sleeve, 28 short sleeve). Nothing else in a description changes. Other cuts are left alone: the note is what Eric wears. Safe to run again.
The same words are on /rash-guards/ (tools/rashguards_page.py).
Modes: dry (report only) | apply | undo (takes the paragraph out). Writes fit-note-report.json with the text before and after.
"""
import json, re, sys, time
sys.path.insert(0, 'tools')
from store_seo_audit import gql

NOTE = ('<p class="ds-owner-fit"><strong>How Eric wears his (owner and operator):</strong> “These fit just as they look in the pictures. '
        'I normally wear an XL for a good fit that isn’t snug, and I have a 17½″ neck. As a rash guard, the XL works great and fits '
        'under my wetsuit. For the beach or a day on the boat, I go up to a 2XL for a more natural fit. I don’t like feeling like '
        'I’m hulking out of my shirt.”</p>')
OLD = re.compile(r'<p class="ds-owner-fit">.*?</p>', re.S)
END = '<p>Printed to order.</p>'
Q = ('query($a:String){ products(first:100, after:$a, query:"product_type:\'Rash guard\'"){ '
     'nodes{ id title tags descriptionHtml } pageInfo{ hasNextPage endCursor } } }')
M = 'mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ descriptionHtml } userErrors{ field message } } }'


def change(h, mode):
    """The new description, or None where the place for the note is not found."""
    h = OLD.sub('', h)
    if mode == 'undo': return h
    return h.replace(END, NOTE + END) if h.count(END) == 1 else None


def main(mode):
    items, a = [], None
    while True:
        d = gql(Q, {'a': a})['products']; items += d['nodes']
        if not d['pageInfo']['hasNextPage']: break
        a = d['pageInfo']['endCursor']
    items = [p for p in items if 'series:rg-sig' in p['tags'] and {'style:mls', 'style:mss'} & set(p['tags'])]
    rep = dict(mode=mode, total=len(items), changed=[], same=[], problems=[])
    for p in items:
        h = p['descriptionHtml'] or ''; new = change(h, mode)
        if new is None: rep['problems'].append([p['title'], 'no single "Printed to order." line']); continue
        if new == h: rep['same'].append(p['title']); continue
        row = dict(id=p['id'], title=p['title'], before=h, after=new)
        if mode != 'dry':
            err = 'not sent'
            for attempt in range(4):
                try:
                    r = gql(M, {'p': {'id': p['id'], 'descriptionHtml': new}})['productUpdate']
                    err = r['userErrors'] or None
                    if not err and ('ds-owner-fit' in r['product']['descriptionHtml']) != (mode == 'apply'): err = 'saved text is not what was sent'
                    break
                except BaseException as x:
                    err = repr(x)[:300]; time.sleep(5 + attempt * 5)
            if err: rep['problems'].append([p['title'], err]); continue
        rep['changed'].append(row)
    json.dump(rep, open('fit-note-report.json', 'w'), indent=1, ensure_ascii=False)
    print(f"{mode}: {rep['total']} men's rash guards, {'would change' if mode == 'dry' else 'changed'} {len(rep['changed'])}, "
          f"already right {len(rep['same'])}, problems {len(rep['problems'])}")
    for x in rep['problems']: print('  check:', *x)
    if rep['problems'] or rep['total'] != 56: sys.exit(1)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'dry')
