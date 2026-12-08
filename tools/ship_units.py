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
  python tools/ship_units.py check   # report only; lists every profile whose live rates differ from the plan ('drift')
  python tools/ship_units.py auto    # daily: rewrite only the profiles that drifted (a Printful sync can reset a rate)
Report: ship-units-report.json
"""
import json, sys, time, datetime
sys.path.insert(0, __import__('os').path.dirname(__file__))
from store_seo_audit import gql

# Printful's US holiday surcharge, $0.40 per order, 15 Oct 2026 - 17 Jan 2027 (Eric, 5 Dec: "Pass on the holiday charge").
# Added to every band while it runs; run the workflow (apply) again on or after 18 Jan to take it off.
SURCHARGE_END = datetime.date(2027, 1, 17)
def surcharge():
    return 0.40 if datetime.datetime.now(datetime.timezone.utc).date() <= SURCHARGE_END else 0.0

# profile id → (label, base for 1 item, extra per additional item). Tees + jackets: tools/ship_apparel.py (one profile).
PROFILES = {
    'gid://shopify/DeliveryProfile/109185663162': ('Custom tees', 4.95, 2.20),
    'gid://shopify/DeliveryProfile/109743898810': ('Custom swim shirts', 4.69, 2.00),   # made 8 Dec 2026, Shop location, same rates as FRG42
    'gid://shopify/DeliveryProfile/109135036602': ('Printful caps FRG1096', 4.69, 2.00),
    'gid://shopify/DeliveryProfile/109146308794': ('Printful hats FRG96', 4.69, 2.00),
    'gid://shopify/DeliveryProfile/109169574074': ('Printful rash guards / beanie FRG42', 4.69, 2.00),
    'gid://shopify/DeliveryProfile/109359431866': ('Printful hand towels FRG52', 5.69, 2.00),
    'gid://shopify/DeliveryProfile/109433258170': ('Printful beach towels FRG43', 8.29, 2.50),
    'gid://shopify/DeliveryProfile/109647364282': ('Printful board shorts FRG27', 8.29, 2.20),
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
        methodDefinitions(first:100){ nodes{ id name active rateProvider{ ... on DeliveryRateDefinition{ price{ amount currencyCode } } }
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
    sc = surcharge(); print('holiday surcharge', sc)
    for pid, (label, base, extra) in PROFILES.items():
        p, items = profile(pid)
        r = {'profile': label, 'id': pid, 'products': len(items), 'variants': 0, 'weights_set': 0, 'zones': []}
        # 1. weights: 1 lb per variant (only the ones not already 1 lb)
        for it in items:
            todo = [v['id'] for v in it['variants']['nodes']
                    if not (v['inventoryItem']['measurement']['weight'] or {}).get('value') == 1]
            r['variants'] += len(it['variants']['nodes'])
            if todo and mode in ('apply', 'auto'):
                d = retry(gql, '''mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){ productVariantsBulkUpdate(productId:$p, variants:$v){
                    userErrors{ field message } } }''', {'p': it['product']['id'],
                    'v': [{'id': x, 'inventoryItem': {'measurement': {'weight': {'unit': 'POUNDS', 'value': 1}}}} for x in todo]})
                errs = d['productVariantsBulkUpdate']['userErrors']
                if errs: r.setdefault('errors', []).append({'product': it['product']['title'], 'errors': errs}); continue
            r['weights_set'] += len(todo)
            if todo: r.setdefault('weights_products', []).append(f"{it['product']['title']} ({len(todo)})")
        # 2. US standard rate → item bands
        for g in p['profileLocationGroups']:
            for z in g['locationGroupZones']['nodes']:
                if [c['code']['countryCode'] for c in z['zone']['countries']] != ['US']: continue
                ms = z['methodDefinitions']['nodes']
                std = [m for m in ms if m['name'] in STANDARD]   # flat or banded: rebuilt every run (surcharge on/off)
                if not std:
                    r['zones'].append({'zone': z['zone']['name'], 'skipped': 'no standard rate'}); continue
                m = std[0]
                plan = bands(base + sc, extra)
                r['zones'].append({'zone': z['zone']['name'], 'method': m['name'], 'base': base, 'surcharge': sc, 'extra': extra,
                                   'replace': len(std), 'prices': [x[0] for x in plan]})
                live = sorted(f"{float(x['rateProvider']['price']['amount']):.2f}" for x in std if (x.get('rateProvider') or {}).get('price'))
                want = sorted(x[0] for x in plan)
                if live != want:
                    r.setdefault('drift', []).append({'zone': z['zone']['name'], 'live': sorted(live, key=float), 'want': sorted(want, key=float)})
                if mode == 'auto' and live == want: continue
                if mode not in ('apply', 'auto'): continue
                d = retry(gql, '''mutation($id:ID!,$p:DeliveryProfileInput!){ deliveryProfileUpdate(id:$id, profile:$p){ userErrors{ field message } } }''',
                          {'id': pid, 'p': {'methodDefinitionsToDelete': [x['id'] for x in std], 'locationGroupsToUpdate': [{'id': g['locationGroup']['id'],
                           'zonesToUpdate': [{'id': z['zone']['id'], 'methodDefinitionsToCreate': [
                               {'name': m['name'], 'active': True, 'rateDefinition': {'price': {'amount': pr, 'currencyCode': 'USD'}},
                                'weightConditionsToCreate': c} for pr, c in plan]}]}]}})
                errs = d['deliveryProfileUpdate']['userErrors']
                if errs: r.setdefault('errors', []).append({'zone': z['zone']['name'], 'errors': errs})
        print(json.dumps({k: v for k, v in r.items() if k != 'zones'}), [(x.get('zone'), x.get('prices', x.get('skipped'))[:3]) for x in r['zones']])
        if r['weights_set']: r.setdefault('drift', []).append({'weights_not_1lb': r['weights_set'], 'products': len(r.get('weights_products', [])), 'first': r.get('weights_products', [])[:8]})
        report.append(r)
    json.dump(report, open('ship-units-report.json', 'w'), indent=1)
    bad = [x for x in report if x.get('errors')]
    print('mode', mode, '| profiles', len(report), '| with errors', len(bad), '| drifted', len([x for x in report if x.get('drift')]))
    if bad: sys.exit(1)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'dry')
