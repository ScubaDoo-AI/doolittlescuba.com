#!/usr/bin/env python3
"""Read files from a Shopify theme (default: the live one) into theme-pull/<path>. Read-only: nothing is written to Shopify.
Used to bring another copy of the theme (the chat connector's working copy, the repo) in line with what is live.

  tools/theme_pull.py templates/product.json locales/en.default.json
  --theme <numeric id>   another theme instead of the live (MAIN) one
"""
import os, sys, base64, hashlib, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aquatic_order as AO

args = sys.argv[1:]
tid = None
if '--theme' in args:
    i = args.index('--theme'); tid = f'gid://shopify/OnlineStoreTheme/{int(args[i + 1])}'; del args[i:i + 2]
paths = args or sys.exit(__doc__)
if not tid:
    t = AO.shopify('{ themes(first: 1, roles: [MAIN]) { nodes { id name } } }')['themes']['nodes'][0]
    tid = t['id']; print('live theme:', t['name'], tid)
Q = ('query($id: ID!, $f: [String!]) { theme(id: $id) { files(first: 50, filenames: $f) { nodes { filename checksumMd5 size body { '
     '... on OnlineStoreThemeFileBodyText { content } ... on OnlineStoreThemeFileBodyBase64 { contentBase64 } '
     '... on OnlineStoreThemeFileBodyUrl { url } } } } } }')
got = {n['filename']: n for n in AO.shopify(Q, {'id': tid, 'f': paths})['theme']['files']['nodes']}
bad = 0
for p in paths:
    n = got.get(p)
    if not n: print('MISSING  ', p); bad += 1; continue
    b = n.get('body') or {}
    if 'content' in b: data = b['content'].encode('utf-8')
    elif 'contentBase64' in b: data = base64.b64decode(b['contentBase64'])
    elif 'url' in b: data = urllib.request.urlopen(b['url'], timeout=60).read()
    else: print('NO BODY  ', p); bad += 1; continue
    out = os.path.join('theme-pull', p); os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'wb').write(data)
    md5 = hashlib.md5(data).hexdigest()
    print('ok       ' if md5 == n['checksumMd5'] else 'MD5 DIFF ', p, len(data), 'bytes', md5, '(Shopify', n['checksumMd5'] + ')')
sys.exit(1 if bad else 0)
