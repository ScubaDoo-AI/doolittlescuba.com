#!/usr/bin/env python3
"""Rash guard shop photos with the left sleeve art 1.5 in higher (29 Dec 2026). Printful's old and new sleeve pictures (rg_sleeve_mocks.py) line up with
the shop's photos pixel for pixel, so only the changed part of the sleeve is replaced; ground, body and shadows stay as they are.
  rg_sleeve_photos.py dry|apply MOCKS_DIR LEFT_DIR [KEY ...]     the listings: new photo in the old one's place, words and sizes (light_swap.py does the swap; its undo works)
LEFT_DIR holds the youth and kids' left side views, rendered on their own. List: tools/data/rg_sleeve_photos.json (photo name: product, place, view)."""
import json, os, re, sys, time
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
LIST = json.load(open(os.path.join(HERE, 'data', 'rg_sleeve_photos.json')))
K=np.ones((3,3),np.uint8)
def near(img,src):
    'every pixel takes the colour of the nearest pixel in src'
    _,lab=cv2.distanceTransformWithLabels((~src).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    lut=np.zeros((lab.max()+1,3),np.float32); lut[lab[src]]=img[src]; return lut[lab]
def edit(live,old,new,thr=14):
    """New sleeve pixels from Printful's new picture, toned to the shop photo; only where Printful's old and new pictures differ."""
    L,O,N=(x.astype(np.float32) for x in(live,old,new)); d=np.abs(N-O).max(2)
    core=cv2.morphologyEx((cv2.GaussianBlur(d,(3,3),0)>thr).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5)))
    n,l,s,_=cv2.connectedComponentsWithStats(core); keep=np.isin(l,[i for i in range(1,n) if s[i,4]>=12])
    # pixels that changed or lie near a change
    w=cv2.GaussianBlur(cv2.dilate(keep.astype(np.float32),np.ones((9,9))),(5,5),0)[...,None]
    # fabric = not the white ground in either picture, with the white flag filled in, away from the edge
    sil=(((255-O).max(2)>45)|((255-N).max(2)>45)).astype(np.uint8); sil=cv2.morphologyEx(sil,cv2.MORPH_CLOSE,np.ones((7,7))); sil=cv2.medianBlur(sil,5)
    inner=cv2.erode(sil,K,iterations=2)>0
    D=L-O; ok=inner&(np.abs(D).max(2)<40)&(d<=thr)                         # tone offset, read from unchanged fabric
    m=ok.astype(np.float32); num=cv2.GaussianBlur(D*m[...,None],(0,0),9); den=cv2.GaussianBlur(m,(0,0),9)
    T=num/np.maximum(den,1e-3)[...,None]; T[den<1e-3]=0
    inside=N+T
    # edge band: how much garment each live pixel holds, then the new fabric colour laid over the live ground with it
    out=cv2.dilate(sil,K,iterations=2)==0
    Fo,Fn,B=near(L,inner),near(inside,inner),near(L,out)
    v=Fo-B; q=(v*v).sum(2); a=((L-B)*v).sum(2)/np.maximum(q,1)
    G=lambda m:cv2.GaussianBlur(m.astype(np.float32),(3,3),0); soft=G(sil)
    a=np.where(q<70**2,soft,a); a=np.clip(cv2.GaussianBlur(a.astype(np.float32),(3,3),.6),G(cv2.erode(sil,K)),G(cv2.dilate(sil,K)))[...,None]
    edge=a*Fn+(1-a)*B
    ow=cv2.GaussianBlur(inner.astype(np.float32),(3,3),0)[...,None]
    r=inside*ow+edge*(1-ow)
    return np.clip(L*(1-w)+w*r,0,255).round().astype(np.uint8), int(keep.sum())


def picture(name, live, mocks, left):
    k, _, v = LIST[name]; d, v = (left, '-main') if v == 'LEFT' else (mocks, v)
    o, n = (cv2.imread(os.path.join(d, f'{k}_{t}__{v}.jpg')) for t in ('old', 'new'))
    if o is None or n is None or not o.shape == n.shape == live.shape: raise RuntimeError(f'{name}: Printful picture missing')
    im, px = edit(live, o, n)
    if not 1000 < px < 20000: raise RuntimeError(f'{name}: {px} pixels changed')
    return im


def main():
    import threading, light_swap as W, light_full as F, system_audit as S
    mode, mocks, left, only = sys.argv[1], sys.argv[2], sys.argv[3], [k for a in sys.argv[4:] for k in a.split(',') if k]
    W.TOK = S.shopify_token(); W.OK = {k: 'sleeve' for k, v in LIST.items() if not only or v[0] in only}; pics = {}

    def new_file(x):
        name = re.sub('-light$', '', x['stem']) + '-up-light.jpg'
        src = W.upload(name, cv2.imencode('.jpg', pics[x['id']], [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tobytes())
        i = W.gql(W.MAKE, {'f': [{'originalSource': src, 'contentType': 'IMAGE', 'alt': x['alt'], 'duplicateResolutionMode': 'APPEND_UUID'}]})['fileCreate']['files'][0]['id']
        for _ in range(60):
            time.sleep(2); st = (W.gql(W.READY, {'i': [i]})['nodes'][0] or {}).get('fileStatus')
            if st == 'READY': return i
            if st == 'FAILED': break
        raise RuntimeError(f'{name}: not ready')
    W.light = new_file; rows, a = [], None
    while True:
        d = W.gql(W.Q, {'a': a})['products']; rows += [W.plan(p) for p in d['nodes']]; a = d['pageInfo']['endCursor']
        if not d['pageInfo']['hasNextPage']: break
    rows = [r for r in rows if r['old']]; print(mode, len(rows), 'listings,', sum(len(r['old']) for r in rows), 'photos', flush=True)
    todo, lock, start = list(rows), threading.Lock(), time.time(); os.makedirs('audit/pictures', exist_ok=True)

    def work():
        while True:
            with lock:
                if not todo or time.time() - start > 6000: return
                r = todo.pop(0)
            try:
                for x in r['old']: pics[x['id']] = picture(x['stem'], F.fetch(x['url']), mocks, left)      # every picture first, then the listing
                for x in r['old']: cv2.imwrite(f"audit/pictures/{x['stem']}.png", pics[x['id']])
                if mode == 'apply': W.apply(r)
                r['made'] = True
            except BaseException as e: r['error'] = str(e)[:300]; print(r['handle'], r['error'], flush=True)
            for x in r['old']: pics.pop(x['id'], None)
            with lock: json.dump(rows, open('audit/rg_sleeve_photos.json', 'w'))
    ts = [threading.Thread(target=work) for _ in range(6)]; [t.start() for t in ts]; [t.join() for t in ts]
    json.dump(rows, open('audit/rg_sleeve_photos.json', 'w'))
    bad = [r['handle'] for r in rows if not r.get('ok' if mode == 'apply' else 'made')]; print('done', len(rows) - len(bad), 'not ok', len(bad), bad[:20])
    if bad: sys.exit(1)


if __name__ == '__main__': main()
