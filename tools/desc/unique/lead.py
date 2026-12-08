import json,re,html,collections
P=re.compile(r'<p\b[^>]*>.*?</p>',re.S)
def strip(h): return html.unescape(re.sub('<[^>]+>','',h)).strip()
def lead(p):
    """(start,end) of the lead paragraph in descriptionHtml, or None"""
    h=p['descriptionHtml']
    ps=list(P.finditer(h))
    if not ps: return None
    for m in ps:
        t=m.group(0); s=strip(t)
        if re.fullmatch(r'<p>\s*<strong>[^<]*</strong>\s*</p>',t): continue          # title header
        if re.fullmatch(r'<p>\s*<em>[^<]*</em>\s*</p>',t): continue              # Off-World slogan
        if re.match(r'<p>\s*<strong>[^<]+</strong>\s*—',t) and re.search(r'°',s): continue   # site/location line
        if re.search(r'°\d',s) and len(s)<120 and re.search(r'[NS] \d',s): continue
        if s.lower().startswith('size guide') or len(s)<20: continue
        return m.start(),m.end()
    return None
def norm(p,t):
    t=t.lower()
    name=p['title'].split(' — ')[0].lower().replace('the ','')
    for w in [name]+[x for x in p['tags'] if x.startswith('site:')]:
        t=t.replace(w.replace('site:','').replace('-',' '),'#')
    t=re.sub(r'\b(the|a|an)\b','',t); t=re.sub(r'[^a-z# ]','',t); return ' '.join(t.split())[:80]
if __name__=='__main__':
    d=[p for p in json.load(open('desc-export.json')) if p['status']!='ARCHIVED']
    no=[p['title'] for p in d if not lead(p)]
    print('no <p> lead:',len(no), collections.Counter(p['productType'] for p in d if not lead(p)))
    tmpl=collections.Counter(); 
    for p in d:
        L=lead(p)
        if L: tmpl[norm(p,strip(p['descriptionHtml'][L[0]:L[1]]))]+=1
    dup=sum(1 for p in d if lead(p) and tmpl[norm(p,strip(p['descriptionHtml'][lead(p)[0]:lead(p)[1]]))]>1)
    print('products whose lead is a shared template:',dup)
    bytype=collections.Counter(p['productType'] for p in d if lead(p) and tmpl[norm(p,strip(p['descriptionHtml'][lead(p)[0]:lead(p)[1]]))]>1)
    print(bytype)
    for k,n in tmpl.most_common(15): print(n,k)
