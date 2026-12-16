#!/usr/bin/env python3
"""DS-CTW coastal beach towels, Shopify side (16 Dec 2026). Modes in ctw-final/SHOP: '<mode> [apply]'.
  create30   56 new 30x60 products (DRAFT until media is on): title '<36x72 title> (30 x 60 in)', SKU DS-CTW-<CODE>-<LOOK>-BT30, $49
  media      replace every towel's photos (both sizes) with the new Printful mockups in ctw-final/mockups.json:
             flat (turned upright), chair (Front), close-up (Product details)
  activate   ACTIVE + coming-soon hold, Online Store, size tags
"""
import os, sys, json, time, io, urllib.request, urllib.parse, urllib.error
from PIL import Image

SHOP = 'x00ytr-y9.myshopify.com'; API_VER = '2026-10'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ctw-final')
mode, *flags = open(os.path.join(ROOT, 'SHOP')).read().split()
APPLY = 'apply' in flags
L = json.load(open(os.path.join(ROOT, 'listings.json')))
ONLY = [f[5:] for f in flags if f.startswith('only=')]
if ONLY: L = [x for x in L if f"{x['code']}-{x['look']}" in ONLY[0].split(',')]
ONLINE_STORE = 'gid://shopify/Publication/226259370170'
CATEGORY = 'gid://shopify/TaxonomyCategory/hg-15-4-2'
_T = {}


def token():
    if 't' not in _T:
        req = urllib.request.Request(f'https://{SHOP}/admin/oauth/access_token', method='POST',
                                     data=urllib.parse.urlencode({'grant_type': 'client_credentials', 'client_id': os.environ['SHOPIFY_CLIENT_ID'],
                                                                  'client_secret': os.environ['SHOPIFY_CLIENT_SECRET']}).encode(),
                                     headers={'Content-Type': 'application/x-www-form-urlencoded'})
        _T['t'] = json.load(urllib.request.urlopen(req, timeout=30))['access_token']
    return _T['t']


def gql(q, v=None):
    for i in range(6):
        req = urllib.request.Request(f'https://{SHOP}/admin/api/{API_VER}/graphql.json', method='POST',
                                     data=json.dumps({'query': q, 'variables': v or {}}).encode(),
                                     headers={'X-Shopify-Access-Token': token(), 'Content-Type': 'application/json'})
        try: r = json.load(urllib.request.urlopen(req, timeout=90))
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503): time.sleep(3 + i * 3); continue
            raise
        if r.get('errors') and 'THROTTLED' in json.dumps(r['errors']): time.sleep(4); continue
        if r.get('errors'): print('GraphQL error', r['errors'], flush=True); return None
        return r['data']
    return None


def find(handle):
    d = gql('query($q:String!){products(first:2, query:$q){nodes{id handle title status tags media(first:20){nodes{id alt}} variants(first:3){nodes{id sku}}}}}',
            {'q': f'handle:{handle}'})
    n = [p for p in d['products']['nodes'] if p['handle'] == handle]
    return n[0] if n else None


def h30(x): return x['handle'] + '-30x60'


def fetch(url, data=None, method=None, headers=None):
    for i in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, data=data, method=method, headers=headers or {'User-Agent': 'doolittle-tools'}), timeout=180).read()
        except Exception as e:
            print('  retry', i, type(e).__name__, flush=True); time.sleep(5 + 5 * i)
    raise RuntimeError('fetch failed ' + url[:80])


log = {}
if mode == 'create30':
    for x in L:
        body = x['body'].replace('36″ × 72″ beach towel', '30″ × 60″ beach towel').replace('36″ × 72″', '30″ × 60″')
        assert '30″ × 60″' in body, x['code']
        if find(h30(x)): print('exists', h30(x), flush=True); continue
        tags = sorted(set(x['tags'] + ['cat:boat-home', 'type:beach-towel', 'line:coastal-maps', 'size:30x60']))
        inp = dict(title=x['title'] + ' (30 x 60 in)', handle=h30(x), descriptionHtml=body, vendor='Doolittle Scuba', productType='Beach Towel',
                   category=CATEGORY, tags=tags, status='DRAFT',
                   productOptions=[{'name': 'Title', 'values': [{'name': 'Default Title'}]}],
                   variants=[{'optionValues': [{'optionName': 'Title', 'name': 'Default Title'}], 'price': '49.00',
                              'sku': f"DS-CTW-{x['code']}-{x['look']}-BT30", 'inventoryPolicy': 'CONTINUE'}])
        if not APPLY: print('would create', inp['title'], inp['handle'], flush=True); continue
        d = gql('mutation($i:ProductSetInput!){productSet(input:$i, synchronous:true){product{id handle} userErrors{field message}}}', {'i': inp})
        r = d and d['productSet']
        print('created' if r and not r['userErrors'] else 'FAILED', inp['handle'], r, flush=True)
        if r and r['product']: log[f"{x['code']}-{x['look']}"] = r['product']['id']
        time.sleep(0.5)
    json.dump(log, open(os.path.join(ROOT, 'shop-create30.json'), 'w'), indent=1)

if mode == 'media':
    M = json.load(open(os.path.join(ROOT, 'mockups.json')))
    for x in L:
        for size, handle in (('36', x['handle']), ('30', h30(x))):
            mk = M.get(f"{x['code']}-{x['look']}-{size}")
            p = find(handle)
            if not (mk and p): print('skip', handle, 'mockups' if not mk else 'product', 'missing', flush=True); continue
            if [m['alt'] or '' for m in p['media']['nodes']][:1] and (p['media']['nodes'][0]['alt'] or '').endswith('— flat') and len(p['media']['nodes']) == 3:
                print('done already', handle, flush=True); continue
            pick = {m['name']: m['url'] for m in mk}
            order = [('default', 'flat'), ('Front', 'chair'), ('Product details', 'close-up')]
            srcs = []
            for key, label in order:
                url = pick.get(key)
                if not url: continue
                raw = fetch(url)
                if key == 'default':   # flat shot comes in landscape; turn it upright so the title reads at the top
                    im = Image.open(io.BytesIO(raw)).convert('RGB').transpose(Image.ROTATE_270)
                    b = io.BytesIO(); im.save(b, 'JPEG', quality=90); raw = b.getvalue()
                fn = f"ctw-{x['code'].lower()}-{x['look'].lower()}-{size}-{label}.jpg"
                st = gql('mutation($i:[StagedUploadInput!]!){stagedUploadsCreate(input:$i){stagedTargets{url resourceUrl parameters{name value}} userErrors{message}}}',
                         {'i': [{'filename': fn, 'mimeType': 'image/jpeg', 'httpMethod': 'PUT', 'resource': 'IMAGE', 'fileSize': str(len(raw))}]})
                t = st['stagedUploadsCreate']['stagedTargets'][0]
                hdr = {p_['name']: p_['value'] for p_ in t['parameters']}; hdr.setdefault('Content-Type', 'image/jpeg')
                fetch(t['url'], data=raw, method='PUT', headers=hdr)
                alt = f"{x['title']}{' 30 x 60 in' if size == '30' else ''} — {label}"
                srcs.append({'originalSource': t['resourceUrl'], 'mediaContentType': 'IMAGE', 'alt': alt})
            if not APPLY: print('would replace', handle, len(p['media']['nodes']), '->', len(srcs), flush=True); continue
            old = [m['id'] for m in p['media']['nodes']]
            d = gql('mutation($id:ID!,$m:[CreateMediaInput!]!){productCreateMedia(productId:$id, media:$m){media{id} mediaUserErrors{message}}}', {'id': p['id'], 'm': srcs})
            r = d and d['productCreateMedia']
            ok = r and not r['mediaUserErrors']
            if ok and old:
                gql('mutation($id:ID!,$m:[ID!]!){productDeleteMedia(productId:$id, mediaIds:$m){deletedMediaIds mediaUserErrors{message}}}', {'id': p['id'], 'm': old})
            print('media' if ok else 'FAILED', handle, len(srcs), 'new,', len(old) if ok else 0, 'old removed', '' if ok else r, flush=True)
            log[handle] = ok

if mode == 'activate':
    for x in L:
        for size, handle in (('36', x['handle']), ('30', h30(x))):
            p = find(handle)
            if not p: print('missing', handle, flush=True); continue
            add = ['coming-soon', 'hold:coming-soon', f'size:{size}x{"72" if size == "36" else "60"}', 'line:coastal-maps']
            if not APPLY: print('would activate', handle, p['status'], flush=True); continue
            gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id, tags:$t){userErrors{message}}}', {'id': p['id'], 't': add})
            d = gql('mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{status} userErrors{message}}}', {'p': {'id': p['id'], 'status': 'ACTIVE'}})
            gql('mutation($id:ID!,$i:[PublicationInput!]!){publishablePublish(id:$id, input:$i){userErrors{message}}}', {'id': p['id'], 'i': [{'publicationId': ONLINE_STORE}]})
            print('active', handle, d and d['productUpdate'], flush=True)

print('done', mode, len(log))
