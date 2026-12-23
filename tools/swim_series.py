#!/usr/bin/env python3
"""Series names on the live swim listings (Eric, 23 Dec 2026): the 41 his-and-hers sets are "A Tale Of", the 12 pattern sets
"Freedom Of". Changes only the words that name the set, in the description and the search description; titles, handles, tags,
prices and photos stay.

  tools/swim_series.py dry|apply OUT      OUT/before.json keeps every old text, so a run can be undone. Safe to run again."""
import json, os, re, sys, html
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from store_seo_audit import gql

LIST = '''query($q: String!, $c: String) { products(first: 50, query: $q, after: $c) { pageInfo { hasNextPage endCursor }
  nodes { id handle status tags descriptionHtml seo { title description } } } }'''
SET = 'mutation($p: ProductUpdateInput!) { productUpdate(product: $p) { product { id } userErrors { field message } } }'
KEYHOLE = ('<p>Part of the Freedom of Secrets set. His is Skeleton Key: <a href="/products/skeleton-key-swim-trunks">swim trunks</a> and '
           '<a href="/products/skeleton-key-board-shorts">board shorts</a>.</p>')


def tale(pair):
    """'Plunder & Pearl' -> 'A Tale of Plunder & Pearl'; a leading The, or one after the &, goes lower case."""
    return 'A Tale of ' + re.sub(r'(^|& )The ', r'\1the ', pair)


def words(text, pair, esc):
    """Every phrase the listings use for the set. Returns the new text and what is left of the old name on its own."""
    q = (lambda s: html.escape(s, quote=False)) if esc else (lambda s: s)
    p, t = q(pair), q(tale(pair))
    for a, b in ((f'Part of the {p} his-and-hers swim pair', f'Part of {t}, a his-and-hers swim pair'),
                 (f'Part of the {p.removeprefix("The ")} his-and-hers swim pair', f'Part of {t}, a his-and-hers swim pair'),   # set 22
                 (f'More of the {p} pair for her', f'More of {t} for her'),
                 (f'to go with the {p} pair', f'to go with {t}')):
        text = text.replace(a, b)
    return text, [m.group(0) for m in re.finditer(r'.{0,40}' + re.escape(p) + r'.{0,25}', text.replace(t, ''))]


def plan(p, pairs):
    n = next((x[4:] for x in p['tags'] if re.fullmatch(r'set:\d\d', x)), None)
    d, s = p['descriptionHtml'], p['seo']['description'] or ''
    if n:
        nd, r1 = words(d, pairs[n], True); ns, r2 = words(s, pairs[n], False)
        return nd, ns, r1 + r2
    nd = d
    if 'pattern:09' in p['tags'] and 'Freedom of Secrets' not in d:
        parts = d.split('</p>', 2); nd = parts[0] + '</p>' + parts[1] + '</p>' + KEYHOLE + parts[2]
    return nd, s, []


def main():
    mode, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    pairs = {s['n']: s['pair'] for s in json.load(open(f'{HERE}/swim.json', encoding='utf-8'))}
    P = {}
    for q in ("tag:'series:swim-pairs'", "tag:'series:swim-kk' AND tag:'his-and-hers'", "tag:'pattern:09'"):
        c = None
        while True:
            r = gql(LIST, {'q': q + ' AND status:active', 'c': c})['products']; P.update({p['id']: p for p in r['nodes']}); c = r['pageInfo']['endCursor']
            if not r['pageInfo']['hasNextPage']: break
    todo, left, same = [], [], []
    for p in P.values():
        nd, ns, rest = plan(p, pairs); left += [(p['handle'], x) for x in rest]
        if (nd, ns) == (p['descriptionHtml'], p['seo']['description'] or ''): same.append(p['handle'])
        else: todo.append((p, nd, ns))
    json.dump([{k: p[k] for k in ('id', 'handle', 'descriptionHtml', 'seo')} for p, _, _ in todo], open(f'{out}/before.json', 'w'), indent=1)
    for h, x in left: print('LEFT', h, '|', x)
    print('unchanged:', *same)
    print(json.dumps({'listings': len(P), 'to change': len(todo), 'unchanged': len(same), 'old name left': len(left)}))
    if mode != 'apply': return
    if left: sys.exit('old names left, nothing changed')

    def do(x):
        p, nd, ns = x; i = {'id': p['id'], 'descriptionHtml': nd}
        if ns != (p['seo']['description'] or ''): i['seo'] = {'title': p['seo']['title'], 'description': ns}
        e = gql(SET, {'p': i})['productUpdate']['userErrors']; return (p['handle'], e) if e else None
    with ThreadPoolExecutor(4) as ex: bad = [b for b in ex.map(do, todo) if b]
    print('changed', len(todo) - len(bad), 'errors', bad)
    if bad: sys.exit(1)


if __name__ == '__main__': main()
