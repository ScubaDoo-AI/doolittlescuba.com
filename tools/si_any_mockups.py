#!/usr/bin/env python3
"""Surface Interval, any colour (31 Dec 2026): Printful 2000 px mockups of each design on Chalky Mint (navy and red ink) and Red (white and navy ink),
front, back and right side, set on the shop's light ground → si-any/hd-<slug>-aquatic-<subset>-<aqua|red>-<view>-light.jpg. Read-only at Printful.

  PRINTFUL_TOKEN=… tools/si_any_mockups.py CODES     (S01,S02 … or letters; the print files are read from renders/si-any/ on this branch)
"""
import io, json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cv2, numpy as np
import printful_read as PR, mockups_hd as MH, printful_aquatic as PA, light_pairs as LP, custom_tee as CT
BASE = 'https://raw.githubusercontent.com/ScubaDoo-AI/doolittlescuba.com/c567766e9de87fae79152f1b4b8795b5a05aae50/renders/si-any/'
OUT = os.path.join(os.path.dirname(HERE), 'si-any'); os.makedirs(OUT, exist_ok=True)
V = CT._variants(); want = sys.argv[1].upper().split(',')


def light(b):
    a = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_UNCHANGED)
    if a.shape[2] != 4: raise RuntimeError('mockup has no transparency')
    LP.wall(a.shape[1], a.shape[0])
    return LP.compose(a[..., :3].copy(), ((a[..., 3] > 127) * 255).astype(np.uint8))


def one(j):
    d, slug, cc, k = j; stem = f'hd-{d["slug"]}-aquatic-{d["subset"]}-{slug}'
    if all(os.path.exists(f'{OUT}/{stem}-{v}-light.jpg') for v in ('front', 'back', 'side')): return True
    body = {'variant_ids': [V[(cc, 'M')]], 'format': 'png', 'width': 2000,
            'files': [{'placement': v, 'image_url': f'{BASE}AC-{d["code"]}_{k}_{v}.png', 'position': PA.AREA} for v in ('front', 'back')]}
    for n in range(8):
        try:
            r = PR._post('/mockup-generator/create-task/586', body); tk = (r.get('result') or {}).get('task_key') if isinstance(r.get('result'), dict) else None
            if not tk: raise RuntimeError(json.dumps(r)[:200])
            for _ in range(60):
                time.sleep(6); st = PR.get(f'/mockup-generator/task?task_key={tk}').get('result', {})
                if st.get('status') in ('completed', 'failed'): break
            urls = MH.pick(st)
            if sorted(urls) != ['back', 'front', 'side']: raise RuntimeError(f'views {sorted(urls)}')
            for v, u in urls.items(): cv2.imwrite(f'{OUT}/{stem}-{v}-light.jpg', light(MH.fetch(u)), [cv2.IMWRITE_JPEG_QUALITY, 92])
            print(stem, 'ok', flush=True); return True
        except (Exception, SystemExit) as e:
            print(stem, 'try', n + 1, repr(e)[:200], flush=True); time.sleep(65 if '429' in repr(e) else 10)
    return False


J = [(d, s, cc, k) for d in PA.D['designs'] if d['code'] in want or d['code'][0] in want for s, cc, k in (('aqua', 'Chalky Mint', 'A'), ('red', 'Red', 'C'))]
with ThreadPoolExecutor(2) as ex: ok = list(ex.map(one, J))
print(sum(ok), 'of', len(J)); sys.exit(0 if all(ok) else 1)
