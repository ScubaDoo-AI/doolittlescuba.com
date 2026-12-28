"""Launch holds (Eric, 9 Dec 2026): lines whose sample hasn't passed open as "Coming soon", not for sale.

A held product carries the tag `hold:coming-soon`. That one tag drives every guard:
  shop theme       buy buttons, Shop Pay buttons and quick add show "Coming soon" instead (live theme blocks)
  site cart        tools/catalog_map.py marks its variants unavailable, so the site card keeps "Coming soon"
  fraud gate       a paid order holding one is put on hold for review instead of going to the supplier

Groups (active products only):
  swim       His & Hers swim (product type CUT-SEW)                 samples due 15-23 Dec
  woven      woven blankets, pillows and sets                         Breton and Diver Down sets to judge
  (towels, kids rash guards and the 12 beach towels were held, then passed by Eric at 11:45: see PASSED)
  stickers   achievement stickers                                     Eric 9 Dec: "on hold stickers"

  python tools/launch_hold.py dry|apply [group ...]        add the tag (all groups by default)
  python tools/launch_hold.py release <group|handle> [...] take the tag off once a sample passes, and put the item on every sales channel
Writes launch-hold-report.json.
"""
import json, sys, time
sys.path.insert(0, 'tools')
from store_seo_audit import gql
from channels import publish

TAG = 'hold:coming-soon'
GROUPS = {
    'swim': ("product_type:'CUT-SEW'", lambda p: True),
    'woven': ("product_type:'Woven Blanket' OR product_type:'Woven Pillow' OR product_type:'Woven Set'", lambda p: True),
    'stickers': ("product_type:Sticker", lambda p: 'sticker-pack' in p['tags']),   # packs only: the achievement stickers sell (Eric 11:54)
}
PASSED = {   # held at first, passed by Eric 9 Dec 11:45 ("these pass: hand towels and kids rash guards")
    'towels': ("product_type:'Hand Towel'", lambda p: 'house-colors' in p['tags'] or 'water-hazard-set-2' in p['tags']),
    'kids': ("product_type:'Rash guard'", lambda p: '· Kids' in p['title'] or '· Youth' in p['title']),
    'beach': ("product_type:SUBLIMATION tag:beach-towel", lambda p: p['handle'] != 'hyper-maze-beach-towel'),   # 11:48 "these 12 all pass"
}
Q = 'query($q:String!,$a:String){ products(first:100, after:$a, query:$q){ nodes{ id handle title tags } pageInfo{ hasNextPage endCursor } } }'
M_ADD = 'mutation($id:ID!,$t:[String!]!){ tagsAdd(id:$id, tags:$t){ userErrors{ message } } }'
M_DEL = 'mutation($id:ID!,$t:[String!]!){ tagsRemove(id:$id, tags:$t){ userErrors{ message } } }'


def find(q):
    out, a = [], None
    while True:
        d = gql(Q, {'q': q, 'a': a})['products']; out += d['nodes']
        if not d['pageInfo']['hasNextPage']: return out
        a = d['pageInfo']['endCursor']


def write(m, pid):
    for attempt in range(4):
        try:
            e = gql(m, {'id': pid, 't': [TAG]})
            e = next(iter(e.values()))['userErrors']
            return '; '.join(x['message'] for x in e) or None
        except BaseException as x:
            err = repr(x)[:300]; time.sleep(5 + attempt * 5)
    return err


mode = sys.argv[1] if len(sys.argv) > 1 else 'dry'
args = sys.argv[2:]
rep = dict(mode=mode, groups={}, errors=[])
if mode == 'release':
    hs = []
    for h in args:   # a group name releases the whole group; anything else is a product handle
        if h in GROUPS or h in PASSED: hs += [p['handle'] for p in find(f'status:active tag:\'{TAG}\' ({(GROUPS.get(h) or PASSED[h])[0]})') if (GROUPS.get(h) or PASSED[h])[1](p)]
        else: hs.append(h)
    for h in hs:
        ps = find(f'handle:{h}')
        p = next((x for x in ps if x['handle'] == h), None)
        if not p: rep['errors'].append([h, 'not found']); continue
        e = write(M_DEL, p['id']) if TAG in p['tags'] else None
        rep['groups'].setdefault('released', []).append(h)
        if e: rep['errors'].append([h, e]); continue
        added, e = publish(p['id'])
        if added: rep.setdefault('channels', {})[h] = added
        if e: rep['errors'].append([h, e])
else:
    for g in (args or GROUPS):
        q, keep = GROUPS[g]
        ps = [p for p in find(f'status:active ({q})') if keep(p)]
        new = [p for p in ps if TAG not in p['tags']]
        rep['groups'][g] = dict(total=len(ps), new=len(new), already=len(ps) - len(new))
        if mode == 'apply':
            for p in new:
                e = write(M_ADD, p['id'])
                if e: rep['errors'].append([p['handle'], e])
total = sum(v['total'] for v in rep['groups'].values() if isinstance(v, dict))
held = gql(f'{{ productsCount(query:"status:active tag:\'{TAG}\'"){{ count }} }}')['productsCount']['count']
rep['held_now'] = held
json.dump(rep, open('launch-hold-report.json', 'w'), indent=1)
for g, v in rep['groups'].items(): print(f'{g:>9}: {v}')
print(f'{mode}: {total} in the groups; {held} active products carry {TAG} now; errors {len(rep["errors"])}')
for e in rep['errors']: print('  error:', e)
