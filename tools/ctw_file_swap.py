#!/usr/bin/env python3
"""Replace the print files of the 112 DS-CTW coastal map beach towels at Printful (28 coasts x 2 looks, 36x72 and 30x60).

  keys    print the public key that the file addresses must be encrypted to
  check   list each towel's current print file (read only)
  apply   send the new file to each towel, or with --restore put back the file ids in tools/ctw_file_swap.json

The repo and its logs are public and the print files are private, so their (temporary) addresses arrive encrypted and are
never printed. The decryption key is derived from PRINTFUL_TOKEN and exists only inside the job.
Env: PRINTFUL_TOKEN, MODE, LIST (base64: 32-byte sender public key + openssl aes-256-cbc of gzipped {key: url}), ONLY.
"""
import os, sys, json, time, gzip, base64, hashlib, hmac, subprocess, tempfile, urllib.request, urllib.error

TOKEN, MODE = os.environ['PRINTFUL_TOKEN'], os.environ['MODE']
ONLY = set(filter(None, os.environ.get('ONLY', '').split(',')))
PLAN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ctw_file_swap.json')))
VARIANT = {'36': 22610, '30': 8874}
SIZE = {'36': (5700, 11100), '30': (4800, 9300)}


def openssl(*a, data=None):
    return subprocess.run(['openssl', *a], input=data, capture_output=True, check=True).stdout


def private_key(path):
    seed = hmac.new(TOKEN.encode(), b'ctw-file-swap x25519', hashlib.sha256).digest()
    with open(path, 'wb') as f: f.write(bytes.fromhex('302e020100300506032b656e04220420') + seed)


def addresses():
    raw = base64.b64decode(os.environ['LIST'])
    with tempfile.TemporaryDirectory() as t:
        private_key(f'{t}/k.der')
        with open(f'{t}/p.der', 'wb') as f: f.write(bytes.fromhex('302a300506032b656e032100') + raw[:32])
        shared = openssl('pkeyutl', '-derive', '-inkey', f'{t}/k.der', '-keyform', 'DER', '-peerkey', f'{t}/p.der', '-peerform', 'DER')
        with open(f'{t}/pw', 'w') as f: f.write(hashlib.sha256(shared).hexdigest())
        out = json.loads(gzip.decompress(openssl('enc', '-d', '-aes-256-cbc', '-pbkdf2', '-pass', f'file:{t}/pw', data=raw[32:])))
    for u in out.values(): print(f'::add-mask::{u}')
    return out


def api(method, path, body=None):
    for _ in range(6):
        req = urllib.request.Request('https://api.printful.com' + path, method=method,
                                     data=json.dumps(body).encode() if body is not None else None,
                                     headers={'Authorization': 'Bearer ' + TOKEN, 'X-PF-Store-Id': '18960047',
                                              'Content-Type': 'application/json', 'User-Agent': 'doolittlescuba-tools/1.0'})
        try:
            with urllib.request.urlopen(req, timeout=120) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 429: return {'code': e.code, 'error': e.read().decode()[:300]}
            time.sleep(40)
    return {'code': 429, 'error': 'rate limited'}


def show(f):
    return f"{f.get('id')} {f.get('filename')} {f.get('width')}x{f.get('height')} {f.get('status')}"


if MODE == 'keys':
    with tempfile.TemporaryDirectory() as t:
        private_key(f'{t}/k.der')
        print('PUBLIC-KEY', openssl('pkey', '-inform', 'DER', '-in', f'{t}/k.der', '-pubout', '-outform', 'DER')[-32:].hex())
    sys.exit()

restore = '--restore' in sys.argv
urls = addresses() if MODE == 'apply' and not restore else {}
bad, done, new = [], 0, 0
for key, p in PLAN.items():
    if ONLY and key not in ONLY: continue
    size = key[-2:]
    r = api('GET', f"/sync/variant/{p['sync_variant']}"); time.sleep(0.4)
    sv = r.get('result', {}).get('sync_variant') or r.get('result', {})
    if sv.get('variant_id') != VARIANT[size]: bad.append(key); print('NOT AS EXPECTED', key, str(r)[:200], flush=True); continue
    cur = [f for f in sv.get('files', []) if f.get('type') == 'default']
    if MODE == 'check':
        f = cur[0] if len(cur) == 1 else {}
        ok = (f.get('width'), f.get('height')) == SIZE[size] and f.get('status') == 'ok'
        changed = f.get('id') != p['old_file']; new += changed
        if not ok or not sv.get('synced') or sv.get('is_ignored'): bad.append(key)
        print(key, 'new' if changed else 'old', 'synced' if sv.get('synced') else 'NOT SYNCED', [show(f) for f in cur], flush=True)
        continue
    if not restore and key not in urls: bad.append(key); print('no file for', key); continue
    r = api('PUT', f"/sync/variant/{p['sync_variant']}",
            {'files': [{'type': 'default', 'id': p['old_file']} if restore else {'type': 'default', 'url': urls[key]}]}); time.sleep(0.6)
    if 'result' in r: done += 1; print('ok', key, flush=True)
    else: bad.append(key); print('FAILED', key, str(r)[:300], flush=True)
print(f'\n{MODE}: {done} sent, {new} with a new file, {len(bad)} problems', bad)
sys.exit(bool(bad))
