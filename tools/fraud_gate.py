#!/usr/bin/env python3
"""Fraud gate (Eric, 9 Dec 2026: "I want to stop fraudulent orders" → "Cancel high, hold medium").

Runs at the start of the Custom orders job (on each new order and every 15 minutes). For each recent open order,
once Shopify's fraud analysis is in (order.risk):

  HIGH   (recommendation CANCEL)       cancel the order: refund to the original payment, restock, email the customer;
                                       tag fraud:cancelled. Shopify sends cancellation requests to Printful / Gooten.
  MEDIUM (recommendation INVESTIGATE)  hold every fulfillment order not yet sent to a supplier (reason
                                       HIGH_RISK_OF_FRAUD); tag fraud:review. Eric reviews it in Shopify, then either
                                       releases the hold (the next run sends it to Printful) or cancels the order.
  LOW    (recommendation ACCEPT)       send every fulfillment order assigned to a fulfillment service (Printful) to
                                       it; tag fraud:released.

Why the gate sends low-risk orders itself: Printful's "Automatically import orders with synced products" is off, so
Printful waits for Shopify's fulfillment request instead of taking orders the moment they are placed. Shopify's own
"Order processing" is set to not fulfil automatically. Gooten takes its orders itself but keeps each one Pending
for 12 hours before production (Gooten → Settings → Fulfillment), so a cancel within that window stops it.
Custom (Make it yours) lines sit at the Shop location and go through tools/custom_order.py as Printful drafts that
Eric confirms; custom_order.py skips orders tagged fraud:review or fraud:cancelled.

An order without a fraud analysis after 60 minutes is treated as MEDIUM (held for a person).
Usage: fraud_gate.py [--apply] [--days 3] [--order 1015]   (without --apply it only reports). Writes fraud_gate.json.
"""
import argparse, datetime, json, sys
sys.path.insert(0, 'tools')
from store_seo_audit import gql

ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true'); ap.add_argument('--days', type=int, default=3); ap.add_argument('--order')
A = ap.parse_args()
TAGS = ('fraud:cancelled', 'fraud:review', 'fraud:released')
GRACE = datetime.timedelta(minutes=60)

Q = '''query($q:String!,$a:String){ orders(first:50, after:$a, query:$q, sortKey:CREATED_AT, reverse:true){
 pageInfo{hasNextPage endCursor}
 nodes{ id name createdAt cancelledAt tags displayFinancialStatus displayFulfillmentStatus
  risk{ recommendation assessments{ riskLevel facts{ description sentiment } } }
  lineItems(first:50){ nodes{ product{ tags } } }
  fulfillmentOrders(first:20){ nodes{ id status requestStatus
   assignedLocation{ name }
   fulfillmentHolds{ reason } } } } } }'''
M_CANCEL = '''mutation($id:ID!,$note:String){ orderCancel(orderId:$id, reason:FRAUD, restock:true, notifyCustomer:true,
 refundMethod:{originalPaymentMethodsRefund:true}, staffNote:$note){ job{ id } orderCancelUserErrors{ field message code } } }'''
M_HOLD = '''mutation($id:ID!,$notes:String){ fulfillmentOrderHold(id:$id, fulfillmentHold:{reason:HIGH_RISK_OF_FRAUD,
 reasonNotes:$notes, handle:"fraud-gate", notifyMerchant:true}){ fulfillmentOrder{ id status } userErrors{ field message } } }'''
M_SUBMIT = '''mutation($id:ID!){ fulfillmentOrderSubmitFulfillmentRequest(id:$id, notifyCustomer:true){
 submittedFulfillmentOrder{ id requestStatus } userErrors{ field message } } }'''
M_TAG = 'mutation($id:ID!,$t:[String!]!){ tagsAdd(id:$id, tags:$t){ userErrors{ message } } }'
M_UNTAG = 'mutation($id:ID!,$t:[String!]!){ tagsRemove(id:$id, tags:$t){ userErrors{ message } } }'


def orders():
    if A.order: q = f'name:"#{A.order.lstrip("#")}"'
    else:
        since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=A.days)).strftime('%Y-%m-%dT%H:%M:%SZ')
        q = f'created_at:>={since} status:open'
    out, a = [], None
    while True:
        r = gql(Q, {'q': q, 'a': a})['orders']; out += r['nodes']
        if not r['pageInfo']['hasNextPage']: return out
        a = r['pageInfo']['endCursor']


def level(o):
    rec = (o.get('risk') or {}).get('recommendation')
    lv = [x['riskLevel'] for x in (o.get('risk') or {}).get('assessments') or []]
    if rec == 'CANCEL' or 'HIGH' in lv: return 'high'
    if rec == 'INVESTIGATE' or 'MEDIUM' in lv: return 'medium'
    if rec == 'ACCEPT' or lv: return 'low'
    return None


def run(mut, v, key):
    if not A.apply: return 'dry'
    d = gql(mut, v)[key]
    err = d.get('userErrors') or d.get('orderCancelUserErrors')
    return 'error: ' + '; '.join(e['message'] for e in err) if err else 'ok'


def retag(o, new):
    if not A.apply: return
    old = [t for t in o['tags'] if t in TAGS and t != new]
    if old: gql(M_UNTAG, {'id': o['id'], 't': old})
    if new not in o['tags']: gql(M_TAG, {'id': o['id'], 't': [new]})


def fos(o):
    return o['fulfillmentOrders']['nodes']




# The supplier locations in Shopify. Anything else is our own location (custom lines, PrintKK swim, fees): never sent as a
# fulfillment request, and its name (a street address) stays out of the public log. Add a new supplier here.
SUPPLIERS = {'printful', 'gooten', 'printkk', 'spreadconnect'}


def service(fo):   # the supplier's location name (Printful, Gooten, PrintKK ...) or None for our own location
    name = ((fo.get('assignedLocation') or {}).get('name') or '').strip()
    return name if name.lower() in SUPPLIERS else None


def pending(fo):   # not yet sent to a supplier and not finished
    return fo['status'] in ('OPEN', 'SCHEDULED') and fo['requestStatus'] == 'UNSUBMITTED'


def gate(o):
    rep = dict(order=o['name'], risk=None, action='none', steps=[])
    if o.get('cancelledAt') or 'fraud:cancelled' in o['tags']: return dict(rep, action='cancelled already')
    if 'fraud:released' in o['tags']: return dict(rep, action='released already')   # cleared (by the gate or by hand)
    if o['displayFinancialStatus'] not in ('PAID', 'PARTIALLY_PAID', 'PARTIALLY_REFUNDED'):
        return dict(rep, action=f'waiting: payment {o["displayFinancialStatus"].lower()}')
    lv = level(o); rep['risk'] = lv
    rep['facts'] = [f['description'] for a in (o.get('risk') or {}).get('assessments') or [] for f in a['facts'] if f['sentiment'] == 'NEGATIVE']
    if lv is None:
        age = datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(o['createdAt'].replace('Z', '+00:00'))
        if age < GRACE: return dict(rep, action='waiting for the fraud analysis')
        lv = rep['risk'] = 'medium'; rep['steps'].append('no fraud analysis after 60 min: treated as medium')

    # launch hold (tools/launch_hold.py): an item still marked Coming soon is never sent on its own; a person decides
    if lv == 'low' and any('hold:coming-soon' in ((li.get('product') or {}).get('tags') or []) for li in o['lineItems']['nodes']):
        lv = rep['risk'] = 'medium'; rep['steps'].append('contains a Coming soon item (hold:coming-soon): held for review')

    if lv == 'high':
        rep['action'] = 'cancel'
        rep['steps'].append('orderCancel: ' + run(M_CANCEL, {'id': o['id'], 'note': 'Fraud gate: Shopify rated this order high risk.'}, 'orderCancel'))
        retag(o, 'fraud:cancelled')
        rep['gooten'] = any('gooten' in (service(f) or '').lower() for f in fos(o))
        return rep

    if lv == 'medium':
        held = [f for f in fos(o) if f['status'] == 'ON_HOLD']
        if 'fraud:review' in o['tags'] and not held:
            # Eric released the hold after reviewing it: send what is still waiting to the supplier
            rep['action'] = 'released by a person: send to supplier'
            for f in fos(o):
                if pending(f) and service(f):
                    rep['steps'].append(f'submit {f["assignedLocation"]["name"]}: ' + run(M_SUBMIT, {'id': f['id']}, 'fulfillmentOrderSubmitFulfillmentRequest'))
            retag(o, 'fraud:released')
            return rep
        if 'fraud:review' in o['tags']: return dict(rep, action='held, waiting for review')
        rep['action'] = 'hold for review'
        for f in fos(o):
            if pending(f):
                rep['steps'].append(f'hold {service(f) or "our own items"}: ' + run(M_HOLD, {'id': f['id'], 'notes': 'Fraud gate: medium risk. Review the order, then release this hold or cancel the order.'}, 'fulfillmentOrderHold'))
            elif f['status'] in ('IN_PROGRESS', 'OPEN') and f['requestStatus'] in ('ACCEPTED', 'SUBMITTED'):
                rep['steps'].append(f'already with {service(f) or "us"} (cancel the order within 12 h to stop Gooten)')
        retag(o, 'fraud:review')
        return rep

    # low risk
    rep['action'] = 'send to supplier'
    for f in fos(o):
        if pending(f) and service(f):
            rep['steps'].append(f'submit {f["assignedLocation"]["name"]}: ' + run(M_SUBMIT, {'id': f['id']}, 'fulfillmentOrderSubmitFulfillmentRequest'))
    retag(o, 'fraud:released')
    return rep


if not A.apply:   # show what this app may do, so a missing permission is visible in the report
    sc = sorted(x['handle'] for x in gql('{ currentAppInstallation{ accessScopes{ handle } } }')['currentAppInstallation']['accessScopes'])
    need = ['read_third_party_fulfillment_orders', 'write_third_party_fulfillment_orders', 'write_merchant_managed_fulfillment_orders', 'write_orders']
    print('app scopes needed and missing:', [n for n in need if n not in sc] or 'none')
reps = [dict(gate(o), applied=A.apply) for o in orders()]
json.dump(reps, open('fraud_gate.json', 'w'), indent=1)
for r in reps:
    print(f"{r['order']:>7}  risk {r['risk'] or '-':<6}  {r['action']}" + ''.join(f'\n           {s}' for s in r['steps']))
print(('APPLIED' if A.apply else 'DRY RUN (nothing changed)') + f': {len(reps)} order(s)')
