#!/usr/bin/env python3
"""Replace the shop photos of the DS-CTW coastal map towels (run by the Printful towel swap job, coastal = photos).

LIST (encrypted, see ctw_file_swap.py) = {product handle: [flat, chair, close-up image address]}, straight from Printful.
Printful's flat photo lies on its side, so it is turned upright here.
For each product: add the three new photos (with the old photos' alt text), wait until Shopify has them ready, then delete the photos that were there before.
A product whose new photos fail keeps its old ones. A product that already has them (file names end in ROUND) is skipped.
"""
import io, os, re, sys, json, time, urllib.parse, urllib.request, urllib.error
from PIL import Image
from ctw_file_swap import addresses, ONLY

SHOP = 'https://x00ytr-y9.myshopify.com/admin'
ROUND = '-v4'  # raise this for each new set of photos, so that a listing already done is skipped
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


def upload(url, name, turn):
    raw = urllib.request.urlopen(url, timeout=120).read()
    im = Image.open(io.BytesIO(raw)); im.load()
    if turn:
        b = io.BytesIO(); im.convert('RGB').transpose(Image.ROTATE_270).save(b, 'JPEG', quality=92); raw = b.getvalue()
    t = gql('mutation($i:[StagedUploadInput!]!){stagedUploadsCreate(input:$i){stagedTargets{url resourceUrl parameters{name value}}}}',
            i=[{'filename': name, 'mimeType': 'image/jpeg', 'httpMethod': 'PUT', 'resource': 'IMAGE', 'fileSize': str(len(raw))}])['stagedUploadsCreate']['stagedTargets'][0]
    head = {'Content-Type': 'image/jpeg', **{p['name']: p['value'] for p in t['parameters']}}
    urllib.request.urlopen(urllib.request.Request(t['url'], data=raw, headers=head, method='PUT'), timeout=120).read()
    return t['resourceUrl']


done, bad = 0, []
for handle, urls in addresses().items():
    if ONLY and handle not in ONLY: continue
    p = media(handle)
    if not p or len(urls) != 3: bad.append(handle); print('NOT FOUND', handle, flush=True); continue
    old = p['media']['nodes']
    if len(old) == 3 and all(ROUND + '.' in ((m.get('image') or {}).get('url') or '') for m in old): print('already', handle, flush=True); continue
    if len(old) != 3 or [m['alt'].split(' — ')[-1] for m in old] != LABELS: bad.append(handle); print('UNEXPECTED PHOTOS, left alone', handle, flush=True); continue
    names = [re.sub(r'(-v\d+)?\.jpg.*', '', m['image']['url'].split('/')[-1]) + ROUND + '.jpg' for m in old]
    try: sources = [upload(u, n, i == 0) for i, (u, n) in enumerate(zip(urls, names))]
    except Exception as e: bad.append(handle); print('FAILED, old photos kept', handle, type(e).__name__, flush=True); continue
    r = gql('mutation($id:ID!,$m:[CreateMediaInput!]!){productCreateMedia(productId:$id,media:$m){media{id} mediaUserErrors{message}}}',
            id=p['id'], m=[{'originalSource': u, 'mediaContentType': 'IMAGE', 'alt': o['alt']} for u, o in zip(sources, old)])['productCreateMedia']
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
            id=p['id'], m=[m['id'] for m in old])['productDeleteMedia']
    print('ok', handle, '3 new,', len(d['deletedMediaIds'] or []), 'old removed', flush=True); done += 1
print(f'\nphotos: {done} listings done, {len(bad)} problems', bad)
sys.exit(bool(bad))
