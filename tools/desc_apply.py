"""Apply reviewed product descriptions (tools/desc/plan.json) to Shopify.

Each entry: id, title, old_sha (sha256 of the descriptionHtml that was reviewed), new.
A product is only updated if its current descriptionHtml still matches old_sha,
so a description someone changed since the review is skipped, not overwritten.
Modes: dry (report only) | apply. Writes desc-report.json.
"""
import hashlib, json, sys, time
sys.path.insert(0, 'tools')
from store_seo_audit import gql

mode = sys.argv[1] if len(sys.argv) > 1 else 'dry'
plan = json.load(open('tools/desc/plan.json'))
Q = 'query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product{ id descriptionHtml } } }'
M = 'mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id descriptionHtml } userErrors{ field message } } }'
cur = {}
for i in range(0, len(plan), 50):
    ids = [e['id'] for e in plan[i:i+50]]
    for n in gql(Q, {'ids': ids})['nodes']:
        if n: cur[n['id']] = n['descriptionHtml']
rep = dict(mode=mode, updated=[], skipped_changed=[], missing=[], errors=[], already=[])
for e in plan:
    h = cur.get(e['id'])
    if h is None: rep['missing'].append(e['title']); continue
    if h == e['new']: rep['already'].append(e['title']); continue
    if hashlib.sha256(h.encode()).hexdigest() != e['old_sha']:
        rep['skipped_changed'].append(e['title']); continue
    if mode != 'apply':
        rep['updated'].append(e['title']); continue
    d, err = {}, None
    for attempt in range(4):
        try:
            d = gql(M, {'p': {'id': e['id'], 'descriptionHtml': e['new']}}).get('productUpdate') or {}
            err = None; break
        except BaseException as x:  # gql may sys.exit or raise HTTPError; retry, then record
            err = repr(x)[:300]; time.sleep(5 + attempt * 5)
    if err or d.get('userErrors') or not d.get('product'):
        rep['errors'].append([e['title'], err or d.get('userErrors')]); print('ERROR', e['title'], err or d.get('userErrors'), flush=True)
    else:
        rep['updated'].append(e['title'])
    time.sleep(0.25)
json.dump(rep, open('desc-report.json', 'w'), indent=1, ensure_ascii=False)
summary = {k: (len(v) if isinstance(v, list) else v) for k, v in rep.items()}
print(json.dumps(summary))
with open(__import__('os').environ.get('GITHUB_STEP_SUMMARY', '/dev/null'), 'a') as f:
    f.write('## Description apply\n\n' + '\n'.join(f'- {k}: {v}' for k, v in summary.items()) + '\n')
    for k in ('skipped_changed', 'missing', 'errors'):
        for t in rep[k][:30]: f.write(f'- {k}: {t}\n')
if rep['errors']: sys.exit(1)
