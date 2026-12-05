"""US shipping that grows with the number of items, as Printful bills it (Eric, 4 Dec 2026: "Fix undercharging").

Printful charges a first item plus a smaller amount for each additional item (printful.com/shipping, US standard):
tees $4.95 + $2.20, hoodies/jackets $8.79 + $2.50, hats/beanies/visors $4.69 + $2.00, all-over-print shirts
(rash guards) $4.69 + $2.00, hand towels + $2.00, beach towels $8.29 + $2.50, board shorts + $2.20.
Shopify's Printful profiles charged one flat rate per order, so 3 tees paid $4.95 while Printful billed ~$9.35.

How: Shopify flat rates can't count items, but they can read the cart weight per profile. So every variant in the
profiles below gets a shipping weight of 1 lb (= one item), and the profile's US standard rate is replaced by
weight bands: 1 item = the current base, each further item + the extra above, 12 or more = 12-item price.
The first band starts at 0 lb, so a variant whose weight is ever reset to 0 by a sync still gets the base rate
(no checkout ever loses its rate). Express rates, other countries, stickers, custom caps (already weight-banded),
the General profile and Gooten are not touched. Hats ship separately at Printful too, so tee + cap = both bases,
which is what Shopify already adds up.

  python tools/ship_units.py dry     # report only
  python tools/ship_units.py apply   # write weights, then rates
Report: ship-units-report.json
"""
import json, sys, time
sys.path.insert(0, __import__('os').path.dirname(__file__))
from store_seo_audit import gql

# profile id → (label, extra per additional item, US method names to replace)
PROFILES = {
    'gid://shopify/DeliveryProfile/109169672378': ('Printful tees FRG1', 2.20),
    'gid://shopify/DeliveryProfile/108926140602': ('Printful tees FRG1001', 2.20),
    'gid://shopify/DeliveryProfile/109185663162': ('Custom tees', 2.20),
    'gid://shopify/DeliveryProfile/109135036602': ('Printful caps FRG1096', 2.00),
    'gid://shopify/DeliveryProfile/109146308794': ('Printful hats FRG96', 2.00),
    'gid://shopify/DeliveryProfile/109169574074': ('Printful rash guards / beanie FRG42', 2.00),
    'gid://shopify/DeliveryProfile/109175439546': ('Printful jackets FRG2', 2.50),
    'gid://shopify/DeliveryProfile/109175472314': ('Printful jackets FRG1002', 2.50),
    'gid://shopify/DeliveryProfile/109359431866': ('Printful hand towels FRG52', 2.00),
    'gid://shopify/DeliveryProfile/109433258170': ('Printful beach towels FRG43', 2.50),
    'gid://shopify/DeliveryProfile/109647364282': ('Printful board shorts FRG27', 2.20),
}
STANDARD = ('US Flat Rate', 'Standard (USPS Ground Advantage)')
MAX = 12


def retry(f, *a):
    for i in range(4):
        try: return f(*a)
        except BaseException as e:
            if i == 3: raise
            print('  retry', e); time.sleep(3 * (i + 1))


def profile(pid):
    q = '''query($id:ID!,$a:String){ deliveryProfile(id:$id){ name
      profileLocationGroups{ locationGroup{ id } locationGroupZones(first:20){ nodes{ zone{ id name countries{ code{ countryCode } } }
        methodDefinitions(first:30){ nodes{ id name active rateProvider{ ... on DeliveryRateDefinition{ price{ amount currencyCode } } }
          methodConditions{ field } } } } } }
      profileItems(first:50, after:$a){ pageInfo{ hasNextPage endCursor } nodes{ product{ id title }
        variants(first:100){ nodes{ id inventoryItem{ measurement{ weight{ value unit } } } } } } } } }'''
    items, a, p = [], None, None
    while True:
        d = retry(gql, q, {'id': pid, 'a': a})['deliveryProfile']; p = p or d
        items += d['profileItems']['nodes']
        if not d['profileItems']['pageInfo']['hasNextPage']: break
        a = d['profileItems']['pageInfo']['endCursor']
    return p, items


def bands(base, extra):
    out = []
    for n in range(1, MAX + 1):
        price = round(base + extra * (n - 1) + 1e-9, 2)
        c = [{'operator': 'GREATER_THAN_OR_EQUAL_TO', 'criteria': {'unit': 'POUNDS', 'value': 0.0 if n == 1 else n - 0.5}}]
        if n < MAX: c.append({'operator': 'LESS_THAN_OR_EQUAL_TO', 'criteria': {'unit': 'POUNDS', 'value': n + 0.49}})
        out.append((f'{price:.2f}', c))
    return out


def main(mode):
    report = []
    for pid, (label, extra) in PROFILES.items():
        p, items = profile(pid)
        r = {'profile': label, 'id': pid, 'products': len(items), 'variants': 0, 'weights_set': 0, 'zones': []}
        # 1. weights: 1 lb per variant (only the ones not already 1 lb)
        for it in items:
            todo = [v['id'] for v in it['variants']['nodes']
                    if not (v['inventoryItem']['measurement']['weight'] or {}).get('value') == 1]
            r['variants'] += len(it['variants']['nodes'])
            if todo and mode == 'apply':
                d = retry(gql, '''mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){ productVariantsBulkUpdate(productId:$p, variants:$v){
                    userErrors{ field message } } }''', {'p': it['product']['id'],
                    'v': [{'id': x, 'inventoryItem': {'measurement': {'weight': {'unit': 'POUNDS', 'value': 1}}}} for x in todo]})
                errs = d['productVariantsBulkUpdate']['userErrors']
                if errs: r.setdefault('errors', []).append({'product': it['product']['title'], 'errors': errs}); continue
            r['weights_set'] += len(todo)
        # 2. US standard rate → item bands
        for g in p['profileLocationGroups']:
            for z in g['locationGroupZones']['nodes']:
                if [c['code']['countryCode'] for c in z['zone']['countries']] != ['US']: continue
                ms = z['methodDefinitions']['nodes']
                old = [m for m in ms if m['name'] in STANDARD and not m['methodConditions'] and m.get('rateProvider', {}).get('price')]
                banded = [m for m in ms if m['name'] in STANDARD and m['methodConditions']]
                if banded and not old:
                    r['zones'].append({'zone': z['zone']['name'], 'skipped': 'already banded'}); continue
                if len(old) != 1:
                    r['zones'].append({'zone': z['zone']['name'], 'skipped': f'{len(old)} flat standard rates'}); continue
                m = old[0]; base = float(m['rateProvider']['price']['amount'])
                plan = bands(base, extra)
                r['zones'].append({'zone': z['zone']['name'], 'method': m['name'], 'base': base, 'extra': extra,
                                   'prices': [x[0] for x in plan]})
                if mode != 'apply': continue
                d = retry(gql, '''mutation($id:ID!,$p:DeliveryProfileInput!){ deliveryProfileUpdate(id:$id, profile:$p){ userErrors{ field message } } }''',
                          {'id': pid, 'p': {'methodDefinitionsToDelete': [m['id']], 'locationGroupsToUpdate': [{'id': g['locationGroup']['id'],
                           'zonesToUpdate': [{'id': z['zone']['id'], 'methodDefinitionsToCreate': [
                               {'name': m['name'], 'active': True, 'rateDefinition': {'price': {'amount': pr, 'currencyCode': 'USD'}},
                                'weightConditionsToCreate': c} for pr, c in plan]}]}]}})
                errs = d['deliveryProfileUpdate']['userErrors']
                if errs: r.setdefault('errors', []).append({'zone': z['zone']['name'], 'errors': errs})
        print(json.dumps({k: v for k, v in r.items() if k != 'zones'}), [(x.get('zone'), x.get('prices', x.get('skipped'))[:3]) for x in r['zones']])
        report.append(r)
    json.dump(report, open('ship-units-report.json', 'w'), indent=1)
    bad = [x for x in report if x.get('errors')]
    print('mode', mode, '| profiles', len(report), '| with errors', len(bad))
    if bad: sys.exit(1)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'dry')
