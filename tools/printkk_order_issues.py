#!/usr/bin/env python3
"""One GitHub issue per PrintKK swim order that is ready to pay or needs a look (run by the Custom orders workflow).
Public repo: order numbers, sizes and counts only, no names or addresses."""
import json, subprocess, sys

reps = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else []
SAY = {'ready': 'ready to pay', 'held': 'HELD', 'check': 'CHECK on PrintKK'}
todo = [r for r in reps if r['status'] in SAY and not r.get('dry')]
if not todo: sys.exit(0)
have = subprocess.run(['gh', 'issue', 'list', '--state', 'all', '--limit', '300', '--search', 'PrintKK order in:title',
                       '--json', 'title', '--jq', '.[].title'], capture_output=True, text=True, check=True).stdout.splitlines()
for r in todo:
    title = f'PrintKK order {r["order"]}: {SAY[r["status"]]}'
    if title in have: continue
    body = [f'**{r["order"]}** · ' + ', '.join(f'{q} x {s}' for s, q in r['items'].items()), '']
    if r['status'] == 'ready':
        body += [f'PrintKK order **{r["printkk"]}** is made and unpaid. Its designs, sizes and quantities match the Shopify order.',
                 'Check that the order is still open in Shopify, then open it in PrintKK (Dashboard, Orders), check the address and shipping, and pay. '
                 'Tracking goes back to Shopify on its own.',
                 'If PrintKK also shows a "Pending Sync" copy of this order, leave that copy alone: paying it would buy the suits twice.']
    elif r['status'] == 'held':
        body += [f'Nothing was made at PrintKK: {r["reason"]}. The next run tries again. Check the order in Shopify admin.']
    else:
        body += [f'PrintKK may or may not have this order: {r["reason"]}.',
                 f'Look on PrintKK for an unpaid order with the remark "Shopify {r["order"]}" and compare it before paying. If there is none, '
                 'remove the tag printkk:sending from the order in Shopify and the next run sends it again.']
    subprocess.run(['gh', 'issue', 'create', '--title', title, '--body', '\n'.join(body)], check=True)
    print('opened:', title)
