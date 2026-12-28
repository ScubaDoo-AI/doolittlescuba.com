"""Put a released listing on every sales channel (Eric, 28 Dec 2026: future Coming soon releases go to every channel automatically).

A held item is only on the Online Store and Headless. When its hold comes off (launch_hold.py release, swim_launch.py open), publish() adds it to
the channels below. Bundles (pairs, woven sets) stay off TikTok, which can't sell them.
The app needs the read_publications and write_publications scopes. Without them the release still goes through, and the report says what is missing.
"""
import time
from store_seo_audit import gql

PUB = 'gid://shopify/Publication/'
CHANNELS = {'Online Store': 226259370170, 'Shop': 226259402938, 'Headless': 229973491898, 'Facebook & Instagram': 229975851194,
            'TikTok': 229975883962, 'Google': 229975916730}
Q = 'query($i: ID!) { product(id: $i) { status hasVariantsThatRequiresComponents %s } }' % ' '.join(
    f'c{n}: publishedOnPublication(publicationId: "{PUB}{n}")' for n in CHANNELS.values())
M = 'mutation($i: ID!, $p: [PublicationInput!]!) { publishablePublish(id: $i, input: $p) { userErrors { message } } }'


def missing(p):
    """Channel names a product still has to go on."""
    return [c for c, n in CHANNELS.items() if not p[f'c{n}'] and not (c == 'TikTok' and p['hasVariantsThatRequiresComponents'])]


def publish(pid):
    """Add one active product to every channel it is missing from. Returns (channels added, error or None)."""
    err = None
    for k in range(3):
        try:
            p = gql(Q, {'i': pid})['product']
            if p['status'] != 'ACTIVE': return [], 'not active, so not put on the sales channels'
            todo = missing(p)
            if not todo: return [], None
            e = gql(M, {'i': pid, 'p': [{'publicationId': f'{PUB}{CHANNELS[c]}'} for c in todo]})['publishablePublish']['userErrors']
            if e: return [], '; '.join(x['message'] for x in e)
            left = missing(gql(Q, {'i': pid})['product'])
            return [c for c in todo if c not in left], f'still missing from {", ".join(left)}' if left else None
        except (Exception, SystemExit) as x:        # gql exits on a refused call
            err = repr(x)[:300]
            if 'ACCESS_DENIED' in err or 'access' in err.lower():
                return [], 'sales channels not set: the Doolittle Order Bot app needs the read_publications and write_publications scopes'
            time.sleep(4 * (k + 1))
    return [], err
