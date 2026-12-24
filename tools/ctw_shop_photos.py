#!/usr/bin/env python3
"""Replace the shop photos of the DS-CTW coastal map towels (run by the Printful towel swap job, coastal = photos).

LIST (encrypted, see ctw_file_swap.py) = {product handle: [flat, chair, close-up image address]}.
For each product: add the three new photos, wait until Shopify has them ready, then delete the photos that were there before.
A product whose new photos fail keeps its old ones. A product that already has them (alt text plus file name) is skipped.
"""
import os, sys, json, time, urllib.parse, urllib.request, urllib.error
from ctw_file_swap import addresses, ONLY

SHOP = 'https://x00ytr-y9.myshopify.com/admin'
LABELS = ['flat', 'chair', 'close-up']


def post(url, data, headers):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers, method='POST'), timeout=90))


TOKEN = post(f'{SHOP}/oauth/access_token', urllib.parse.urlencode({
    'grant_type': 'client_credentials', 'client_id': os.environ['SHOPIFY_CLIENT_ID'],
    'client_secret': os.environ['SHOPIFY_CLIENT_SECRET']}).encode(), {})['access_token']


def gql(q, **v):
    for i in range(6):
        try:
            r = post(f'{SHOP}/api/2026-10/graphql.json', json.dumps({'query': q, 'variables': v}).encode(),
                     {'X-Shopify-Access-Token': TOKEN, 'Content-Type': 'application/json'})
        except urllib.error.HTTPError as e:
            if e.code not in (429, 502, 503): raise
            time.sleep(3 + 3 * i); continue
        if 'THROTTLED' in json.dumps(r.get('errors') or ''): time.sleep(4); continue
        if r.get('errors'): raise RuntimeError(r['errors'])
        return r['data']
    raise RuntimeError('Shopify kept refusing')


def media(handle):
    return gql('query($h:String!){productByHandle(handle:$h){id title media(first:20){nodes{id alt status '
               '... on MediaImage{image{url}}}}}}', h=handle)['productByHandle']


done, bad = 0, []
for handle, urls in addresses().items():
    if ONLY and handle not in ONLY: continue
    p = media(handle)
    if not p or len(urls) != 3: bad.append(handle); print('NOT FOUND', handle, flush=True); continue
    old = p['media']['nodes']
    if len(old) == 3 and all('-v3' in ((m.get('image') or {}).get('url') or '') for m in old): print('already', handle, flush=True); continue
    title = p['title'].replace(' (30 x 60 in)', ' 30 x 60 in')
    r = gql('mutation($id:ID!,$m:[CreateMediaInput!]!){productCreateMedia(productId:$id,media:$m){media{id} mediaUserErrors{message}}}',
            id=p['id'], m=[{'originalSource': u, 'mediaContentType': 'IMAGE', 'alt': f'{title} — {l}'} for u, l in zip(urls, LABELS)])['productCreateMedia']
    new = [m['id'] for m in r['media'] or [] if m]
    state = {}
    for _ in range(40):
        if r['mediaUserErrors'] or len(new) != 3: break
        state = {m['id']: m['status'] for m in media(handle)['media']['nodes']}
        if all(state.get(i) in ('READY', 'FAILED') for i in new): break
        time.sleep(2)
    if len(new) != 3 or any(state.get(i) != 'READY' for i in new):
        bad.append(handle); print('FAILED, old photos kept', handle, r['mediaUserErrors'], list(state.values()), flush=True)
        if new: gql('mutation($id:ID!,$m:[ID!]!){productDeleteMedia(productId:$id,mediaIds:$m){deletedMediaIds}}', id=p['id'], m=new)
        continue
    d = gql('mutation($id:ID!,$m:[ID!]!){productDeleteMedia(productId:$id,mediaIds:$m){deletedMediaIds mediaUserErrors{message}}}',
            id=p['id'], m=[m['id'] for m in old])['productDeleteMedia'] if old else {'deletedMediaIds': []}
    print('ok', handle, '3 new,', len(d['deletedMediaIds'] or []), 'old removed', flush=True); done += 1
print(f'\nphotos: {done} listings done, {len(bad)} problems', bad)
sys.exit(bool(bad))
