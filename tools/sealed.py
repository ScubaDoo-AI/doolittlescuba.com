#!/usr/bin/env python3
"""Lists that must not be readable in this public repo (e.g. where unreleased print files are stored), sealed for the jobs.

  tools/sealed.py pubkey                 (CI) prints the public key to seal with; the private half is derived from PRINTKK_SECRET
  tools/sealed.py seal <pubkey> in out   (anywhere) seals a JSON file
Jobs call sealed.read(path): plain JSON files come back as they are.
"""
import os, sys, json, base64, hashlib
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

raw = lambda k: k.public_bytes(Encoding.Raw, PublicFormat.Raw)
mix = lambda shared, a, b: hashlib.sha256(b'ds-sealed-v1' + shared + a + b).digest()


def private():
    return X25519PrivateKey.from_private_bytes(hashlib.sha256(b'ds-sealed-key-v1' + os.environ['PRINTKK_SECRET'].encode()).digest())


def seal(pub, data):
    p = base64.b64decode(pub); e = X25519PrivateKey.generate(); ep = raw(e.public_key()); n = os.urandom(12)
    c = ChaCha20Poly1305(mix(e.exchange(X25519PublicKey.from_public_bytes(p)), ep, p)).encrypt(n, json.dumps(data).encode(), None)
    return {'sealed': base64.b64encode(ep + n + c).decode()}


def read(path):
    d = json.load(open(path))
    if not (isinstance(d, dict) and 'sealed' in d): return d
    b = base64.b64decode(d['sealed']); k = private()
    return json.loads(ChaCha20Poly1305(mix(k.exchange(X25519PublicKey.from_public_bytes(b[:32])), b[:32], raw(k.public_key()))).decrypt(b[32:44], b[44:], None))


if __name__ == '__main__':
    if sys.argv[1] == 'pubkey': print('SEAL-PUBKEY', base64.b64encode(raw(private().public_key())).decode())
    elif sys.argv[1] == 'seal': json.dump(seal(sys.argv[2], json.load(open(sys.argv[3]))), open(sys.argv[4], 'w'))
