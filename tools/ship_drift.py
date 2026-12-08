"""Reads the three shipping reports and says what differs from the plan; opens, updates or closes one GitHub issue.
  python tools/ship_drift.py <mode>     (run by .github/workflows/ship-units.yml after the three jobs)
"""
import json, os, subprocess, sys
mode = sys.argv[1] if len(sys.argv) > 1 else 'check'
TITLE = 'Shipping rates differ from the plan'
load = lambda f: json.load(open(f)) if os.path.isfile(f) else None
lines, errors = [], []
a = load('ship-apparel-report.json')
if a is None: errors.append('ship_apparel.py wrote no report')
else:
    for d in a.get('drift', []): lines.append('- Tees + jackets: `' + json.dumps(d) + '`')
    for k in ('errors',):
        if a.get(k): errors.append('ship_apparel: ' + json.dumps(a[k])[:500])
u = load('ship-units-report.json')
if u is None: errors.append('ship_units.py wrote no report')
else:
    for p in u:
        for d in p.get('drift', []):
            if 'live' in d:
                w = d['want']; bad = [f'{i + 1} item(s): ${l} (should be ${w[i]})' for i, l in enumerate(d['live']) if i < len(w) and l != w[i]]
                if len(d['live']) != len(w): bad.append(f'{len(d["live"])} bands live, {len(w)} planned')
                lines.append(f'- {p["profile"]}: ' + '; '.join(bad or ['prices in a different order']))
            else: lines.append(f'- {p["profile"]}: `' + json.dumps(d) + '`')
        if p.get('errors'): errors.append(f'{p["profile"]}: ' + json.dumps(p['errors'])[:500])
c = load('ship-credits-report.json')
if c is None: errors.append('ship_credits.py wrote no report')
else:
    for r in c:
        if r.get('drift'): lines.append(f'- Credit "{r["credit"]}": ${r["live"]} (should be ${r["want"]})')
        if r.get('error'): errors.append(f'credit "{r["credit"]}": {r["error"]}')
    if any(r.get('skipped') for r in c): print('credits not checked: the app has no discount access')
fixed = mode in ('auto', 'apply')
print('\n'.join(lines) or 'no drift'); print('\n'.join(errors))
if not os.environ.get('GH_TOKEN') or mode == 'dry': sys.exit(0)
gh = lambda *a: subprocess.run(['gh', *a], capture_output=True, text=True)
num = (gh('issue', 'list', '--state', 'open', '--search', f'"{TITLE}" in:title', '--json', 'number', '-q', '.[0].number').stdout or '').strip()
if lines or errors:
    body = ('The daily shipping check found live US rates that are not what `tools/ship_units.py` / `tools/ship_apparel.py` plan.\n\n'
            + ('**Found**\n' + '\n'.join(lines) + '\n\n' if lines else '')
            + ('**Errors**\n' + '\n'.join('- ' + e for e in errors) + '\n\n' if errors else '')
            + ('These were rewritten to the plan in this run; the next run confirms.' if fixed and not errors else
               'Nothing was changed. To put the planned rates back: Actions → Shipping per item → Run workflow → mode **auto**.'))
    if num: gh('issue', 'comment', num, '--body', body)
    else: gh('issue', 'create', '--title', TITLE, '--body', body)
elif num:
    gh('issue', 'close', num, '--comment', 'Checked again: every rate and credit matches the plan.')
