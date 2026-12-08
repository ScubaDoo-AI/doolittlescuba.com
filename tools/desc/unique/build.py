import json, hashlib, html, re, sys, importlib
from lead import lead
CUT = {"men's long sleeve":'MLS',"women's long sleeve":'WLS',"men's short sleeve":'MSS',"youth long sleeve":'YTH',"kids long sleeve":'KID'}
def esc(t): return html.escape(t, quote=False)
def build(mods, out='plan.json'):
    d=[p for p in json.load(open('desc-export.json')) if p['status']!='ARCHIVED']
    RG={}; TITLE={}
    for m in mods:
        M=importlib.import_module(m); RG.update(getattr(M,'RG',{})); TITLE.update(getattr(M,'TITLE',{}))
    plan=[]; used=set(); miss=[]
    for p in d:
        h=p['descriptionHtml']; new=None
        t=p['title']
        if p['productType']=='Rash guard' and ' · ' in t and 'Make it yours' not in t:
            site=t.split(' — ')[0]; site='The Thistlegorm' if site=='Thistlegorm' else site
            tone='D' if 'Dark rash guard' in t else 'L'
            cut=CUT.get(t.split(' · ')[-1].lower())
            text=RG.get((site,tone,cut))
            if text is None and RG: miss.append(t)
        else:
            text=TITLE.get(t)
        if text:
            L=lead(p); assert L, t
            new=h[:L[0]]+'<p>'+esc(text)+'</p>'+h[L[1]:]; used.add(text)
        cur=new or h
        fixed=cur.replace('the The ','the ').replace('The The ','The ')
        if fixed!=h:
            plan.append(dict(id=p['id'],title=t,old_sha=hashlib.sha256(h.encode()).hexdigest(),new=fixed))
    json.dump(plan,open(out,'w'),ensure_ascii=False,indent=0)
    print(len(plan),'entries;',len(used),'leads used; missing',miss[:5], len(miss))
    return plan
if __name__=='__main__': build(sys.argv[1:])
