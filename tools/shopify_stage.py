#!/usr/bin/env python3
"""Bulk Shopify Files uploads for files built outside Actions (21 Dec 2026, swim rebuild print files).

Both steps run in Actions ("Shopify stage files"), where the Shopify app credentials are. Call them through
tools/shopify_upload.py, which also does the upload in between:

  tools/shopify_stage.py stage LIST OUT     LIST = JSON [{filename, size, mime?}]. stagedUploadsCreate (POST, FILE) in chunks
                                            of 50 → OUT (JSON list of {filename, url, resourceUrl, parameters}).
  tools/shopify_stage.py create LIST OUT    LIST = JSON [{filename, resourceUrl}] (the uploads done). fileCreate (FILE) in
                                            chunks of 50, waits for READY → OUT (JSON {filename: CDN url}). Names are kept;
                                            an existing name gets a suffix, so the URL is read back, not guessed.
  tools/shopify_stage.py replace LIST OUT   LIST = JSON [{id, resourceUrl}] (media id, upload done). New content for pictures that
                                            exist (fileUpdate): place, name and alt text stay. OUT = {id: CDN url}.
"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import aquatic_order as AO

STAGE = '''mutation($input: [StagedUploadInput!]!) { stagedUploadsCreate(input: $input) {
  stagedTargets { url resourceUrl parameters { name value } } userErrors { field message } } }'''
CREATE = '''mutation($files: [FileCreateInput!]!) { fileCreate(files: $files) { files { id } userErrors { field message } } }'''
READ = '''query($ids: [ID!]!) { nodes(ids: $ids) { ... on GenericFile { id fileStatus url fileErrors { message } } } }'''


def stage(items):
    out = []
    for i in range(0, len(items), 50):
        part = items[i:i + 50]
        ins = [{'filename': it['filename'], 'mimeType': it.get('mime', 'application/pdf'), 'resource': 'FILE',
                'httpMethod': 'POST', 'fileSize': str(it['size'])} for it in part]
        r = AO.shopify(STAGE, {'input': ins})['stagedUploadsCreate']
        if r['userErrors']: sys.exit(f'stagedUploadsCreate: {r["userErrors"]}')
        for it, t in zip(part, r['stagedTargets']):
            out.append({'filename': it['filename'], 'url': t['url'], 'resourceUrl': t['resourceUrl'],
                        'parameters': {p['name']: p['value'] for p in t['parameters']}})
        print('staged', len(out), flush=True)
    return out


def create(items):
    urls = {}
    for i in range(0, len(items), 50):
        part = items[i:i + 50]
        r = AO.shopify(CREATE, {'files': [{'originalSource': it['resourceUrl'], 'contentType': 'FILE', 'filename': it['filename']}
                                          for it in part]})['fileCreate']
        if r['userErrors']: sys.exit(f'fileCreate: {r["userErrors"]}')
        ids = [f['id'] for f in r['files']]
        for _ in range(120):
            nodes = AO.shopify(READ, {'ids': ids})['nodes']
            if all(n and n['fileStatus'] in ('READY', 'FAILED') for n in nodes): break
            time.sleep(5)
        for it, n in zip(part, nodes):
            if n and n['fileStatus'] == 'READY': urls[it['filename']] = n['url'].split('?')[0]
            else: print('NOT READY', it['filename'], n, flush=True)
        print('created', len(urls), flush=True)
    return urls


UPDATE = 'mutation($f: [FileUpdateInput!]!) { fileUpdate(files: $f) { files { id } userErrors { field message } } }'
IMAGE = 'query($ids: [ID!]!) { nodes(ids: $ids) { ... on MediaImage { id fileStatus image { url } } } }'


def replace(items):
    done = {}
    for i in range(0, len(items), 25):
        part = items[i:i + 25]; ids = [it['id'] for it in part]
        r = AO.shopify(UPDATE, {'f': [{'id': it['id'], 'originalSource': it['resourceUrl']} for it in part]})['fileUpdate']
        if r['userErrors']: print('NOT REPLACED', ids, r['userErrors'], flush=True); continue
        for _ in range(60):
            time.sleep(4); nodes = AO.shopify(IMAGE, {'ids': ids})['nodes']
            if all(n and n['fileStatus'] in ('READY', 'FAILED') for n in nodes): break
        for n in nodes:
            if n and n['fileStatus'] == 'READY' and n['image']: done[n['id']] = n['image']['url']
            else: print('NOT READY', n, flush=True)
        print('replaced', len(done), flush=True)
    return done


if __name__ == '__main__':
    mode, src, dst = sys.argv[1:4]
    items = json.load(open(src))
    res = stage(items) if mode == 'stage' else create(items) if mode == 'create' else replace(items) if mode == 'replace' else sys.exit('mode: stage | create | replace')
    json.dump(res, open(dst, 'w'))
    print('done', len(res))
