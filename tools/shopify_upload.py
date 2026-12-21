#!/usr/bin/env python3
"""Upload local files to Shopify Files from any chat or computer, with no saved key.

  tools/shopify_upload.py --out urls.json FILE [FILE ...]     uploads, then registers the files → urls.json {filename: CDN url}
  tools/shopify_upload.py --stage-only FILE [FILE ...]        uploads to Shopify's temporary storage only; nothing appears in
                                                              the store (use it to test the connection)

Needs `gh` signed in with push access to the repo, plus openssl and curl. It makes a throwaway key pair, has the "Shopify
stage files" job ask Shopify for upload slots, reads the job's encrypted answer from its log, uploads the files straight to
Shopify's storage, and has the same job register them. The private key exists only while this runs.
"""
import sys, os, json, gzip, base64, time, uuid, argparse, mimetypes, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor

REPO = 'repos/ScubaDoo-AI/doolittlescuba.com'
WF = f'{REPO}/actions/workflows/shopify-stage.yml'
MAX_LIST = 60000   # GitHub caps all workflow inputs together at 65,535 characters
MAX_FILE = 20 * 1024 * 1024   # Shopify Files limit for documents and images


def run(cmd, data=None):
    r = subprocess.run(cmd, input=data, capture_output=True)
    if r.returncode: sys.exit(f'{cmd[0]} {cmd[1] if len(cmd) > 1 else ""} failed: {r.stderr.decode()[:400]}')
    return r.stdout


def api(path, *args, data=None):
    out = run(['gh', 'api', path, *args], data)
    return json.loads(out) if out.strip() else None


def job(mode, items, tmp, ref):
    """Run the workflow on items and return its decrypted result."""
    pem = run(['openssl', 'pkey', '-in', f'{tmp}/key.pem', '-pubout'])
    lst = base64.b64encode(gzip.compress(json.dumps(items).encode())).decode()
    if len(lst) > MAX_LIST: sys.exit('too many files for one run; split them into smaller batches')
    tag = uuid.uuid4().hex[:12]
    api(f'{WF}/dispatches', '-X', 'POST', '--input', '-', data=json.dumps({'ref': ref, 'inputs': {
        'mode': mode, 'list_b64': lst, 'pubkey_b64': base64.b64encode(pem).decode(), 'tag': tag}}).encode())
    r, end = None, time.time() + 3600
    while time.time() < end:
        time.sleep(6)
        r = next((x for x in api(f'{WF}/runs?per_page=30')['workflow_runs'] if tag in x['display_title']), None)
        if r and r['status'] == 'completed': break
    else:
        sys.exit(f'{mode}: job did not finish in an hour (tag {tag})')
    print(f'{mode}: {r["html_url"]} {r["conclusion"]}', flush=True)
    if r['conclusion'] != 'success': sys.exit(1)
    jid = api(f'{REPO}/actions/runs/{r["id"]}/jobs')['jobs'][0]['id']
    # Lines read "<timestamp> STAGE-KEY <base64>". The echoed script also names the markers, so match the position.
    rows = [l.split(' ') for l in run(['gh', 'api', f'{REPO}/actions/jobs/{jid}/logs']).decode().splitlines()]
    get = lambda m: [x[2] for x in rows if len(x) == 3 and x[1] == m]
    keys, body = get('STAGE-KEY'), get('STAGE-DATA')
    if len(keys) != 1 or not body: sys.exit(f'{mode}: no result found in the job log')
    pw = run(['openssl', 'pkeyutl', '-decrypt', '-inkey', f'{tmp}/key.pem', '-pkeyopt', 'rsa_padding_mode:oaep'],
             base64.b64decode(keys[0])).decode()
    with open(f'{tmp}/pw', 'w') as f: f.write(pw)
    return json.loads(gzip.decompress(run(['openssl', 'enc', '-d', '-aes-256-cbc', '-pbkdf2', '-pass', f'file:{tmp}/pw'],
                                          base64.b64decode(''.join(body)))))


def upload(target, path):
    cmd = ['curl', '-sS', '--fail-with-body', '--retry', '3', '-m', '600']
    for k, v in target['parameters'].items(): cmd += ['--form-string', f'{k}={v}']
    run(cmd + ['-F', f'file=@"{path}"', target['url']])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='+'); ap.add_argument('--out'); ap.add_argument('--stage-only', action='store_true')
    ap.add_argument('--ref', default='main', help='branch whose copy of the job to run')
    a = ap.parse_args()
    if not a.stage_only and not a.out: ap.error('--out is required unless --stage-only')
    names = {os.path.basename(p): p for p in a.files}
    if len(names) != len(a.files): sys.exit('two files share a name')
    for p in a.files:
        if '"' in p or not 0 < os.path.getsize(p) <= MAX_FILE: sys.exit(f'{p}: empty, over 20 MB, or has a quote in its name')
    with tempfile.TemporaryDirectory() as tmp:
        run(['openssl', 'genpkey', '-algorithm', 'RSA', '-pkeyopt', 'rsa_keygen_bits:3072', '-out', f'{tmp}/key.pem'])
        targets = job('stage', [{'filename': n, 'size': os.path.getsize(p),
                                 'mime': mimetypes.guess_type(n)[0] or 'application/octet-stream'} for n, p in names.items()], tmp, a.ref)
        if {t['filename'] for t in targets} != set(names): sys.exit('upload slots do not match the files')
        with ThreadPoolExecutor(6) as ex: list(ex.map(lambda t: upload(t, names[t['filename']]), targets))
        print(f'uploaded {len(targets)} of {len(names)}', flush=True)
        if a.stage_only: return
        urls = job('create', [{'filename': t['filename'], 'resourceUrl': t['resourceUrl']} for t in targets], tmp, a.ref)
    with open(a.out, 'w') as f: json.dump(urls, f, indent=1)
    missing = sorted(set(names) - set(urls))
    print(f'{len(urls)} of {len(names)} in Shopify Files → {a.out}')
    if missing: sys.exit('not ready: ' + ', '.join(missing))


if __name__ == '__main__':
    main()
