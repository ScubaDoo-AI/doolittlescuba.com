#!/usr/bin/env python3
"""Read-only system audit: dumps the Shopify catalog, orders, locations, shipping profiles, collections and the
Printful store into audit/ for review. Changes nothing anywhere.

  tools/system_audit.py            (Actions → "System audit"; needs SHOPIFY_CLIENT_ID/SECRET and PRINTFUL_TOKEN)

Output: audit/products.jsonl (bulk export: products, variants, inventory levels), audit/store.json (orders,
locations, fulfilment services, delivery profiles, collections, publications), audit/printful.json (sync products
and recent orders).
"""
import os, sys, json, time, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
from aquatic_order import shopify, printful, http

OUT = 'audit'
os.makedirs(OUT, exist_ok=True)

BULK = '''{ products { edges { node {
  id handle title status productType vendor tags createdAt updatedAt publishedAt onlineStoreUrl totalInventory tracksInventory
  mediaCount { count } featuredMedia { id }
  variants { edges { node {
    id sku title price compareAtPrice inventoryQuantity inventoryPolicy availableForSale
    inventoryItem { tracked unitCost { amount }
      inventoryLevels { edges { node { location { name } quantities(names: ["available"]) { quantity } } } } }
  } } }
} } } }'''


def bulk_products():
    r = shopify('mutation($q: String!) { bulkOperationRunQuery(query: $q) { bulkOperation { id status } userErrors { field message } } }',
                {'q': BULK})['bulkOperationRunQuery']
    if r['userErrors']: sys.exit(f'bulk: {r["userErrors"]}')
    bid = r['bulkOperation']['id']
    for _ in range(240):
        time.sleep(5)
        op = shopify('query($id: ID!) { node(id: $id) { ... on BulkOperation { status errorCode objectCount url } } }', {'id': bid})['node']
        if op['status'] in ('COMPLETED', 'FAILED', 'CANCELED', 'EXPIRED'): break
    print('bulk', op['status'], op['objectCount'])
    if op['status'] != 'COMPLETED' or not op['url']: sys.exit(f'bulk ended {op}')
    with urllib.request.urlopen(op['url'], timeout=300) as f, open(f'{OUT}/products.jsonl', 'wb') as o: o.write(f.read())


def pages(field, sel, first=100, extra=''):
    out, after = [], None
    while True:
        q = f'query($a: String) {{ {field}(first: {first}, after: $a{extra}) {{ nodes {{ {sel} }} pageInfo {{ hasNextPage endCursor }} }} }}'
        d = shopify(q, {'a': after})[field]
        out += d['nodes']
        if not d['pageInfo']['hasNextPage']: return out
        after = d['pageInfo']['endCursor']


def store():
    s = {}
    s['shop'] = shopify('{ shop { name email myshopifyDomain primaryDomain { host } plan { displayName } currencyCode '
                        'shipsToCountries } }')['shop']
    s['publications'] = shopify('{ publications(first: 20) { nodes { id name } } }')['publications']['nodes']
    s['locations'] = pages('locations', 'name isActive fulfillsOnlineOrders fulfillmentService { serviceName handle inventoryManagement }',
                           50, ', includeInactive: true')
    s['profiles'] = pages('deliveryProfiles', 'name default productVariantsCount { count } '
                          'profileLocationGroups { locationGroup { locations(first: 10) { nodes { name } } } '
                          'locationGroupZones(first: 20) { nodes { zone { name } methodDefinitions(first: 20) { nodes { name active '
                          'rateProvider { ... on DeliveryRateDefinition { price { amount } } } } } } } }', 25)
    s['collections'] = pages('collections', 'handle title productsCount { count } ruleSet { appliedDisjunctively } '
                             'publishedOnCurrentPublication updatedAt')
    s['orders'] = pages('orders', 'name createdAt test cancelledAt displayFinancialStatus displayFulfillmentStatus '
                        'totalPriceSet { shopMoney { amount } } tags '
                        'fulfillmentOrders(first: 10) { nodes { status assignedLocation { name } } } '
                        'lineItems(first: 30) { nodes { sku quantity name } }', 100, ', sortKey: CREATED_AT, reverse: true')
    s['draft_orders'] = pages('draftOrders', 'name status createdAt totalPriceSet { shopMoney { amount } } tags', 100)
    json.dump(s, open(f'{OUT}/store.json', 'w'), indent=1)
    print('orders', len(s['orders']), 'collections', len(s['collections']), 'locations', len(s['locations']))


def pf():
    p, prods, off = {}, [], 0
    while True:
        r = printful('GET', f'/store/products?limit=100&offset={off}')
        prods += r['result']
        off += 100
        if off >= r['paging']['total']: break
    p['products'] = prods
    orders, off = [], 0
    while off < 500:
        r = printful('GET', f'/orders?limit=100&offset={off}')
        orders += [{k: o.get(k) for k in ('id', 'external_id', 'status', 'created', 'updated', 'shipping', 'costs')} | {
            'items': len(o.get('items') or [])} for o in r['result']]
        off += 100
        if off >= r['paging']['total']: break
    p['orders'] = orders
    try: p['store'] = printful('GET', '/stores')['result']
    except SystemExit as e: p['store'] = str(e)
    json.dump(p, open(f'{OUT}/printful.json', 'w'), indent=1)
    print('printful products', len(prods), 'orders', len(orders))


if __name__ == '__main__':
    store()
    pf()
    bulk_products()
