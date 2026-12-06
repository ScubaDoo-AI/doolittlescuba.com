#!/usr/bin/env python3
"""Read-only system audit: dumps the Shopify catalog, orders, locations, shipping profiles, collections and the
Printful store into audit/ for review. Changes nothing anywhere.

  tools/system_audit.py            (Actions → "System audit"; needs SHOPIFY_CLIENT_ID/SECRET and PRINTFUL_TOKEN)

Output: audit/products.jsonl (bulk export: products, variants, inventory levels), audit/store.json (orders,
locations, fulfilment services, delivery profiles, collections, publications), audit/printful.json (sync products
and recent orders).
"""
import os, sys, json, time, urllib.request, urllib.error

SHOP = os.environ.get('SHOPIFY_STORE', 'x00ytr-y9.myshopify.com')
API_VER = '2026-10'
PF_STORE = os.environ.get('PRINTFUL_STORE', '18960047')

# ---------- HTTP ----------
def http(method, url, headers=None, body=None, raw=None, tries=4):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    for k in range(tries):
        req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                txt = r.read().decode() or '{}'
                return r.status, (json.loads(txt) if txt.strip().startswith(('{', '[')) else txt)
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:800]
            if e.code == 429 and k < tries - 1: time.sleep(20 * (k + 1)); continue
            return e.code, msg


_TOK = {}


def shopify_token():
    if os.environ.get('SHOPIFY_TOKEN'): return os.environ['SHOPIFY_TOKEN']
    cid, sec = os.environ.get('SHOPIFY_CLIENT_ID'), os.environ.get('SHOPIFY_CLIENT_SECRET')
    if not (cid and sec): sys.exit('set SHOPIFY_CLIENT_ID + SHOPIFY_CLIENT_SECRET (Dev Dashboard app) or SHOPIFY_TOKEN')
    if 'tok' not in _TOK:
        import urllib.parse
        code, r = http('POST', f'https://{SHOP}/admin/oauth/access_token', {'Content-Type': 'application/x-www-form-urlencoded'},
                       raw=urllib.parse.urlencode({'grant_type': 'client_credentials', 'client_id': cid, 'client_secret': sec}).encode())
        if code != 200 or not isinstance(r, dict) or 'access_token' not in r: sys.exit(f'Shopify token exchange failed: {code} {r}')
        _TOK['tok'] = r['access_token']
    return _TOK['tok']


def shopify(query, variables=None):
    tok = shopify_token()
    code, r = http('POST', f'https://{SHOP}/admin/api/{API_VER}/graphql.json',
                   {'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'}, {'query': query, 'variables': variables or {}})
    if code != 200 or not isinstance(r, dict) or r.get('errors'): sys.exit(f'Shopify {code}: {r}')
    return r['data']


def printful(method, path, body=None):
    tok = os.environ.get('PRINTFUL_TOKEN') or sys.exit('PRINTFUL_TOKEN not set')
    code, r = http(method, 'https://api.printful.com' + path,
                   {'Authorization': 'Bearer ' + tok, 'X-PF-Store-Id': PF_STORE, 'Content-Type': 'application/json'}, body)
    if code >= 300: sys.exit(f'Printful {method} {path}: {code} {r}')
    return r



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


def bulk_products(q=None):
    r = shopify('mutation($q: String!) { bulkOperationRunQuery(query: $q) { bulkOperation { id status } userErrors { field message } } }',
                {'q': q or BULK})['bulkOperationRunQuery']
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


def safe(f):
    try: return f()
    except SystemExit as e: print('ERR', str(e)[:300]); return {'error': str(e)[:500]}


def store():
    s = {}
    s['shop'] = safe(lambda: shopify('{ shop { name email myshopifyDomain primaryDomain { host } plan { displayName } currencyCode '
                        'shipsToCountries } }')['shop'])
    s['locations'] = safe(lambda: pages('locations', 'name isActive fulfillsOnlineOrders fulfillmentService { serviceName handle inventoryManagement }',
                           50, ', includeInactive: true'))
    s['profiles'] = safe(lambda: pages('deliveryProfiles', 'name default productVariantsCount { count } '
                          'profileLocationGroups { locationGroup { locations(first: 10) { nodes { name } } } '
                          'locationGroupZones(first: 20) { nodes { zone { name } methodDefinitions(first: 20) { nodes { name active '
                          'rateProvider { ... on DeliveryRateDefinition { price { amount } } } } } } } }', 25))
    s['collections'] = safe(lambda: pages('collections', 'handle title productsCount { count } ruleSet { appliedDisjunctively } updatedAt'))
    s['orders'] = safe(lambda: pages('orders', 'name createdAt test cancelledAt displayFinancialStatus displayFulfillmentStatus '
                        'totalPriceSet { shopMoney { amount } } tags '
                        'fulfillmentOrders(first: 10) { nodes { status assignedLocation { name } } } '
                        'lineItems(first: 30) { nodes { sku quantity name } }', 100, ', sortKey: CREATED_AT, reverse: true'))
    s['draft_orders'] = safe(lambda: pages('draftOrders', 'name status createdAt totalPriceSet { shopMoney { amount } } tags', 100))
    json.dump(s, open(f'{OUT}/store.json', 'w'), indent=1)
    print({k: (len(v) if isinstance(v, list) else 'err' if isinstance(v, dict) and 'error' in v else 1) for k, v in s.items()})


def pf():
    p, prods, off = {}, [], 0
    while True:
        r = printful('GET', f'/sync/products?limit=100&offset={off}')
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


def pf_files():
    """Every Printful sync product's variants with their catalog variant and print files → audit/printful_files.json."""
    prods, off = [], 0
    while True:
        r = printful('GET', f'/sync/products?limit=100&offset={off}')
        prods += r['result']; off += 100
        if off >= r['paging']['total']: break
    out = []
    for i, p in enumerate(prods):
        if p.get('is_ignored'): continue
        r = printful('GET', f'/sync/products/{p["id"]}')['result']
        sp = r['sync_product']
        out.append({'id': sp['id'], 'external_id': sp['external_id'], 'name': sp['name'], 'variants': [
            {'sku': v.get('sku'), 'variant_id': v.get('variant_id'), 'name': v.get('name'),
             'product': (v.get('product') or {}).get('name'), 'product_id': (v.get('product') or {}).get('product_id'),
             'retail_price': v.get('retail_price'),
             'files': [{k: f.get(k) for k in ('type', 'url', 'preview_url', 'width', 'height', 'dpi', 'filename', 'position')}
                       for f in v.get('files') or [] if f.get('type') != 'preview'],
             'options': v.get('options')} for v in r['sync_variants']]})
        if i % 50 == 0: print('files', i, len(prods), flush=True)
        time.sleep(0.55)                                    # Printful: 120 requests a minute
    json.dump(out, open(f'{OUT}/printful_files.json', 'w'), indent=1)
    print('printful files: products', len(out))


PQ = """query($a: String) { products(first: 8, after: $a) { nodes {
  id handle title status productType vendor tags createdAt updatedAt publishedAt onlineStoreUrl totalInventory tracksInventory
  mediaCount { count } featuredMedia { id }
  variants(first: 100) { nodes { id sku title price compareAtPrice inventoryQuantity inventoryPolicy availableForSale
    inventoryItem { tracked unitCost { amount } } } }
} pageInfo { hasNextPage endCursor } } }"""


def products_paged():
    out, after = [], None
    with open(f'{OUT}/products.jsonl', 'w') as f:
        while True:
            for k in range(8):
                code, r = http('POST', f'https://{SHOP}/admin/api/{API_VER}/graphql.json',
                               {'X-Shopify-Access-Token': shopify_token(), 'Content-Type': 'application/json'}, {'query': PQ, 'variables': {'a': after}})
                if code == 200 and isinstance(r, dict) and not r.get('errors'): break
                print('retry', code, str(r)[:200]); time.sleep(10 * (k + 1))
            else: sys.exit('products: gave up')
            d = r['data']['products']
            for n in d['nodes']: f.write(json.dumps(n) + '\n'); out.append(n['id'])
            ts = r.get('extensions', {}).get('cost', {}).get('throttleStatus', {})
            if ts.get('currentlyAvailable', 1000) < 400: time.sleep(4)
            if not d['pageInfo']['hasNextPage']: break
            after = d['pageInfo']['endCursor']
    print('products', len(out))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'pffiles': pf_files(); sys.exit()
    store()
    safe(pf)
    products_paged()
