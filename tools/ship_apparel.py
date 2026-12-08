"""Tees and jackets ship together, as Printful bills them; no Express (Eric, 5 Dec 2026).

1. Printful packs apparel into one parcel and bills the highest first-item rate plus each other item's
   additional rate (printful.com/shipping): tee + jacket = $8.79 + $2.20, not $4.95 + $8.79. Shopify adds one
   rate per shipping profile, so tees and jackets must share a profile and the rate must know how many of each.
   - All tee variants (FRG1001) and jacket variants (FRG2, FRG1002) move into the FRG1 tee profile.
   - Shipping weight encodes the mix: a tee weighs 1 lb, a jacket 16 lb, so the cart weight = tees + 16 x jackets.
   - FRG1's US standard rate becomes one band per mix (0-15 tees x 0-3 jackets), priced Printful's way:
     no jacket: $4.95 + $2.20 per extra tee; with jackets: $8.79 + $2.50 per extra jacket + $2.20 per tee.
     4+ jackets or 16+ tees falls in a last open band at the 4-jacket price. The first band starts at 0 lb,
     so a variant whose weight is reset to 0 still gets a rate.
   - FRG2 and FRG1002 (now empty) go back to a single flat $8.79, so a jacket that a Printful sync ever moves
     back there is charged one jacket, not 16 "items".
2. Every Express rate in a US zone, in every profile, is deleted (Eric: "remove express shipping").

  python tools/ship_apparel.py dry | apply | check | auto      → ship-apparel-report.json
  check = report only, with rep['drift']; auto = daily, rewrite only what drifted (see tools/ship_units.py)
"""
import json, sys, time, os
sys.path.insert(0, os.path.dirname(__file__))
from store_seo_audit import gql
from ship_units import surcharge   # $0.40 holiday surcharge until 17 Jan 2027

TEES = 'gid://shopify/DeliveryProfile/109169672378'                 # FRG1, the merged profile
MOVE_TEES = ['gid://shopify/DeliveryProfile/108926140602']          # FRG1001
JACKETS = ['gid://shopify/DeliveryProfile/109175439546', 'gid://shopify/DeliveryProfile/109175472314']  # FRG2, FRG1002
TEE, JKT = 4.95, 8.79
TEE_X, JKT_X = 2.20, 2.50
W_TEE, W_JKT = 1, 16
MAX_T, MAX_J = 15, 3
STANDARD = ('US Flat Rate', 'Standard (USPS Ground Advantage)')


def retry(f, *a):
    for i in range(4):
        try: return f(*a)
        except BaseException as e:
            if i == 3: raise
            print('  retry', e); time.sleep(3 * (i + 1))


def profiles():
    q = '''query($a:String){ deliveryProfiles(first:50, after:$a){ pageInfo{ hasNextPage endCursor } nodes{ id name } } }'''
    out, a = [], None
    while True:
        d = retry(gql, q, {'a': a})['deliveryProfiles']; out += d['nodes']
        if not d['pageInfo']['hasNextPage']: return out
        a = d['pageInfo']['endCursor']


def profile(pid, items=True):
    q = '''query($id:ID!,$a:String){ deliveryProfile(id:$id){ name
      profileLocationGroups{ locationGroup{ id } locationGroupZones(first:20){ nodes{ zone{ id name countries{ code{ countryCode } } }
        methodDefinitions(first:100){ nodes{ id name rateProvider{ ... on DeliveryRateDefinition{ price{ amount } } } } } } } }
      profileItems(first:50, after:$a){ pageInfo{ hasNextPage endCursor } nodes{ product{ id title }
        variants(first:100){ nodes{ id inventoryItem{ measurement{ weight{ value } } } } } } } } }'''
    its, a, p = [], None, None
    while True:
        d = retry(gql, q, {'id': pid, 'a': a})['deliveryProfile']
        if d is None: return {'name': pid + ' (gone)', 'profileLocationGroups': []}, []   # an emptied profile Printful or Shopify removed
        p = p or d
        its += d['profileItems']['nodes']
        if not items or not d['profileItems']['pageInfo']['hasNextPage']: break
        a = d['profileItems']['pageInfo']['endCursor']
    return p, its


def us_zones(p):
    for g in p['profileLocationGroups']:
        for z in g['locationGroupZones']['nodes']:
            if [c['code']['countryCode'] for c in z['zone']['countries']] == ['US']:
                yield g, z


SC = surcharge()


def price(t, j):
    v = SC + ((JKT + JKT_X * (j - 1) + TEE_X * t) if j else (TEE + TEE_X * (t - 1)))
    return f'{round(v + 1e-9, 2):.2f}'


def bands():
    out = []
    for j in range(MAX_J + 1):
        for t in range(MAX_T + 1):
            if not (t or j): continue
            w = t * W_TEE + j * W_JKT
            lo = 0.0 if (t, j) == (1, 0) else w - 0.5
            out.append((price(t, j), [{'operator': 'GREATER_THAN_OR_EQUAL_TO', 'criteria': {'unit': 'POUNDS', 'value': lo}},
                                      {'operator': 'LESS_THAN_OR_EQUAL_TO', 'criteria': {'unit': 'POUNDS', 'value': w + 0.49}}]))
    top = (MAX_J + 1) * W_JKT
    out.append((price(0, MAX_J + 1), [{'operator': 'GREATER_THAN_OR_EQUAL_TO', 'criteria': {'unit': 'POUNDS', 'value': top - 0.5}}]))
    return out


def set_weights(items, w, mode, rep):
    for it in items:
        todo = [v['id'] for v in it['variants']['nodes'] if (v['inventoryItem']['measurement']['weight'] or {}).get('value') != w]
        rep['weights'] = rep.get('weights', 0) + len(todo)
        if todo and mode in ('apply', 'auto'):
            e = retry(gql, '''mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){ productVariantsBulkUpdate(productId:$p, variants:$v){ userErrors{ message } } }''',
                      {'p': it['product']['id'], 'v': [{'id': x, 'inventoryItem': {'measurement': {'weight': {'unit': 'POUNDS', 'value': w}}}} for x in todo]})['productVariantsBulkUpdate']['userErrors']
            if e: rep.setdefault('errors', []).append({'product': it['product']['title'], 'e': e})


def update(pid, body, rep, what):
    e = retry(gql, '''mutation($id:ID!,$p:DeliveryProfileInput!){ deliveryProfileUpdate(id:$id, profile:$p){ userErrors{ field message } } }''',
              {'id': pid, 'p': body})['deliveryProfileUpdate']['userErrors']
    if e: rep.setdefault('errors', []).append({'step': what, 'e': e})


def main(mode):
    rep = {'mode': mode, 'surcharge': SC, 'drift': []}
    W = mode in ('apply', 'auto')
    live = lambda ms: sorted(f"{float(m['rateProvider']['price']['amount']):.2f}" for m in ms if (m.get('rateProvider') or {}).get('price'))
    # --- 1. merge tees + jackets into FRG1
    tee_items, jkt_items = [], []
    for pid in MOVE_TEES: tee_items += profile(pid)[1]
    for pid in JACKETS: jkt_items += profile(pid)[1]
    _, frg1_items = profile(TEES)
    move = [v['id'] for it in tee_items + jkt_items for v in it['variants']['nodes']]
    rep['move_variants'] = len(move)
    if move: rep['drift'].append({'variants_outside_FRG1': len(move)})
    if W:
        for i in range(0, len(move), 250):
            update(TEES, {'variantsToAssociate': move[i:i + 250]}, rep, f'move {i}')
    rep['jackets'] = {}; set_weights(jkt_items, W_JKT, mode, rep['jackets'])
    rep['tees'] = {}; set_weights(tee_items + frg1_items, W_TEE, mode, rep['tees'])
    for k in ('jackets', 'tees'):
        if rep[k].get('weights'): rep['drift'].append({k + '_weights_wrong': rep[k]['weights']})
    p, _ = profile(TEES, items=False)
    plan = bands(); rep['bands'] = len(plan)
    rep['sample'] = {'1 tee': price(1, 0), '3 tees': price(3, 0), '1 jacket': price(0, 1), 'tee + jacket': price(1, 1),
                     '2 tees + jacket': price(2, 1), '2 jackets': price(0, 2)}
    for g, z in us_zones(p):
        sm = [m for m in z['methodDefinitions']['nodes'] if m['name'] in STANDARD]; std = [m['id'] for m in sm]
        rep['frg1_replace'] = len(std)
        lv, want = live(sm), sorted(x[0] for x in plan); same = lv == want
        if not same: rep['drift'].append({'profile': 'FRG1 tees + jackets', 'bands_live': len(lv), 'bands_want': len(want),
                                         'wrong': sorted(set(lv) - set(want), key=float)[:20]})
        if (mode == 'apply' or (mode == 'auto' and not same)) and std:
            update(TEES, {'methodDefinitionsToDelete': std, 'locationGroupsToUpdate': [{'id': g['locationGroup']['id'], 'zonesToUpdate': [{'id': z['zone']['id'],
                   'methodDefinitionsToCreate': [{'name': 'US Flat Rate', 'active': True, 'rateDefinition': {'price': {'amount': pr, 'currencyCode': 'USD'}},
                                                  'weightConditionsToCreate': c} for pr, c in plan]}]}]}, rep, 'frg1 bands')
    for pid in JACKETS:
        p, _ = profile(pid, items=False)
        for g, z in us_zones(p):
            sm = [m for m in z['methodDefinitions']['nodes'] if m['name'] in STANDARD]; std = [m['id'] for m in sm]
            rep.setdefault('jacket_profiles_flat', []).append({'profile': p['name'], 'replace': len(std)})
            same = live(sm) == [f'{JKT + SC:.2f}']
            if not same: rep['drift'].append({'profile': p['name'], 'live': live(sm), 'want': [f'{JKT + SC:.2f}']})
            if (mode == 'apply' or (mode == 'auto' and not same)) and std:
                update(pid, {'methodDefinitionsToDelete': std, 'locationGroupsToUpdate': [{'id': g['locationGroup']['id'], 'zonesToUpdate': [{'id': z['zone']['id'],
                       'methodDefinitionsToCreate': [{'name': 'US Flat Rate', 'active': True, 'rateDefinition': {'price': {'amount': f'{JKT + SC:.2f}', 'currencyCode': 'USD'}}}]}]}]},
                       rep, 'jacket flat')
    # --- 2. no Express anywhere in the US
    rep['express'] = []
    for pr in profiles():
        p, _ = profile(pr['id'], items=False)
        for g, z in us_zones(p):
            ex = [m for m in z['methodDefinitions']['nodes'] if 'express' in m['name'].lower()]
            for m in ex: rep['express'].append({'profile': p['name'], 'zone': z['zone']['name'], 'name': m['name'],
                                                 'price': (m.get('rateProvider') or {}).get('price', {}).get('amount')})
            if ex: rep['drift'].append({'profile': p['name'], 'express': [m['name'] for m in ex]})
            if ex and W:
                update(pr['id'], {'methodDefinitionsToDelete': [m['id'] for m in ex]}, rep, f'express {p["name"]}')
    json.dump(rep, open('ship-apparel-report.json', 'w'), indent=1)
    print(json.dumps(rep, indent=1)[:6000])
    if rep.get('errors') or rep['jackets'].get('errors') or rep['tees'].get('errors'): sys.exit(1)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'dry')
