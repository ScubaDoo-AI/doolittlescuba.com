#!/usr/bin/env python3
"""PrintKK swimsuits: paid Shopify order → UNPAID PrintKK order, then tracking back to Shopify (Eric, 23 Dec 2026:
"Yes, build the order job"). Part of the Custom orders workflow, after the fraud gate.

PrintKK's API can't link shop products, so the suits are not linked in PrintKK. This job matches each order line by SKU to
its PrintKK design and size (tools/data/printkk_skus.json, checked against PrintKK by tools/printkk.py checklink).

  send   A paid order the fraud gate has released (tag fraud:released) with PrintKK suits becomes one PrintKK order with
         status pendingPayment. NOTHING IS PAID HERE: Eric checks it on PrintKK and pays. The order is read back and
         compared (design, size, quantity) before it is reported as ready.
  ship   When PrintKK ships, the Shopify lines are fulfilled with the tracking number; Shopify emails the buyer.

Never twice: the Shopify order is tagged printkk:sending before the call and printkk:<PrintKK order id> after it. An order
left at printkk:sending (the answer never came) is not sent again; a person looks on PrintKK first.
Coming soon suits have no stock, and an order holding one is stopped by the fraud gate, so this job sees nothing before launch.
Public repo: the log and printkk_orders.json carry order numbers, SKUs and counts only, never names or addresses.

  tools/printkk_order.py [--days 3] [--order 1050] [--dry]
Needs SHOPIFY_CLIENT_ID/SECRET, PRINTKK_KEY/SECRET.
"""
import datetime, json, os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import aquatic_order as AO
import printkk as KK

SKUS = json.load(open(os.path.join(HERE, 'data', 'printkk_skus.json'), encoding='utf-8'))   # sku -> [design, size name, size code]
SENDING, PRE = 'printkk:sending', 'printkk:'
SHIPPING = ['standard', 'economy', 'express']     # PrintKK wants all three, in order of preference
Q = '''query($q: String!, $a: String) { orders(first: 25, after: $a, query: $q, sortKey: CREATED_AT, reverse: true) {
  pageInfo { hasNextPage endCursor }
  nodes { id name tags cancelledAt displayFinancialStatus
    fulfillments(first: 20) { trackingInfo { number } }
    shippingAddress { name address1 address2 city provinceCode province countryCodeV2 zip phone }
    fulfillmentOrders(first: 10) { nodes { id status
      lineItems(first: 50) { nodes { id remainingQuantity lineItem { id sku } } } } } } } }'''
TAG = 'mutation($id: ID!, $t: [String!]!) { tagsAdd(id: $id, tags: $t) { userErrors { message } } }'
UNTAG = 'mutation($id: ID!, $t: [String!]!) { tagsRemove(id: $id, tags: $t) { userErrors { message } } }'
FULFIL = '''mutation($f: FulfillmentInput!) { fulfillmentCreate(fulfillment: $f) {
  fulfillment { id status } userErrors { field message } } }'''


def find(days, number=None):
    since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)).strftime('%Y-%m-%dT%H:%M:%SZ')
    q = f'name:"#{str(number).lstrip("#")}"' if number else f'created_at:>={since} -fulfillment_status:shipped status:open'
    out, a = [], None
    while True:
        r = AO.shopify(Q, {'q': q, 'a': a})['orders']; out += r['nodes']
        if not r['pageInfo']['hasNextPage']: return out
        a = r['pageInfo']['endCursor']


def lines(o, statuses=('OPEN', 'IN_PROGRESS')):
    """[(fulfillment order id, its line id, quantity left, sku)] for the PrintKK suits still to ship."""
    return [(f['id'], n['id'], n['remainingQuantity'], n['lineItem']['sku'])
            for f in o['fulfillmentOrders']['nodes'] if f['status'] in statuses
            for n in f['lineItems']['nodes'] if n['remainingQuantity'] > 0 and (n['lineItem']['sku'] or '') in SKUS]


def tag(o, add=None, drop=None):
    for m, t, k in ((TAG, add, 'tagsAdd'), (UNTAG, drop, 'tagsRemove')):
        if not t: continue
        e = AO.shopify(m, {'id': o['id'], 't': [t]})[k]['userErrors']
        if e: raise RuntimeError(f'Shopify refused the tag {t}')


def printkk_id(o):
    return next((t[len(PRE):] for t in o['tags'] if re.fullmatch(PRE + r'\d+', t)), None)


def address(o):
    s = o['shippingAddress'] or {}
    a = dict(fullName=s.get('name'), addressLine1=s.get('address1'), addressLine2=s.get('address2'), city=s.get('city'),
             region=s.get('province') or s.get('provinceCode') or s.get('city'), countryCode=s.get('countryCodeV2'),
             zipCode=s.get('zip'), phone=s.get('phone'))
    a = {k: v for k, v in a.items() if v}
    return a if {'fullName', 'addressLine1', 'city', 'region', 'countryCode', 'zipCode'} <= set(a) else None


def wanted(L):
    w = {}
    for _, _, q, sku in L: w[sku] = w.get(sku, 0) + q
    return w


def read_back(kid):
    """{sku: quantity} PrintKK holds for this order, and {orderProductId: sku}. Unknown items come back as '?'."""
    st, r = KK.call('GET', f'/api/v1/order/{kid}')
    d = (r.get('data') if isinstance(r, dict) else None) or {}
    if st != 200 or not d: return None, {}, {}
    by = {(v[0], v[1]): k for k, v in SKUS.items()}
    got, ids = {}, {}
    for p in d.get('orderProducts') or []:
        sku = by.get((p.get('designCode'), p.get('designSpecificationName')), '?')
        got[sku] = got.get(sku, 0) + int(p.get('quantity') or 0); ids[str(p.get('orderProductId'))] = sku
    return d.get('orderStatus'), got, ids


def create(body):
    """→ ('ok', id) · ('refused', code) nothing was made · ('unknown', code) it may have been made: never retried."""
    for k in range(4):
        st, r = KK.call('POST', '/api/v1/order', body, tries=1)
        if st == 200 and isinstance(r, dict) and r.get('success') and r.get('data'): return 'ok', str(r['data'])
        if st in (400, 429): time.sleep(3 * (k + 1)); continue     # PrintKK's 400s come and go; a 400 creates nothing
        if st == 200 and isinstance(r, dict) and r.get('success') is False: return 'refused', r.get('code')
        return ('refused' if 400 < st < 500 else 'unknown'), st
    return 'refused', st


def look_up(o):
    """The PrintKK order made for this Shopify order, by its remark, when the answer to the create call was lost."""
    st, r = KK.call('GET', '/api/v1/order/page', {'current': 1, 'size': 50, 'orderStatus': 'pendingPayment'}, tries=3)
    rows = ((r.get('data') if isinstance(r, dict) else None) or {}).get('records') or []
    hits = [str(x['orderId']) for x in rows if (x.get('remark') or '').strip() == f'Shopify {o["name"]}']
    return hits[0] if len(hits) == 1 else None


def settle(o, rep, kid):
    """Tag the Shopify order with its PrintKK order, then compare what PrintKK holds with what was bought."""
    tag(o, add=PRE + kid, drop=SENDING)
    st, got, _ = read_back(kid)
    if got != rep['items']: return dict(rep, status='check', printkk=kid, reason='PrintKK shows different items' if st else 'could not read it back')
    return dict(rep, status='ready', printkk=kid, reason=st)


def send(o, dry):
    L = lines(o)
    if not L or printkk_id(o): return None
    w = wanted(L); rep = dict(order=o['name'], items=w)
    if SENDING in o['tags']:
        kid = None if dry else look_up(o)
        return settle(o, rep, kid) if kid else dict(rep, status='check', reason='sent once, no answer')
    if o['cancelledAt']: return dict(rep, status='skipped', reason='cancelled')
    if {'fraud:review', 'fraud:cancelled'} & set(o['tags']) or 'fraud:released' not in o['tags']:
        return dict(rep, status='waiting', reason='not released by the fraud gate')
    if o['displayFinancialStatus'] not in ('PAID', 'PARTIALLY_REFUNDED'):
        return dict(rep, status='waiting', reason='payment ' + o['displayFinancialStatus'].lower())
    to = address(o)
    if not to: return dict(rep, status='held', reason='address incomplete')
    body = dict(orderProducts=[dict(designSpecificationCode=SKUS[s][2], quantity=q) for s, q in w.items()],
                shippingAddress=to, shippingType=SHIPPING, remark=f'Shopify {o["name"]}')
    if dry: return dict(rep, status='dry', reason='would create an unpaid PrintKK order')
    tag(o, add=SENDING)
    how, x = create(body)
    if how == 'refused':
        tag(o, drop=SENDING); return dict(rep, status='held', reason=f'PrintKK refused it ({x})')
    if how == 'unknown':
        x = look_up(o)
        if not x: return dict(rep, status='check', reason='no clear answer')
    return settle(o, rep, x)


def ship(o, dry):
    kid, L = printkk_id(o), lines(o)
    if not kid or not L or o['cancelledAt']: return None
    st, r = KK.call('GET', '/api/v1/order/shipments', {'orderIds': kid})
    data = (r.get('data') if isinstance(r, dict) else None) or []
    packs = [p for d in data if str(d.get('orderId')) == kid for p in d.get('shipments') or []]
    packs = [p for p in packs if p.get('trackingNumber') and p.get('shipmentStatus') in ('shipped', 'delivered') and not p.get('isReplacementShipment')]
    if st != 200: return f'{o["name"]}: could not read PrintKK shipments ({st})'
    if not packs: return f'{o["name"]}: at PrintKK, not shipped'
    _, _, ids = read_back(kid)
    left = {(f, l): q for f, l, q, _ in L}; done = 0
    old = {t['number'] for f in o.get('fulfillments') or [] for t in f['trackingInfo']}     # packages already passed on
    for p in packs:
        if p['trackingNumber'] in old: continue
        want = {}
        for it in p.get('items') or []:
            s = ids.get(str(it.get('orderProductId')))
            if s: want[s] = want.get(s, 0) + int(it.get('quantity') or 0)
        by = {}
        for f, l, _, sku in L:
            n = min(want.get(sku, 0), left[(f, l)])
            if n > 0: by.setdefault(f, []).append({'id': l, 'quantity': n}); want[sku] -= n; left[(f, l)] -= n
        for f, items in by.items():
            done += sum(i['quantity'] for i in items)
            if dry: continue
            e = AO.shopify(FULFIL, {'f': {'lineItemsByFulfillmentOrder': [{'fulfillmentOrderId': f, 'fulfillmentOrderLineItems': items}],
                                          'notifyCustomer': True, 'trackingInfo': {'number': p['trackingNumber'], 'company': p.get('carrierName') or None}}})['fulfillmentCreate']['userErrors']
            if e: return f'{o["name"]}: Shopify refused the fulfillment'
    return f'{o["name"]}: {"would fulfil" if dry else "fulfilled"} {done} item(s) with tracking' if done else f'{o["name"]}: nothing new'


def main():
    a = sys.argv[1:]
    def opt(k, d=None): return a[a.index(k) + 1] if k in a else d
    dry, number = '--dry' in a, opt('--order')
    def safe(fn, o, bad):       # one order's error never hides what happened to the others
        try: return fn(o, dry)
        except (Exception, SystemExit) as e: return bad(type(e).__name__)
    reps = []
    for o in find(int(opt('--days', 3)), number):
        r = safe(send, o, lambda e: dict(order=o['name'], items=wanted(lines(o)), status='check', reason=f'stopped by an error ({e})'))
        if r: reps.append(dict(r, dry=dry))
        json.dump(reps, open('printkk_orders.json', 'w'), indent=1)       # after each order, in case the run is cut short
    for r in reps:
        print(f"{r['order']:>7}  {r['status']:<8} {r['reason']}  " + ', '.join(f'{q} x {s}' for s, q in r['items'].items()) + (f"  PrintKK {r['printkk']}" if r.get('printkk') else ''))
    msgs = [m for m in (safe(ship, o, lambda e: f"{o['name']}: stopped by an error ({e})") for o in find(60, number) if printkk_id(o)) if m]
    print('\n'.join(msgs) if msgs else 'no PrintKK orders waiting for shipment')
    print(f'{"DRY RUN: nothing sent. " if dry else ""}{len(reps)} order(s) with PrintKK suits; {len(SKUS)} sizes known')


if __name__ == '__main__':
    main()
