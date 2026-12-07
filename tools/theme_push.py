#!/usr/bin/env python3
"""Push theme files from shopify-theme/ to a Shopify theme (default: the live one) through the Doolittle Order Bot app.
The chat connector can't write the published theme; the bot app can once it has the write_themes scope.

  tools/theme_push.py blocks/aquatic-personalize.liquid [more paths]   # dry run: shows what would change
  tools/theme_push.py --apply blocks/aquatic-personalize.liquid        # writes them
  --theme <numeric id>   another theme instead of the live (MAIN) one

JSON templates with a shopify-theme/patches/<path> file are patched in place (tab order etc.), not replaced.
Each file is compared with the theme's copy first and only changed files are sent. Before writing, the theme's current
copy is saved to theme-backups/<theme id>/<path> (an artifact of the run), so a change can be put back.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aquatic_order as AO

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'shopify-theme')
args = [a for a in sys.argv[1:]]
apply = '--apply' in args; args = [a for a in args if a != '--apply']
tid = None
if '--theme' in args:
    i = args.index('--theme'); tid = f'gid://shopify/OnlineStoreTheme/{int(args[i + 1])}'; del args[i:i + 2]
paths = args or sys.exit(__doc__)

if not tid:
    t = AO.shopify('{ themes(first: 1, roles: [MAIN]) { nodes { id name } } }')['themes']['nodes'][0]
    tid = t['id']; print('live theme:', t['name'], tid)
cur = AO.shopify('query($id: ID!, $f: [String!]) { theme(id: $id) { name files(first: 50, filenames: $f) { nodes { filename '
                 'body { ... on OnlineStoreThemeFileBodyText { content } } } } } }', {'id': tid, 'f': paths})['theme']
have = {n['filename']: (n.get('body') or {}).get('content') for n in cur['files']['nodes']}
def patched(old, patch):
    """JSON templates: apply shopify-theme/patches/<path> to the theme's live copy instead of replacing it, so edits made in
    the theme editor survive. Per section: 'add_blocks' (added only if missing), 'set_blocks' (replaced), 'remove_blocks' and 'block_order' (replaced).
    Template level: 'add_sections' (added only if missing), 'disable_sections' (kept, switched off), and 'order' (these first, in
    this order; sections not named keep their places after them)."""
    head = ''
    body = old
    if body.lstrip().startswith('/*'):
        end = body.index('*/') + 2; head, body = body[:end], body[end:]
    t = json.loads(body)
    for sid, sec in patch.get('add_sections', {}).items():
        t['sections'].setdefault(sid, sec)
    for sid in patch.get('disable_sections', []):
        if sid in t['sections']: t['sections'][sid]['disabled'] = True
    if 'order' in patch:
        missing = [x for x in patch['order'] if x not in t['sections']]
        if missing: sys.exit(f'unknown sections {missing}')
        t['order'] = patch['order'] + [x for x in t['order'] if x not in patch['order']]
    for sid, ch in patch.get('sections', {}).items():
        sec = t['sections'][sid]
        for bid, blk in ch.get('add_blocks', {}).items():
            sec.setdefault('blocks', {}).setdefault(bid, blk)
        for bid, blk in ch.get('set_blocks', {}).items():  # replaced outright (e.g. a tab pointed at another collection)
            sec.setdefault('blocks', {})[bid] = blk
        for bid in ch.get('remove_blocks', []):
            sec.get('blocks', {}).pop(bid, None)
            sec['block_order'] = [b for b in sec.get('block_order', []) if b != bid]
        if 'block_order' in ch:
            missing = [b for b in ch['block_order'] if b not in sec['blocks']]
            if missing: sys.exit(f'{sid}: unknown blocks {missing}')
            sec['block_order'] = ch['block_order'] + [b for b in sec['block_order'] if b not in ch['block_order']]
    return head + ('\n' if head else '') + json.dumps(t, indent=2, ensure_ascii=False) + '\n'

send = []
for p in paths:
    pp = os.path.join(ROOT, 'patches', p)
    old = have.get(p)
    if os.path.exists(pp):
        if old is None: sys.exit(f'{p}: no live copy to patch')
        new = patched(old, json.load(open(pp, encoding='utf-8')))
    else:
        new = open(os.path.join(ROOT, p), encoding='utf-8').read()
    if old == new: print('same     ', p); continue
    print('CHANGED  ' if old is not None else 'NEW      ', p, f'({len(old or "")} → {len(new)} chars)')
    if old is not None:
        bk = os.path.join('theme-backups', tid.rsplit('/', 1)[1], p); os.makedirs(os.path.dirname(bk), exist_ok=True)
        open(bk, 'w', encoding='utf-8').write(old)
    send.append({'filename': p, 'body': {'type': 'TEXT', 'value': new}})
if not send: sys.exit(0)
if not apply: print('dry run: add --apply to write'); sys.exit(0)
r = AO.shopify('mutation($id: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!) { themeFilesUpsert(themeId: $id, files: $files) '
               '{ upsertedThemeFiles { filename } userErrors { field message } } }', {'id': tid, 'files': send})['themeFilesUpsert']
if r['userErrors']: sys.exit('errors: ' + json.dumps(r['userErrors']))
print('written:', ', '.join(f['filename'] for f in r['upsertedThemeFiles']), '→', cur['name'])
