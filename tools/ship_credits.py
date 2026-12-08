"""The two "ships free with woven" shipping credits follow the one-item shipping rate (8 Dec 2026).

A tee or a cap bought with a woven blanket or pillow gets its one-item US shipping back as an automatic discount
(site/WOVEN-MIXED-CART-2026-12-02.md). The amount has to equal the live one-item rate, which moves with Printful's
holiday surcharge (tools/ship_units.py surcharge()): $5.35 / $5.09 until 17 Jan 2027, then $4.95 / $4.69.

  python tools/ship_credits.py dry | check    # report only (drift listed in ship-credits-report.json)
  python tools/ship_credits.py apply | auto   # set the amount where it differs
"""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from store_seo_audit import gql
from ship_units import surcharge

CREDITS = {'gid://shopify/DiscountAutomaticNode/1602722037946': ('1 tee ships free with woven', 4.95),
           'gid://shopify/DiscountAutomaticNode/1602725806266': ('1 cap ships free with woven', 4.69)}
Q = '''query($id:ID!){ automaticDiscountNode(id:$id){ automaticDiscount{ ... on DiscountAutomaticBxgy{ title status
  customerGets{ value{ ... on DiscountOnQuantity{ quantity{ quantity } effect{ ... on DiscountAmount{ amount{ amount } } } } } } } } } }'''
M = '''mutation($id:ID!,$d:DiscountAutomaticBxgyInput!){ discountAutomaticBxgyUpdate(id:$id, automaticBxgyDiscount:$d){ userErrors{ field message } } }'''


def main(mode):
    sc, rep = surcharge(), []
    for nid, (label, base) in CREDITS.items():
        want = f'{base + sc:.2f}'; r = {'credit': label, 'want': want}
        try:
            d = gql(Q, {'id': nid})['automaticDiscountNode']['automaticDiscount']
            r['status'] = d['status']; r['live'] = f"{float(d['customerGets']['value']['effect']['amount']['amount']):.2f}"
        except BaseException as e:   # gql() exits on an access error: the order-bot app has no discount scopes (8 Dec 2026)
            r['skipped'] = f'could not read the discount: {e}'[:200]; rep.append(r); continue
        if r['live'] != want and r['status'] == 'ACTIVE':
            r['drift'] = True
            if mode in ('apply', 'auto'):
                try:
                    e = gql(M, {'id': nid, 'd': {'customerGets': {'value': {'discountOnQuantity': {'quantity': '1', 'effect': {'amount': want}}}}}})['discountAutomaticBxgyUpdate']['userErrors']
                except BaseException as x: e = str(x)[:300]
                if e: r['error'] = e
                else: r['set'] = want
        rep.append(r)
    json.dump(rep, open('ship-credits-report.json', 'w'), indent=1); print(json.dumps(rep, indent=1))
    if mode in ('apply', 'auto') and any(x.get('error') for x in rep): sys.exit(1)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'dry')
