#!/usr/bin/env python3
"""One GitHub issue per order the fraud gate cancelled or held (so Eric gets an email). Public repo: no names or addresses."""
import json, subprocess, sys
reps = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else []
todo = [r for r in reps if r.get('applied') and r['action'] in ('cancel', 'hold for review')]
if not todo: sys.exit(0)
have = subprocess.run(['gh', 'issue', 'list', '--state', 'all', '--limit', '300', '--search', 'Fraud gate in:title',
                       '--json', 'title', '--jq', '.[].title'], capture_output=True, text=True, check=True).stdout.splitlines()
for r in todo:
    title = f'Fraud gate {r["order"]}: ' + ('CANCELLED (high risk)' if r['action'] == 'cancel' else 'HELD for review (medium risk)')
    if title in have: continue
    body = [f'**{r["order"]}** · Shopify rated it **{r["risk"]}** risk.', '']
    if r.get('facts'): body += ['Shopify\'s reasons against it:'] + [f'- {f}' for f in r['facts']] + ['']
    if r['action'] == 'cancel':
        body += ['The order was cancelled, refunded to the original payment and restocked; the customer was emailed.',
                 'Nothing to do unless you know the buyer is genuine (then ask them to order again).']
    else:
        body += ['Nothing was sent to Printful. Open the order in Shopify admin and check the fraud analysis, the address check, '
                 'the email and the customer history.',
                 '- **Looks fine:** on the order, release the fulfillment hold. The next Custom orders run (within 15 minutes) sends it to Printful.',
                 '- **Does not add up:** cancel the order with a refund.',
                 'Any Gooten (blankets, pillows) part is already with Gooten, which waits 12 hours before production: cancel within 12 hours to stop it.']
    body += ['', 'Steps taken:'] + [f'- {s}' for s in r['steps']]
    subprocess.run(['gh', 'issue', 'create', '--title', title, '--body', '\n'.join(body)], check=True)
    print('opened:', title)
