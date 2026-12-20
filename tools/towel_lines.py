#!/usr/bin/env python3
"""Classics (DS-CL, 25 x 30x60) and The Good Life (DS-GLT, 11 x 36x72 beach blanket + 11 x 30x60 wrap) beach towels,
20 Dec 2026 (Eric: "Move towels on page 84 to active" -> "1. Okay [create in Printful] 2. Yes [$49 30x60 / $59 36x72]
3. Yes [both Good Life formats]"). Branch-only. towel-lines/RUN holds one line: '<mode> [apply] [only=SKU,SKU]'.

Modes (in order):
  create    Shopify productSet, DRAFT, one variant, SKU from listings.json; Printful then imports them (store 18960047)
  link      Printful sync API: each imported product's variant -> Beach Towel 259 variant (8874 30x60 / 22610 36x72),
            print file = the Shopify-hosted PDF (one point per pixel), is_ignored false
  mockups   Printful mockup generator (product 259), landscape art -> towel-lines/mockups.json
  media     Shopify product photos from the mockups: flat (turned upright), Front, Product details
  activate  ACTIVE, SEO description, published to Online Store, Headless, Facebook & Instagram, TikTok, Google & YouTube
  check     read back Printful (synced, ignored, file status) and Shopify (status, channels, media)
Listings: towel-lines/listings.json [{code, line, name, title, handle, sku, price, size, variant_id, pdf, art, art_l, body, tags, seo}]
"""
import os, sys, json, time, io, urllib.request, urllib.parse, urllib.error

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'towel-lines')
mode, *flags = open(os.path.join(ROOT, 'RUN')).read().split()
APPLY = 'apply' in flags
L = json.load(open(os.path.join(ROOT, 'listings.json'), encoding='utf-8'))
ONLY = [f[5:] for f in flags if f.startswith('only=')]
if ONLY: L = [x for x in L if x['sku'] in ONLY[0].split(',')]
SHOP = 'x00ytr-y9.myshopify.com'; API_VER = '2026-10'; STORE = '18960047'
CATEGORY = 'gid://shopify/TaxonomyCategory/hg-15-4-2'
PUBS = ['226259370170', '229973491898', '229975851194', '229975883962', '229975916730']
_T, OUT = {}, {}


def pf(method, path, body=None, tries=6):
    for k in range(tries):
        req = urllib.request.Request('https://api.printful.com' + path, method=method,
                                     data=json.dumps(body).encode() if body is not None else None,
                                     headers={'Authorization': 'Bearer ' + os.environ['PRINTFUL_TOKEN'], 'X-PF-Store-Id': STORE,
                                              'Content-Type': 'application/json', 'User-Agent': 'doolittlescuba-tools/1.0'})
        try:
            with urllib.request.urlopen(req, timeout=180) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:600]
            if e.code == 429 and k < tries - 1: time.sleep(40); continue
            return {'code': e.code, 'error': msg}
    return {'code': 429, 'error': 'rate limited'}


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
    d = gql('query($q:String!){products(first:2, query:$q){nodes{id legacyResourceId handle title status tags resourcePublicationsCount{count} '
            'media(first:20){nodes{id alt}} variants(first:3){nodes{id legacyResourceId sku}}}}}', {'q': f'handle:{handle}'})
    n = [p for p in d['products']['nodes'] if p['handle'] == handle]
    return n[0] if n else None


def fetch(url, data=None, method=None, headers=None):
    for i in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, data=data, method=method, headers=headers or {'User-Agent': 'doolittle-tools'}), timeout=180).read()
        except Exception as e:
            print('  retry', i, type(e).__name__, flush=True); time.sleep(5 + 5 * i)
    raise RuntimeError('fetch failed ' + url[:80])


def sync_by_external():
    items, off = [], 0
    while True:
        r = pf('GET', f'/sync/products?offset={off}&limit=100')
        items += r['result']; off += 100
        if off >= r['paging']['total']: break
    return {str(p.get('external_id')): p for p in items}


if mode == 'create':
    for x in L:
        if find(x['handle']): print('exists', x['handle'], flush=True); continue
        inp = dict(title=x['title'], handle=x['handle'], descriptionHtml=x['body'], vendor='Doolittle Scuba Designs', productType='Beach Towel',
                   category=CATEGORY, tags=x['tags'], status='DRAFT', seo={'description': x['seo']},
                   productOptions=[{'name': 'Title', 'values': [{'name': 'Default Title'}]}],
                   variants=[{'optionValues': [{'optionName': 'Title', 'name': 'Default Title'}], 'price': x['price'], 'sku': x['sku'],
                              'inventoryPolicy': 'DENY'}])
        if not APPLY: print('would create', x['title'], x['handle'], x['sku'], x['price'], flush=True); continue
        d = gql('mutation($i:ProductSetInput!){productSet(input:$i, synchronous:true){product{id handle} userErrors{field message}}}', {'i': inp})
        r = d and d['productSet']
        print('created' if r and not r['userErrors'] else 'FAILED', x['handle'], r, flush=True)
        if r and r['product']: OUT[x['sku']] = r['product']['id']
        time.sleep(0.5)

if mode == 'link':
    sync = sync_by_external(); print(len(sync), 'sync products', flush=True)
    done, miss, fail = 0, [], []
    for x in L:
        p = find(x['handle'])
        sp = p and sync.get(str(p['legacyResourceId']))
        if not sp: miss.append(x['sku']); print('not imported yet', x['handle'], flush=True); continue
        det = pf('GET', f"/sync/products/{sp['id']}")['result']; time.sleep(0.3)
        for sv in det['sync_variants']:
            body = {'variant_id': x['variant_id'], 'files': [{'type': 'default', 'url': x['pdf']}], 'is_ignored': False}
            if not APPLY: print('would PUT', sv['id'], x['sku'], json.dumps(body), flush=True); continue
            r = pf('PUT', f"/sync/variant/{sv['id']}", body); time.sleep(0.8)
            if 'result' in r:
                f = [(y.get('id'), y.get('status'), y.get('width'), y.get('height')) for y in r['result'].get('files', []) if y.get('type') == 'default']
                print('ok', x['sku'], sv['id'], f, flush=True); done += 1
                OUT[x['sku']] = dict(sync_product=sp['id'], sync_variant=sv['id'], shopify=p['id'])
            else: fail.append(x['sku']); print('FAILED', x['sku'], r, flush=True)
    print(f'\nlink: updated {done} · not imported {len(miss)} · failed {len(fail)}', miss, fail)

if mode == 'mockups':
    tpl = pf('GET', '/mockup-generator/printfiles/259')['result']
    pfiles = {f['printfile_id']: f for f in tpl['printfiles']}
    vp = {v['variant_id']: pfiles[v['placements']['default']] for v in tpl['variant_printfiles']}
    path = os.path.join(ROOT, 'mockups.json')
    res = json.load(open(path)) if os.path.exists(path) else {}
    for x in L:
        if x['sku'] in res and 'redo' not in flags: continue
        W, H = vp[x['variant_id']]['width'], vp[x['variant_id']]['height']
        art = x['art_l'] if W > H else x['art']
        body = {'variant_ids': [x['variant_id']], 'format': 'jpg', 'width': 2000, 'option_groups': tpl.get('option_groups', []),
                'files': [{'placement': 'default', 'image_url': art,
                           'position': {'area_width': W, 'area_height': H, 'width': W, 'height': H, 'top': 0, 'left': 0}}]}
        t = pf('POST', '/mockup-generator/create-task/259', body)
        if 'result' not in t: print('task failed', x['sku'], t, flush=True); time.sleep(10); continue
        tk = t['result']['task_key']
        for _ in range(60):
            time.sleep(8)
            r = pf('GET', f'/mockup-generator/task?task_key={tk}').get('result', {})
            if r.get('status') in ('completed', 'failed'): break
        urls = []
        for m in r.get('mockups', []):
            urls.append(dict(name=m.get('placement'), url=m.get('mockup_url')))
            urls += [dict(name=e.get('option') or e.get('title'), url=e.get('url')) for e in m.get('extra', [])]
        res[x['sku']] = dict(landscape=W > H, urls=urls)
        print(x['sku'], r.get('status'), len(urls), [u['name'] for u in urls], flush=True)
        json.dump(res, open(path, 'w'), indent=1)

if mode == 'media':
    from PIL import Image
    M = json.load(open(os.path.join(ROOT, 'mockups.json')))
    for x in L:
        mk = M.get(x['sku']); p = find(x['handle'])
        if not (mk and p): print('skip', x['handle'], 'mockups' if not mk else 'product', 'missing', flush=True); continue
        if len(p['media']['nodes']) >= 3 and 'redo' not in flags: print('done already', x['handle'], flush=True); continue
        pick = {m['name']: m['url'] for m in mk['urls']}
        srcs = []
        for key, label in (('default', 'flat'), ('Front', 'chair'), ('Product details', 'close-up')):
            url = pick.get(key)
            if not url: continue
            raw = fetch(url)
            if key == 'default' and mk['landscape']:   # art went in turned 90° CCW; turn the flat shot back upright
                im = Image.open(io.BytesIO(raw)).convert('RGB').transpose(Image.ROTATE_270)
                b = io.BytesIO(); im.save(b, 'JPEG', quality=90); raw = b.getvalue()
            fn = f"{x['sku'].lower()}-{label}.jpg"
            st = gql('mutation($i:[StagedUploadInput!]!){stagedUploadsCreate(input:$i){stagedTargets{url resourceUrl parameters{name value}} userErrors{message}}}',
                     {'i': [{'filename': fn, 'mimeType': 'image/jpeg', 'httpMethod': 'PUT', 'resource': 'IMAGE', 'fileSize': str(len(raw))}]})
            t = st['stagedUploadsCreate']['stagedTargets'][0]
            hdr = {q['name']: q['value'] for q in t['parameters']}; hdr.setdefault('Content-Type', 'image/jpeg')
            fetch(t['url'], data=raw, method='PUT', headers=hdr)
            srcs.append({'originalSource': t['resourceUrl'], 'mediaContentType': 'IMAGE', 'alt': f"{x['title']} — {label}"})
        if not APPLY: print('would add', x['handle'], len(srcs), flush=True); continue
        old = [m['id'] for m in p['media']['nodes']]
        d = gql('mutation($id:ID!,$m:[CreateMediaInput!]!){productCreateMedia(productId:$id, media:$m){media{id} mediaUserErrors{message}}}', {'id': p['id'], 'm': srcs})
        r = d and d['productCreateMedia']; ok = r and not r['mediaUserErrors']
        if ok and old:
            gql('mutation($id:ID!,$m:[ID!]!){productDeleteMedia(productId:$id, mediaIds:$m){deletedMediaIds mediaUserErrors{message}}}', {'id': p['id'], 'm': old})
        print('media' if ok else 'FAILED', x['handle'], len(srcs), '' if ok else r, flush=True)

if mode == 'activate':
    for x in L:
        p = find(x['handle'])
        if not p: print('missing', x['handle'], flush=True); continue
        if not APPLY: print('would activate', x['handle'], p['status'], flush=True); continue
        d = gql('mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{status} userErrors{message}}}',
                {'p': {'id': p['id'], 'status': 'ACTIVE', 'seo': {'description': x['seo']}}})
        g = gql('mutation($id:ID!,$i:[PublicationInput!]!){publishablePublish(id:$id, input:$i){userErrors{message}}}',
                {'id': p['id'], 'i': [{'publicationId': f'gid://shopify/Publication/{q}'} for q in PUBS]})
        print('active', x['handle'], d and d['productUpdate'], g and g['publishablePublish']['userErrors'], flush=True)

if mode == 'check':
    sync = sync_by_external(); bad = 0
    for x in L:
        p = find(x['handle'])
        sp = p and sync.get(str(p['legacyResourceId']))
        line = [x['sku'], p and p['status'], p and p['resourcePublicationsCount']['count'], p and len(p['media']['nodes'])]
        if sp:
            det = pf('GET', f"/sync/products/{sp['id']}")['result']; time.sleep(0.3)
            for sv in det['sync_variants']:
                f = [(y.get('status'), y.get('width'), y.get('height')) for y in sv.get('files', []) if y.get('type') == 'default']
                line += [sv.get('variant_id'), sv.get('synced'), sv.get('is_ignored'), f]
                if not sv.get('synced') or sv.get('is_ignored') or sv.get('variant_id') != x['variant_id'] or not f or f[0][0] != 'ok': bad += 1
        else: line += ['NOT IN PRINTFUL']; bad += 1
        print(*line, flush=True)
    print('\ncheck: problems', bad, 'of', len(L))

json.dump(OUT, open(os.path.join(ROOT, f'result-{mode}.json'), 'w'), indent=1)
print('done', mode, len(OUT))
