#!/usr/bin/env python3
"""Add tags to PrintKK designs without changing their name, artwork or existing tags.
  tools/printkk_tags.py <plan.json> [N]    plan: [{code, name, old: [tags], add: [tags]}]; N = only the first N
Each design is read first and skipped unless its name and tags are as planned; read again after and compared field by field.
Needs PRINTKK_WRITE=1 (the PrintKK build job). Undo: send the plan's `old` tags back."""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import printkk as kk


def read(code):
    c, r = kk.call('GET', f'/api/v1/design/{code}')
    return (r.get('data') if c == 200 and isinstance(r, dict) else None) or {}


def one(m):
    try:
        want = m['old'] + [t for t in m['add'] if t not in m['old']]
        a = read(m['code'])
        if a.get('designName') != m['name']: return 'SKIPPED name differs: ' + str(a.get('designName'))
        if sorted(a.get('designTags') or []) == sorted(want): return 'ok already'
        if sorted(a.get('designTags') or []) != sorted(m['old']): return f"SKIPPED tags differ: {a.get('designTags')}"
        c, r = kk.call('PUT', f"/api/v1/design/{m['code']}", {'designName': m['name'], 'designTags': want})
        if c != 200: return f'FAILED {c} {str(r)[:300]}'
        b = read(m['code'])
        if sorted(b.get('designTags') or []) != sorted(want): return f"FAILED tags now {b.get('designTags')}"
        diff = [k for k in sorted(set(a) | set(b)) if k != 'designTags' and a.get(k) != b.get(k)]
        return 'ok' + (f' (also changed: {diff})' if diff else '')
    except Exception as e: return f'FAILED {e!r}'


if __name__ == '__main__':
    if os.environ.get('PRINTKK_WRITE') != '1': sys.exit('needs the PrintKK build job (writes to PrintKK)')
    plan = json.load(open(sys.argv[1], encoding='utf-8'))[:int(sys.argv[2]) if len(sys.argv) > 2 else None]
    res = []
    with ThreadPoolExecutor(4) as ex:
        for m, r in zip(plan, ex.map(one, plan)): res.append(r); print(m['code'], m['old'][0], m['add'], r, flush=True)
    bad = sum(not r.startswith('ok') for r in res); print('designs:', len(res), 'not done:', bad)
    sys.exit(bad > 0)
