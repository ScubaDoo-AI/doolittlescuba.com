#!/usr/bin/env python3
"""Real side photos for the tees whose "side" photo repeated the front (29 Dec 2026, Eric: "Yes").

Printful returns the front picture for the right sleeve's placement, and tools/mockups_hd.py kept it. Its Right camera view is the real side.
tools/data/side_photos.json: photo name -> the plan it prints from, and its light photo's name in the shop.

  side_photos.py render OUT [limit]     Printful's Right view at 2000 px on the light ground -> OUT/<name>.jpg (nothing is written at Printful or Shopify)
The pictures are looked at, then light_swap.py "apply redo" puts them in place. Run: Actions, System audit, mode sides
"""
import io, json, os, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
LIST = os.path.join(HERE, 'data', 'side_photos.json')


def right(spec):
    """URL of the right side view, 2000 px, see-through ground."""
    import printful_read as PR
    if not spec.startswith('ci:'):
        ms = PR.mockup(spec + '?o=Right', width=2000, quiet=True)['mockups']
    else:                                                    # Certified-ish in any colour (tools/ci_any_mockups.py)
        import custom_tee as CT, printful_certifiedish as C
        _, code, slug = spec.split(':'); c = next(x for x in C.ANY['colours'] if x['slug'] == slug)
        files = [{'placement': f['type'], 'image_url': f['url'], 'position': f['position']} for f in C.any_files(code, c['ink'])]
        r = PR.post('/mockup-generator/create-task/586', {'variant_ids': [CT._variants()[(c['cc'], 'M')]], 'format': 'png', 'width': 2000, 'files': files, 'options': ['Right']})
        key = r['result']['task_key']; ms = None
        for _ in range(40):
            time.sleep(6); st = PR.get(f'/mockup-generator/task?task_key={key}').get('result', {})
            if st.get('status') == 'completed': ms = st['mockups']; break
            if st.get('status') == 'failed': break
        if not ms: raise RuntimeError('mockup task did not finish')
    u = {m['mockup_url'] for m in ms if '-right-' in m['mockup_url'].rsplit('/', 1)[-1]}
    if len(u) != 1: raise RuntimeError(f'{len(u)} right views')
    return u.pop()


def main():
    import cv2, numpy as np, light_pairs as P, mockups_hd as MH
    out = sys.argv[2]; os.makedirs(out, exist_ok=True); T = json.load(open(LIST)); todo = list(T)[:int(sys.argv[3]) if len(sys.argv) > 3 else None]
    P.wall(); lock = threading.Lock(); bad = []; total = len(todo)

    def work():
        while True:
            with lock:
                if not todo: return
                n = todo.pop(0)
            for k in range(3):
                try:
                    a = cv2.imdecode(np.frombuffer(MH.fetch(right(T[n]['spec'])), np.uint8), cv2.IMREAD_UNCHANGED)
                    if a.shape != (2000, 2000, 4): raise RuntimeError(str(a.shape))
                    cv2.imwrite(os.path.join(out, n + '.jpg'), P.compose(a[..., :3], a[..., 3]), [cv2.IMWRITE_JPEG_QUALITY, 92]); print(n, 'ok', flush=True); break
                except BaseException as e:
                    print(n, 'try', k + 1, str(e)[:160], flush=True); time.sleep(20)
            else: bad.append(n)
    ts = [threading.Thread(target=work) for _ in range(3)]; [t.start() for t in ts]; [t.join() for t in ts]
    print('made', total - len(bad), 'of', total, bad)
    if bad: sys.exit(1)


if __name__ == '__main__': main()
