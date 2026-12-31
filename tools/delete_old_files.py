#!/usr/bin/env python3
"""Deletes for good the old files Eric approved on 31 Dec 2026 (tools/data/old_files_30dec.json, ids only). Dry unless "apply".
Right before deleting it asks Shopify which files nothing uses, and skips every listed file that is not among them. Logs counts and ids, no names.
Run: Actions, System audit, mode deletefiles, args "listings apply 1" and "listings apply" for the 40 archived listings, then "apply 50" for a first few files, then "apply".
The website's custom page loads 60 pictures of the dark tees straight from Shopify, and deleting a listing deletes pictures only it shows,
so those (keep_pictures) are taken off the listing first and stay in Files."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import system_audit as S
APPLY = 'apply' in sys.argv; LIM = next((int(a) for a in sys.argv[1:] if a.isdigit()), 10**9)
DATA = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/data/old_files_30dec.json')); LIST = DATA['files']


def gql(q, v=None):
    for k in range(6):
        try: return S.shopify(q, v)
        except SystemExit as e:
            if 'THROTTLED' not in str(e): raise
            time.sleep(4 * (k + 1))
    raise SystemExit('gave up')


def ids(query):
    out, a = set(), None
    while True:
        d = gql('query($a:String,$q:String){ files(first:250,after:$a,query:$q,sortKey:CREATED_AT){ pageInfo{hasNextPage endCursor} nodes{ id } } }', {'a': a, 'q': query})['files']
        out |= {n['id'] for n in d['nodes']}
        if not d['pageInfo']['hasNextPage']: return out
        a = d['pageInfo']['endCursor']


def listings():
    n = 0
    for p in DATA['listings'][:LIM]:
        d = gql('query($i:ID!){ product(id:$i){ status media(first:60){nodes{id}} } }', {'i': p})['product']
        if not d: print(p, 'already gone'); continue
        if d['status'] != 'ARCHIVED': print(p, 'is', d['status'], 'skipped'); continue
        have = {m['id'] for m in d['media']['nodes']}; keep = [i for i, v in DATA['keep_pictures'].items() if p in v and i in have]
        print(p, 'pictures', len(have), 'to keep', len(keep), flush=True)
        if not APPLY: continue
        if keep:
            r = gql('mutation($f:[FileUpdateInput!]!){ fileUpdate(files:$f){ files{id} userErrors{field message code} } }', {'f': [{'id': i, 'referencesToRemove': [p]} for i in keep]})['fileUpdate']
            if r['userErrors']: print('  not taken off, listing left alone', r['userErrors'][:2]); continue
            for _ in range(20):
                time.sleep(3); left = {m['id'] for m in gql('query($i:ID!){ product(id:$i){ media(first:60){nodes{id}} } }', {'i': p})['product']['media']['nodes']} & set(keep)
                if not left: break
            if left: print('  pictures still on it, listing left alone'); continue
        r = gql('mutation($i:ID!){ productDelete(input:{id:$i}){ deletedProductId userErrors{field message} } }', {'i': p})['productDelete']
        print('  deleted' if r['deletedProductId'] else r['userErrors'], flush=True); n += bool(r['deletedProductId'])
    time.sleep(10); ks = list(DATA['keep_pictures']); ok = []
    for k in range(0, len(ks), 50): ok += [x['id'] for x in gql('query($i:[ID!]!){ nodes(ids:$i){ ... on MediaImage{ id fileStatus } } }', {'i': ks[k:k + 50]})['nodes'] if x and x.get('fileStatus') == 'READY']
    print('listings deleted', n, 'pictures to keep', len(ks), 'still in Files', len(ok))


if 'listings' in sys.argv: listings(); raise SystemExit
here, none = ids(None), ids('used_in:none')
todo = [i for i in LIST if i in none]; skip = [i for i in LIST if i in here and i not in none]
print('listed', len(LIST), 'in Shopify', len(set(LIST) & here), 'all files', len(here), 'unused now', len(todo), 'skipped, in use', len(skip), skip[:100], flush=True)
rep = {'before': len(here), 'skipped': skip, 'deleted': [], 'errors': []}
todo = todo[:LIM]
if APPLY:
    for k in range(0, len(todo), 50):
        r = gql('mutation($i:[ID!]!){ fileDelete(fileIds:$i){ deletedFileIds userErrors{field message code} } }', {'i': todo[k:k + 50]})['fileDelete']
        rep['deleted'] += r['deletedFileIds'] or []
        if r['userErrors']: rep['errors'].append(r['userErrors']); print(k, r['userErrors'][:3], flush=True)
        if len(rep['errors']) > 5: break
    time.sleep(20); after = ids(None); left = set(LIST) & after
    rep.update(after=len(after), left=sorted(left), lost_not_listed=len(here - after - set(LIST)))
    print('deleted', len(rep['deleted']), 'files after', len(after), 'listed still there', len(left), 'gone but not listed', rep['lost_not_listed'])
os.makedirs('audit', exist_ok=True); json.dump(rep, open('audit/delete_old_files.json', 'w'))
