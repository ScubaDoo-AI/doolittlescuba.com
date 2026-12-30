#!/usr/bin/env python3
"""Put the full-size light photos (tools/light_full.py) on the listings in place of the navy ones (28 Dec 2026, Eric: "Swap them all").

Only photos named in tools/data/light_full.json (looked at one by one) are touched. The new photo takes the navy one's place, words and sizes;
the navy file comes off the listing but stays in Shopify Files. A rerun skips what is done.

tools/data/light_match.json lists the second round (cream, white, grey and navy photos made by tools/light_ground.py; Eric: "All images on generic
backgrounds, not scenes, should match"); its kinds are swim, white, navy, plain, card and file.

  light_swap.py dry|apply [limit|kind ...|handle ...]      light_swap.py undo REPORT.json      Run: Actions, System audit, mode lightswap
"""
import json, os, re, sys, threading, time, urllib.request, uuid
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.makedirs('audit', exist_ok=True)
import system_audit as S

OK = json.load(open(os.path.join(HERE, 'data', 'light_full.json')))          # photo name -> kind of product
HOW = json.load(open(os.path.join(HERE, 'data', 'light_match.json')))        # photo name -> how light_ground.py makes it light
OK.update({k: v.split(':')[0].replace('cream', 'swim') for k, v in HOW.items()})
MEDIA = 'media(first: 100) { nodes { id alt status ... on MediaImage { image { url } } } } variants(first: 100) { nodes { id media(first: 5) { nodes { id } } } }'
FILE = 'https://cdn.shopify.com/s/files/1/0787/3350/8794/files/'
REDO = re.compile(r'(?<=_[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})-light$')
Q = 'query($a: String) { products(first: 10, after: $a, query: "status:active") { nodes { id handle %s } pageInfo { hasNextPage endCursor } } }' % MEDIA
ONE = 'query($i: ID!) { product(id: $i) { %s } }' % MEDIA
STAGE = 'mutation($f: [StagedUploadInput!]!) { stagedUploadsCreate(input: $f) { stagedTargets { url resourceUrl parameters { name value } } userErrors { message } } }'
MAKE = 'mutation($f: [FileCreateInput!]!) { fileCreate(files: $f) { files { id } userErrors { message } } }'
READY = 'query($i: [ID!]!) { nodes(ids: $i) { ... on MediaImage { id fileStatus } } }'
FILES = 'mutation($f: [FileUpdateInput!]!) { fileUpdate(files: $f) { userErrors { field message } } }'
SETV = 'mutation($p: ID!, $v: [ProductVariantsBulkInput!]!) { productVariantsBulkUpdate(productId: $p, variants: $v) { userErrors { field message } } }'
ORDER = 'mutation($p: ID!, $m: [MoveInput!]!) { productReorderMedia(id: $p, moves: $m) { mediaUserErrors { message } } }'


def gql(q, v=None):
    r = None
    for k in range(8):
        code, r = S.http('POST', f'https://{S.SHOP}/admin/api/{S.API_VER}/graphql.json', {'X-Shopify-Access-Token': TOK, 'Content-Type': 'application/json'}, {'query': q, 'variables': v or {}})
        if code == 200 and isinstance(r, dict) and not r.get('errors'):
            for x in r['data'].values():
                e = isinstance(x, dict) and (x.get('userErrors') or x.get('mediaUserErrors'))
                if e: raise RuntimeError(str(e)[:300])
            return r['data']
        if 'ACCESS_DENIED' in str(r): break
        time.sleep(2 * (k + 1))
    raise RuntimeError(str(r)[:300])


def stem(url): return os.path.splitext(url.split('?')[0].rsplit('/', 1)[-1])[0]


def plan(p):
    m = [x for x in p['media']['nodes'] if x.get('image')]
    old = [{'id': x['id'], 'alt': x['alt'] or '', 'url': x['image']['url'], 'stem': stem(x['image']['url'])} for x in m if stem(x['image']['url']) in OK]
    ids = {x['id'] for x in old}
    return {'id': p['id'], 'handle': p['handle'], 'old': old, 'order': [x['id'] for x in p['media']['nodes']],
            'variants': [[v['id'], x['id']] for v in p['variants']['nodes'] for x in v['media']['nodes'][:1] if x['id'] in ids]}


def upload(name, b):
    t = gql(STAGE, {'f': [{'filename': name, 'mimeType': 'image/jpeg', 'httpMethod': 'POST', 'resource': 'IMAGE', 'fileSize': str(len(b))}]})['stagedUploadsCreate']['stagedTargets'][0]
    bd = uuid.uuid4().hex
    body = b''.join(f'--{bd}\r\nContent-Disposition: form-data; name="{x["name"]}"\r\n\r\n{x["value"]}\r\n'.encode() for x in t['parameters'])
    body += f'--{bd}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\nContent-Type: image/jpeg\r\n\r\n'.encode() + b + f'\r\n--{bd}--\r\n'.encode()
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(t['url'], data=body, method='POST', headers={'Content-Type': f'multipart/form-data; boundary={bd}'}), timeout=120): return t['resourceUrl']
        except Exception:
            if k == 3: raise
            time.sleep(3 * (k + 1))


AGAIN = {}
SIDES = os.path.join(HERE, '..', 'audit_sides')          # pictures made by tools/side_photos.py


def sides(run):
    """The looked-at pictures of a finished `sides` run, from its artifact."""
    import io, subprocess, zipfile
    R = os.environ['GITHUB_REPOSITORY']
    a = [x for x in json.loads(subprocess.check_output(['gh', 'api', f'repos/{R}/actions/runs/{int(run)}/artifacts']))['artifacts'] if x['name'] == 'system-audit'][0]
    z = zipfile.ZipFile(io.BytesIO(subprocess.check_output(['gh', 'api', f'repos/{R}/actions/artifacts/{a["id"]}/zip'])))
    os.makedirs(SIDES, exist_ok=True)
    for n in z.namelist():
        if n.startswith('sides/') and n.endswith('.jpg'): open(os.path.join(SIDES, os.path.basename(n)), 'wb').write(z.read(n))


made, locks, guard = {}, {}, threading.Lock()


def light(x):
    """The light photo's file id for one navy photo. Made once, even when several listings share the photo."""
    with guard: lk = locks.setdefault(x['id'], threading.Lock())
    with lk:
        if x['id'] not in made:
            import cv2, light_full as F, light_pairs as P
            name = x['stem']                                 # a light photo named in the list is a poor first try, made again from the navy one
            if REDO.search(name): name = REDO.sub('', name)
            if x['stem'] in AGAIN:                           # already light, made again (light_redo.json: from:<navy file>, patch:<opening> or file:<side photo>)
                how, what = AGAIN[x['stem']].split(':', 1); name = re.sub(r'-light(_[0-9a-f-]{36})?$', '', x['stem'])
                if how == 'patch': im = P.patch(F.fetch(x['url']), what)
                elif how == 'file': im = cv2.imread(os.path.join(SIDES, what)); assert im is not None and im.shape == (2000, 2000, 3), what
                else:
                    g = os.path.splitext(what)[0]; im = P.make(g, lambda s: F.fetch(f'{FILE}{s}.jpg')) if g in P.table() else P.single(g, F.fetch(FILE + what)); name = g
            elif x['stem'] in HOW:
                import light_ground as G
                name = re.sub(r'[-_]light$', '', name); im = G.build(x['stem'], HOW[x['stem']], lambda: F.fetch(x['url']))
            elif name in P.table(): im = P.make(name, lambda s: F.fetch(f'{FILE}{s}.jpg'))
            elif name in P.shared(): im = P.single(name, F.fetch(x['url']))
            else: im = F.make(F.fetch(x['url']), F.copy(name), OK[x['stem']])
            if im is None: raise RuntimeError(f'{x["stem"]}: shapes differ')
            src = upload(name + '-light.jpg', cv2.imencode('.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tobytes())
            i = gql(MAKE, {'f': [{'originalSource': src, 'contentType': 'IMAGE', 'alt': x['alt'], 'duplicateResolutionMode': 'APPEND_UUID'}]})['fileCreate']['files'][0]['id']
            for _ in range(60):
                time.sleep(2); st = (gql(READY, {'i': [i]})['nodes'][0] or {}).get('fileStatus')
                if st == 'READY': break
                if st == 'FAILED': raise RuntimeError(f'{x["stem"]}: Shopify refused the file')
            else: raise RuntimeError(f'{x["stem"]}: not ready')
            made[x['id']] = i
        return made[x['id']]


def state(pid):
    d = gql(ONE, {'i': pid})['product']
    return [m['id'] for m in d['media']['nodes']], {v['id']: [m['id'] for m in v['media']['nodes']] for v in d['variants']['nodes']}


def until(pid, good, what):
    for _ in range(15):
        ids, vs = state(pid)
        if good(ids, vs): return
        time.sleep(2)
    raise RuntimeError(what)


def apply(r):
    new = {x['id']: light(x) for x in r['old']}; r['new'] = new
    want = [new.get(i, i) for i in r['order']]
    gql(FILES, {'f': [{'id': n, 'referencesToAdd': [r['id']]} for n in new.values()]})
    until(r['id'], lambda ids, vs: set(new.values()) <= set(ids), 'new photos not on the listing')
    if r['variants']: gql(SETV, {'p': r['id'], 'v': [{'id': v, 'mediaId': new[m]} for v, m in r['variants']]})
    gql(ORDER, {'p': r['id'], 'm': [{'id': i, 'newPosition': str(k)} for k, i in enumerate(want)]})
    until(r['id'], lambda ids, vs: ids[:len(want)] == want, 'order not as planned')
    gql(FILES, {'f': [{'id': o, 'referencesToRemove': [r['id']]} for o in new]})
    until(r['id'], lambda ids, vs: ids == want and all(vs[v][:1] == [new[m]] for v, m in r['variants']), 'listing not as planned')
    r['ok'] = True


def undo(r):
    new = r['new']
    gql(FILES, {'f': [{'id': o, 'referencesToAdd': [r['id']]} for o in new]})
    until(r['id'], lambda ids, vs: set(new) <= set(ids), 'old photos not back')
    if r['variants']: gql(SETV, {'p': r['id'], 'v': [{'id': v, 'mediaId': m} for v, m in r['variants']]})
    gql(ORDER, {'p': r['id'], 'm': [{'id': i, 'newPosition': str(k)} for k, i in enumerate(r['order'])]})
    gql(FILES, {'f': [{'id': n, 'referencesToRemove': [r['id']]} for n in new.values()]})


def main():
    mode, args = sys.argv[1], sys.argv[2:]; start = time.time()
    if mode == 'undo':
        for r in json.load(open(args[0])):
            if r.get('ok'): undo(r)
        return
    if 'redo' in args:                                       # only the light photos listed in light_redo.json, each made again
        args.remove('redo'); AGAIN.update(json.load(open(os.path.join(HERE, 'data', 'light_redo.json')))); OK.clear()
        if AGAIN.get('run'): sides(AGAIN.pop('run'))
        OK.update({k: 'redo' for k in AGAIN})
    rows, a = [], None
    while True:
        d = gql(Q, {'a': a})['products']; rows += [plan(p) for p in d['nodes']]; a = d['pageInfo']['endCursor']
        if not d['pageInfo']['hasNextPage']: break
    rows = [r for r in rows if r['old']]
    kinds = set(args) & set(OK.values())
    if kinds: rows = [r for r in rows if any(OK[x['stem']] in kinds for x in r['old'])]
    elif args: rows = rows[:int(args[0])] if args[0].isdigit() else [r for r in rows if r['handle'] in args]
    print(mode, len(rows), 'listings,', sum(len(r['old']) for r in rows), 'photos,', sum(len(r['variants']) for r in rows), 'size pictures', flush=True)
    todo, n = list(rows), [0]

    def work():
        while True:
            with guard:
                if not todo or time.time() - start > 9000: return
                r = todo.pop(0)
            try: apply(r)
            except BaseException as e: r['error'] = str(e)[:300]; print(r['handle'], r['error'], flush=True)
            with guard:
                n[0] += 1
                if n[0] % 50 == 0: print(n[0], int(time.time() - start), 's', flush=True); json.dump(rows, open('audit/light_swap.json', 'w'))

    if mode == 'apply':
        ts = [threading.Thread(target=work) for _ in range(8)]; [t.start() for t in ts]; [t.join() for t in ts]
        bad = [r['handle'] for r in rows if not r.get('ok')]; print('done', len(rows) - len(bad), 'not ok', len(bad), bad[:20])
    json.dump(rows, open('audit/light_swap.json', 'w'))
    if mode == 'apply' and bad: sys.exit(1)


if __name__ == '__main__':
    TOK = S.shopify_token()
    main()
