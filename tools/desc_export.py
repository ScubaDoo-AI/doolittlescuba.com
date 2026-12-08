"""Read-only: export every product's title, handle, type, status, tags and descriptionHtml to desc-export.json.
Used to plan description rewrites (8 Dec 2026, Eric: "make every description site wide unique with its own unique joke")."""
import json, sys
sys.path.insert(0, 'tools')
from store_seo_audit import gql
Q = '''query($a:String){ products(first:100, after:$a){ pageInfo{ hasNextPage endCursor }
 nodes{ id title handle productType status tags descriptionHtml } } }'''
out, a = [], None
while True:
    d = gql(Q, {'a': a})['products']
    out += d['nodes']
    if not d['pageInfo']['hasNextPage']: break
    a = d['pageInfo']['endCursor']
json.dump(out, open('desc-export.json', 'w'), indent=0)
print(len(out), 'products')
