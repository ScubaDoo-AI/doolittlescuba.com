#!/usr/bin/env python3
"""Add the face-free on-body photos to the Printful his & hers swim listings (Eric, 12 Dec 2026: "All approved add to
all standard stock and site products applicable"; rule of 11 Dec: people may be shown, faces may not).

The images are Printful's own model mockups (Women's / Women's 2 / Men's styles), cropped below the chin and set on the
store navy wallpaper (tools/dark_bg.py look). They sit in onbody/<suit type>/<product title>/<title> - on body
<front|back|side>.jpg on the onbody-assets branch.

Per product (found by title among the products tagged series:swim-pairs):
  - skipped if it already has an image whose alt text contains "on body" (safe to re-run)
  - the photos are uploaded (staged upload) and added with productCreateMedia, alt "<title>, worn (on body), <view>"
  - then the worn front is moved to the first position and the other worn views follow the flat mockups' front,
    so the listing leads with the suit being worn, like the PrintKK swim pieces.
Writes onbody-out/report.json (product, media ids, outcome).
"""
import glob, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import importlib.util as u
s = u.spec_from_file_location('aquatic_order', os.path.join(HERE, 'aquatic_order.py')); ao = u.module_from_spec(s); s.loader.exec_module(ao)

ROOT = sys.argv[1] if len(sys.argv) > 1 else 'onbody'
APPLY = '--apply' in sys.argv
OUT = "onbody-out"; os.makedirs(OUT, exist_ok=True)
VIEWS = ['front', 'back', 'side']

PQ = '''query($after: String) { products(first: 100, after: $after, query: "tag:'series:swim-pairs'") {
  pageInfo { hasNextPage endCursor } nodes { id title handle media(first: 30) { nodes { id alt } } } } }'''
STAGE = '''mutation($input: [StagedUploadInput!]!) { stagedUploadsCreate(input: $input) {
  stagedTargets { url resourceUrl parameters { name value } } userErrors { field message } } }'''
ADD = '''mutation($id: ID!, $media: [CreateMediaInput!]!) { productCreateMedia(productId: $id, media: $media) {
  media { id status } mediaUserErrors { field message } } }'''
REORDER = '''mutation($id: ID!, $moves: [MoveInput!]!) { productReorderMedia(id: $id, moves: $moves) {
  job { id } mediaUserErrors { field message } } }'''
MQ = '''query($id: ID!) { product(id: $id) { media(first: 30) { nodes { id alt status } } } }'''


def norm(t): return re.sub(r' +', ' ', re.sub(r'[^A-Za-z0-9 ._-]', '', t.replace('&', 'and'))).strip().lower()


def products():
    out, after = {}, None
    while True:
        d = ao.shopify(PQ, {'after': after})['products']
        for p in d['nodes']: out[norm(p['title'])] = p
        if not d['pageInfo']['hasNextPage']: return out
        after = d['pageInfo']['endCursor']


def upload(paths):
    ins = [{'filename': os.path.basename(p).replace(' ', '-'), 'mimeType': 'image/jpeg', 'httpMethod': 'POST',
            'resource': 'IMAGE', 'fileSize': str(os.path.getsize(p))} for p in paths]
    st = ao.shopify(STAGE, {'input': ins})['stagedUploadsCreate']
    if st['userErrors']: raise RuntimeError(st['userErrors'])
    urls = []
    for p, t in zip(paths, st['stagedTargets']):
        body, ctype = ao.multipart([(x['name'], x['value']) for x in t['parameters']], p)
        body = body.replace(b'Content-Type: image/png\r\n', b'Content-Type: image/jpeg\r\n', 1)
        code, r = ao.http('POST', t['url'], {'Content-Type': ctype}, raw=body)
        if code not in (200, 201, 204): raise RuntimeError(f'upload {p}: {code} {str(r)[:200]}')
        urls.append(t['resourceUrl'])
    return urls


def main():
    shop = products(); print('swim-pairs products in Shopify:', len(shop))
    dirs = sorted(d for d in glob.glob(f'{ROOT}/*/*') if os.path.isdir(d))
    rep = []
    for d in dirs:
        title = os.path.basename(d); p = shop.get(norm(title))
        if not p: rep.append({'title': title, 'outcome': 'no-product'}); print('NO PRODUCT', title); continue
        if any('on body' in (m.get('alt') or '') for m in p['media']['nodes'] if m):
            rep.append({'title': title, 'handle': p['handle'], 'outcome': 'already'}); continue
        files = [(v, f) for v in VIEWS for f in glob.glob(os.path.join(d, f'* - on body {v}.jpg'))]
        if not APPLY:
            rep.append({'title': title, 'handle': p['handle'], 'outcome': 'dry', 'views': [v for v, _ in files]}); continue
        try:
            urls = upload([f for _, f in files])
            media = [{'originalSource': u_, 'mediaContentType': 'IMAGE', 'alt': f'{p["title"]}, worn (on body), {v}'}
                     for (v, _), u_ in zip(files, urls)]
            r = ao.shopify(ADD, {'id': p['id'], 'media': media})['productCreateMedia']
            if r['mediaUserErrors']: raise RuntimeError(r['mediaUserErrors'])
            new = [m['id'] for m in r['media']]
            # order: worn front, flat front(s) as before, then worn back/side after the existing images
            old = [m['id'] for m in p['media']['nodes'] if m]
            order = [new[0]] + old + new[1:]
            moves = [{'id': mid, 'newPosition': str(i)} for i, mid in enumerate(order)]
            for _ in range(40):
                st = [m['status'] for m in ao.shopify(MQ, {'id': p['id']})['product']['media']['nodes'] if m['id'] in new]
                if all(x == 'READY' for x in st): break
                if any(x == 'FAILED' for x in st): raise RuntimeError('media processing FAILED')
                time.sleep(3)
            rr = ao.shopify(REORDER, {'id': p['id'], 'moves': moves})['productReorderMedia']
            if rr['mediaUserErrors']: raise RuntimeError(rr['mediaUserErrors'])
            rep.append({'title': title, 'handle': p['handle'], 'outcome': 'added', 'media': new})
            print('added', title, len(new))
        except Exception as e:
            rep.append({'title': title, 'handle': p['handle'], 'outcome': 'error', 'error': str(e)[:300]}); print('ERROR', title, e)
    json.dump(rep, open(f'{OUT}/report.json', 'w'), indent=1)
    from collections import Counter; print(Counter(r['outcome'] for r in rep))


if __name__ == '__main__':
    main()
