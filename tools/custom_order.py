#!/usr/bin/env python3
"""Custom orders → Printful drafts, automatically (GitHub "Custom orders", every 15 minutes).

Each run:
  1. Reads the store's paid orders from the last few days (Doolittle Order Bot app, read_orders).
  2. Picks out the custom lines:
       Make it yours tee        SKU DS-MY[AB]-T-<size>, the design in the line property _design (set by /custom/'s Add to cart)
       personalized Aquatic tee SKU DS-AC[WRBCM]nn-TD(O)-[<colour code>-]<size>, the names in the line properties the product page collects
                                ("Name on the shirt", "Diver 1"/"Diver 2", "Husband"/"Wife"); rendered by tools/aquatic_print.py
       Make it yours cap        SKU DS-MY[AB]-C-(SM|LXL), _design as above; embroidered (tools/custom_cap.py)
       digitization fee         SKU DS-DIGI-<n>, once per cap design with "Your line", and once per Home Port (the pages
                                add it; a Home Port fee line carries the port's three properties): checked, not sent
       series custom tee        SKU DS-CU-<SIG|CI|OW|N73|SIB>-<L|D>-<size>, the line properties "_design" / "_colour" (the
                                product page's picker, theme block ds-series-custom): the catalog shirt's own print files on
                                the chosen Comfort Colors colour (tools/series_custom.py, Eric 22 Nov 2026)
       Home Port cap            SKU DS-HMP-CD-(SM|LXL), the port in the line properties "Home Port name" / "Home Port
                                coordinates" / "Home Port flag" (the map picker); front drawn by tools/homeport_cap.py
                                (Eric, 20 Nov 2026: automate). Its Printful sync product is ignored, so only this draft is made.
     (see CUSTOM-ORDERS.md)
  3. Skips any order Printful already has (external_id MY<order number>, or <order number> from a hand run of
     tools/aquatic_order.py), so a run can repeat safely.
  4. Builds the print files with tools/custom_tee.py, uploads them to Shopify Files (Printful takes files by URL),
     and creates a Printful order as a DRAFT: nothing prints and nothing is charged until Eric confirms it
     (Printful dashboard, or the job with "confirm" + the Printful id).
  5. HOLDS an order instead when a person is needed (a logo, a Home Port name that won't stitch, a design the page didn't
     offer, a missing _design, a missing or too-long name): nothing goes to Printful, the reason is reported.
  6. An order Printful refuses (or any other error) is reported as held with reason_kind 'error' and the run goes on
     to the next order, so one bad order can't hold up the rest (20 Nov 2026).
  One Shopify order = one Printful draft, whatever mix of custom lines it has.
  Writes custom_orders.json (what happened per order) for the workflow to open one GitHub issue per draft or hold.

  tools/custom_order.py                  # look at the last 3 days, draft what is new
  tools/custom_order.py --days 7 --dry   # render + report only: no upload, no Printful
  tools/custom_order.py --order 1001     # just this order (even if older)
  tools/custom_order.py --confirm 123456 # confirm a checked Printful draft (starts production, charges the card)
Environment: SHOPIFY_CLIENT_ID + SHOPIFY_CLIENT_SECRET (or SHOPIFY_TOKEN), PRINTFUL_TOKEN.
"""
import os, sys, re, json, time, tempfile, datetime

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import aquatic_order as AO
import custom_tee as T
import custom_cap as CAP
import homeport_cap as HP
import series_custom as SC

MY_RE = re.compile(r'^DS-MY([AB])-T-(S|M|L|XL|2XL|3XL)$')
CAP_RE = re.compile(r'^DS-MY([AB])-C-(SM|LXL)$')
DIGI_RE = re.compile(r'^DS-DIGI-(\d)$')
SWIM_RE = re.compile(r'^DS-MYR-(MLS|WLS|MSS|YTH|KID)-([0-9A-Z]+)$')   # Make it yours swim shirt (/custom/swim-shirts/, 7 Dec 2026): a Printful draft from files built ahead, see swim_item()
AREA = {'front': (12, 16), 'back': (12, 16), 'sleeve_left': (4, 3.5), 'sleeve_right': (4, 3.5)}   # inches; sleeves are Printful printfile 130, 4.00 wide x 3.50 tall (fix 17 Nov 2026)

ORDERS_Q = '''query($q: String!, $a: String) { orders(first: 50, after: $a, query: $q, sortKey: CREATED_AT, reverse: true) {
  pageInfo { hasNextPage endCursor }
  nodes { id name createdAt displayFinancialStatus cancelledAt email tags
    shippingAddress { name company address1 address2 city provinceCode countryCodeV2 zip phone }
    lineItems(first: 50) { nodes { id sku quantity name product { handle } originalUnitPriceSet { shopMoney { amount } } customAttributes { key value } } } } } }'''


def pf_get(path):
    """Printful GET that returns None on 404 instead of exiting (to test whether an order exists)."""
    tok = os.environ.get('PRINTFUL_TOKEN') or sys.exit('PRINTFUL_TOKEN not set')
    code, r = AO.http('GET', 'https://api.printful.com' + path, {'Authorization': 'Bearer ' + tok, 'X-PF-Store-Id': AO.PF_STORE})
    return None if code == 404 else r if code < 300 else sys.exit(f'Printful GET {path}: {code} {r}')


def orders(days, number=None):
    if number: q = f'name:"#{str(number).lstrip("#")}"'
    else: q = f'created_at:>={(datetime.datetime.utcnow() - datetime.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")}'
    out, a = [], None
    while True:
        r = AO.shopify(ORDERS_Q, {'q': q, 'a': a})['orders']; out += r['nodes']
        if not r['pageInfo']['hasNextPage']: return out
        a = r['pageInfo']['endCursor']


def custom_lines(o):
    L = []
    for li in o['lineItems']['nodes']:
        bw = AO.bw_line(li)
        if bw:                                                                   # Bubble Watcher, any colour (16 Dec 2026)
            code, col, size = bw
            L.append(dict(kind='ac', code=code, organic=False, colour=col, size=size, qty=li['quantity'],
                          names=[n for n in AO.names_from(code, li['customAttributes'])], mockup='',
                          price=li['originalUnitPriceSet']['shopMoney']['amount'], line_id=li['id'].rsplit('/', 1)[-1], name=li['name']))
            continue
        a = AO.name_line(li['sku'])
        if a:
            code, organic, col, size = a                                       # col: the shirt colour picked, None = the design's own dark shirt
            if AO.BY_CODE.get(code, {}).get('names', 0) == 0: continue          # not a name tee: Printful's sync makes it
            L.append(dict(kind='ac', code=code, organic=organic, colour=col, size=size, qty=li['quantity'],
                          names=[n for n in AO.names_from(code, li['customAttributes'])], mockup='',
                          price=li['originalUnitPriceSet']['shopMoney']['amount'], line_id=li['id'].rsplit('/', 1)[-1], name=li['name']))
            continue
        attrs = {x['key']: x['value'] for x in li['customAttributes']}
        g = DIGI_RE.match(li['sku'] or '')
        if g:
            L.append(dict(kind='fee', n=int(g.group(1)), qty=li['quantity'], design=attrs.get('_design', ''),
                          hp=HP.key(attrs['Home Port name'], attrs.get('Home Port coordinates', ''), attrs.get('Home Port flag', '')) if 'Home Port name' in attrs else '',
                          price=li['originalUnitPriceSet']['shopMoney']['amount'], name=li['name'])); continue
        h = HP.SKU_RE.match(li['sku'] or '')
        if h:
            L.append(dict(kind='hmp', size=h.group(1), qty=li['quantity'], port=attrs.get('Home Port name', ''),
                          coords=attrs.get('Home Port coordinates', ''), flag=attrs.get('Home Port flag', ''),
                          price=li['originalUnitPriceSet']['shopMoney']['amount'], line_id=li['id'].rsplit('/', 1)[-1], name=li['name'])); continue
        c = CAP_RE.match(li['sku'] or '')
        if c:
            L.append(dict(kind='cap', tier=c.group(1), size=c.group(2), qty=li['quantity'], design=attrs.get('_design', ''),
                          mockup=attrs.get('Mockup', ''), price=li['originalUnitPriceSet']['shopMoney']['amount'],
                          line_id=li['id'].rsplit('/', 1)[-1], name=li['name'])); continue
        sc = SC.SKU_RE.match(li['sku'] or '')
        if sc:
            L.append(dict(kind='ser', ser=sc.group(1), tone=sc.group(2), size=sc.group(3), qty=li['quantity'],
                          design=attrs.get('_design', ''), colour=attrs.get('_colour', ''), mockup='',
                          price=li['originalUnitPriceSet']['shopMoney']['amount'], line_id=li['id'].rsplit('/', 1)[-1], name=li['name'])); continue
        sw = SWIM_RE.match(li['sku'] or '')
        if sw:
            L.append(dict(kind='swim', cut=sw.group(1), size=sw.group(2), qty=li['quantity'], design=attrs.get('_design', ''),
                          mockup=attrs.get('Mockup', ''), price=li['originalUnitPriceSet']['shopMoney']['amount'],
                          line_id=li['id'].rsplit('/', 1)[-1], name=li['name'])); continue
        m = MY_RE.match(li['sku'] or '')
        if not m: continue
        L.append(dict(kind='myt', tier=m.group(1), size=m.group(2), qty=li['quantity'], design=attrs.get('_design', ''),
                      mockup=attrs.get('Mockup', ''), price=li['originalUnitPriceSet']['shopMoney']['amount'],
                      line_id=li['id'].rsplit('/', 1)[-1], name=li['name']))
    return L


def recipient(o):
    s = o['shippingAddress'] or {}
    r = {k: v for k, v in dict(name=s.get('name'), company=s.get('company'), address1=s.get('address1'), address2=s.get('address2'),
                                city=s.get('city'), state_code=s.get('provinceCode'), country_code=s.get('countryCodeV2'),
                                zip=s.get('zip'), phone=s.get('phone'), email=o.get('email')).items() if v}
    return r if r.get('address1') and r.get('country_code') else None


_RG = {}
def swim_item(l):
    """A Make it yours swim shirt as a Printful order item: four all-over placements, each a file already in Printful's
    library. Front and left sleeve are the pairing's own (built ahead, tools/data/rg_custom_files.json); back and right
    sleeve are the colour set's own rash guard files (tools/data/rg_index.json). Raises ValueError → the order is held."""
    if not _RG:
        d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
        _RG['code'] = {k: v['code'] for k, v in json.load(open(os.path.join(d, 'rg_palettes.json'), encoding='utf-8'))['sets'].items()}
        _RG['own'] = {(o['code'], o['tone'], o['cut']): o for o in json.load(open(os.path.join(d, 'rg_index.json'), encoding='utf-8'))}
        p = os.path.join(d, 'rg_custom_files.json'); _RG['files'] = json.load(open(p, encoding='utf-8'))['files'] if os.path.isfile(p) else {}
    q = dict(x.split('=', 1) for x in (l['design'] or '').split('&') if '=' in x)
    if q.get('kind') != 'swim': raise ValueError('no design on the line (bought without the custom page?)')
    s, d, tone, cut = _RG['code'].get(q.get('set')), _RG['code'].get(q.get('design')), q.get('tone'), (q.get('cut') or '').upper()
    if not s or not d or tone not in ('light', 'dark'): raise ValueError(f'the choices on the line are not readable ({l["design"]})')
    if cut != l['cut']: raise ValueError(f'the cut chosen ({cut}) is not the cut bought ({l["cut"]})')
    own = _RG['own'].get((s, 'L' if tone == 'light' else 'D', cut))
    if not own or l['size'] not in own['variants']: raise ValueError(f'no {cut} size {l["size"]} at Printful for this colour set')
    if s == d: front, left = own['files']['default']['id'], own['files']['sleeve_left']['id']      # the pairing we already sell
    else:
        f = _RG['files'].get(f'{s}x{d}|{"LT" if tone == "light" else "DK"}|{cut}')
        if not f: raise ValueError(f'print files for {s} x {d} {tone} {cut} are not in the library list')
        front, left = f
    ids = {'front': front, 'back': own['files']['back']['id'], 'sleeve_left': left, 'sleeve_right': own['files']['sleeve_right']['id']}
    return {'source': 'catalog', 'catalog_variant_id': own['variants'][l['size']], 'quantity': l['qty'], 'external_id': l['line_id'],
            'name': f'Make it yours swim shirt · {q["design"]} on {q["set"]} ({tone}) · {cut} {l["size"]}', 'retail_price': f'{float(l["price"]):.2f}',
            'product_options': [{'name': 'stitch_color', 'value': 'white'}],
            'placements': [{'placement': k, 'technique': 'cut-sew', 'layers': [{'type': 'file', 'id': v}]} for k, v in ids.items()]}


def handle(o, dry):
    ext = 'MY' + re.sub(r'\D', '', o['name'])
    L = custom_lines(o)
    fees = [l for l in L if l['kind'] == 'fee']; L = [l for l in L if l['kind'] != 'fee']
    if not L: return None
    rep = dict(order=o['name'], external_id=ext, lines=[], created=o['createdAt'])
    if o.get('cancelledAt'): return dict(rep, status='skipped', reason='order cancelled')
    if {'fraud:review', 'fraud:cancelled'} & set(o.get('tags') or []):   # tools/fraud_gate.py (9 Dec 2026)
        return dict(rep, status='waiting', reason='held by the fraud gate')
    if o['displayFinancialStatus'] not in ('PAID', 'PARTIALLY_REFUNDED'):
        return dict(rep, status='waiting', reason=f'payment {o["displayFinancialStatus"].lower()}')
    if not dry and (pf_get(f'/v2/orders/@{ext}') or pf_get(f'/v2/orders/@{ext[2:]}')):
        return dict(rep, status='exists', reason='already at Printful')
    to = recipient(o)
    plans, holds, swim = [], [], []
    for i, l in enumerate(L):
        if l['kind'] == 'ac':
            d = AO.BY_CODE[l['code']]
            try:
                if not l['names'][0] or (d['names'] == 2 and not l['names'][1]): raise T.Hold('missing name(s) on the line')
                nm = AO.AP.names_for(d, l['names'][0], l['names'][1] if d['names'] == 2 else None)
                fit = AO.AP.fit_report(d, nm)
                if fit['hold']: raise T.Hold('name problem: too long to fit even at the smallest lettering (hand edit)')
            except SystemExit as e: h = T.Hold(f'name problem: {e}')
            except T.Hold as e: h = e
            else:
                h = None; l['names'] = list(nm.values()); l['edits'] = fit['edits']; plans.append((l, None))
                if fit['edits']: rep.setdefault('design_edits', []).append(f'line {i + 1}: ' + '; '.join(fit['edits']))
                rep['lines'].append(dict(size=l['size'], qty=l['qty'], edits=fit['edits'],
                                         summary=f'Aquatic {l["code"]}{" organic" if l["organic"] else ""} · {d["name"]} · {len(nm)} name(s)'
                                         + (' · DESIGN EDIT: ' + '; '.join(fit['edits']) if fit['edits'] else '')))
            if h:
                holds.append(f'{l["name"]}: {h}'); rep['lines'].append(dict(size=l['size'], qty=l['qty'], hold=str(h)))
            continue
        if l['kind'] == 'hmp':
            try:
                p = HP.plan(l['port'], l['coords'], l['flag'], l['size']); plans.append((l, p))
                rep['lines'].append(dict(size=l['size'], qty=l['qty'], summary=CAP.summary(p)))
            except T.Hold as h:
                holds.append(f'{l["name"]}: {h}'); rep['lines'].append(dict(size=l['size'], qty=l['qty'], hold=str(h)))
            continue
        if l['kind'] == 'swim':   # the print files were built ahead and sit in Printful's library (tools/rg_custom_build.py); the order names them by id
            try:
                swim.append((swim_item(l), dict(size=l['size'], qty=l['qty'], summary='custom swim shirt · ' + l['design'], mockup=l['mockup'])))
            except ValueError as h:
                h = f'custom swim shirt: {h}'
                holds.append(f'{l["name"]}: {h}'); rep['lines'].append(dict(size=l['size'], qty=l['qty'], hold=h, mockup=l['mockup']))
            continue
        if l['kind'] == 'cap':
            if not l['design']: holds.append(f'{l["name"]}: no design on the line (bought without the custom page?)'); continue
            try:
                p = CAP.plan(l['design'], l['size']); plans.append((l, p))
                rep['lines'].append(dict(size=l['size'], qty=l['qty'], summary=CAP.summary(p), mockup=l['mockup']))
            except T.Hold as h:
                holds.append(f'{l["name"]}: {h}'); rep['lines'].append(dict(size=l['size'], qty=l['qty'], hold=str(h), mockup=l['mockup']))
            continue
        if l['kind'] == 'ser':
            if not l['design'] or not l['colour']:
                holds.append(f'{l["name"]}: no design on the line (bought without the product page picker?)')
                rep['lines'].append(dict(size=l['size'], qty=l['qty'], hold='no design or colour on the line')); continue
            try:
                var, files = SC.resolve(l['ser'], l['tone'], l['design'], l['colour'], l['size'])
                plans.append((l, dict(variant_id=var, files=files)))
                rep['lines'].append(dict(size=l['size'], qty=l['qty'],
                                         summary=f'{SC.SERIES[l["ser"]]["title"]} custom {SC.TONE[l["tone"]].lower()} · {l["design"]} on {l["colour"]} · {l["size"]}'))
            except ValueError as e:
                holds.append(f'{l["name"]}: {e}'); rep['lines'].append(dict(size=l['size'], qty=l['qty'], hold=str(e)))
            continue
        if not l['design']: holds.append(f'{l["name"]}: no design on the line (bought without the custom page?)'); continue
        try:
            p = T.plan(l['design'], l['size']); plans.append((l, p))
            rep['lines'].append(dict(size=l['size'], qty=l['qty'], summary=T.summary(p), mockup=l['mockup']))
        except T.Hold as h:
            holds.append(f'{l["name"]}: {h}'); rep['lines'].append(dict(size=l['size'], qty=l['qty'], hold=str(h), mockup=l['mockup']))
    # digitization: one fee per cap design with new stitch files, however many caps (Eric, 14 Nov)
    due = {}
    for l, p in plans:
        if l['kind'] in ('cap', 'hmp') and p['new_files']: due[p['fee_key']] = p   # Home Port too (Eric, 20 Nov)
    paid = {}
    for f in fees:
        try: k = f['hp'] or CAP.plan(f['design'], 'SM')['fee_key']
        except T.Hold: k = '?'
        paid.setdefault(k, []).append(f)
    rep['fee_due'] = round(sum(p['fee'] for p in due.values()), 2)
    rep['fee_paid'] = round(sum(float(f['price']) * f['qty'] for v in paid.values() for f in v), 2)
    for k, p in due.items():
        if sum(float(f['price']) * f['qty'] for f in paid.get(k, [])) + 0.005 < p['fee']:
            holds.append(f'digitization fee not paid for a cap design (${p["fee"]:.2f} due)')
    rep['fee_refund'] = round(max(0.0, rep['fee_paid'] - rep['fee_due']), 2)   # e.g. the same design added to the cart twice
    if not to: holds.append('no shipping address on the order (or the app can\'t see it: protected customer data)')
    if holds:
        kind = 'swim' if any('custom swim shirt' in h for h in holds) else 'logo' if any('logo' in h for h in holds) else 'name' if any(('missing name' in h or 'name problem' in h) for h in holds) else \
               'fee' if any('digitization fee' in h for h in holds) else 'cap-text' if any('to stitch' in h for h in holds) else 'home-port' if any('Home Port' in h for h in holds) else \
               'no-address' if any('shipping address' in h for h in holds) else 'no-design' if any('no design' in h for h in holds) else 'other'
        return dict(rep, status='held', reason='; '.join(holds), reason_kind=kind)
    out = os.path.join(tempfile.gettempdir(), 'custom_orders', ext); items = []; cap_urls = {}
    for n, (l, p) in enumerate(plans):
        if l['kind'] in ('cap', 'hmp'):
            # one stitch file per design: the S/M and L/XL lines of one design share the same uploaded files,
            # so Printful digitizes (and charges) it once
            dk = (p['fee_key'], p['design']['cs'], p['design']['csp'])
            if dk not in cap_urls:
                files = CAP.render(p, os.path.join(out, f'line{n + 1}'))
                cap_urls[dk] = ({k: 'file://' + v for k, v in files.items()} if dry else dict(zip(files, AO.upload(list(files.values()), f'{o["name"]} {p.get("label", "custom cap")} {n + 1}')))) if files else {}
            urls = cap_urls[dk]; rep['lines'][n]['files'] = urls
            items.append(CAP.item(p, urls, l['qty'], l['price'], l['line_id'], f'{p.get("label", "Make it yours cap")} · {p["colour"]} · {l["size"]}'))
            continue
        if l['kind'] == 'ac':
            _, fp, bp = AO.render(dict(code=l['code'], names=l['names'], colour=l.get('colour')), os.path.join(out, f'line{n + 1}'))
            rep['lines'][n]['files'] = {'front': fp, 'back': bp}
            fu, bu = ('file://' + fp, 'file://' + bp) if dry else AO.upload([fp, bp], f'{o["name"]} aquatic tee {n + 1}')
            it = AO.item(dict(code=l['code'], size=l['size'], organic=l['organic'], colour=l.get('colour'), qty=l['qty'], names=l['names'], external_id=l['line_id']), fu, bu)
            if l.get('edits'): it['name'] = '⚠ DESIGN EDIT · ' + it['name']   # seen in Printful while approving the draft
            it['retail_price'] = f'{float(l["price"]):.2f}'; items.append(it); continue
        if l['kind'] == 'ser':
            items.append(series_item(l, p, n, o, out, dry)); rep['lines'][n]['files'] = {f['placement']: f['layers'][0]['url'] for f in items[-1]['placements']}
            continue
        files = T.render(p, os.path.join(out, f'line{n + 1}'))
        rep['lines'][n]['files'] = files
        urls = {k: 'file://' + v for k, v in files.items()} if dry else dict(zip(files, AO.upload(list(files.values()), f'{o["name"]} custom tee {n + 1}')))
        items.append({'source': 'catalog', 'catalog_variant_id': p['variant_id'], 'quantity': l['qty'], 'external_id': l['line_id'],
                      'name': f'Make it yours tee · {p["garment"].split(", ")[1]} · {l["size"]}', 'retail_price': f'{float(l["price"]):.2f}',
                      'placements': [{'placement': k, 'technique': 'dtg',
                                      'layers': [{'type': 'file', 'url': u, 'position': {'top': 0, 'left': 0, 'width': AREA[k][0], 'height': AREA[k][1]}}]}
                                     for k, u in urls.items()]})
    for it, line in swim: items.append(it); rep['lines'].append(line)
    order = {'external_id': ext, 'shipping': 'STANDARD', 'recipient': to, 'order_items': items,
             'customization': {'packing_slip': {'store_name': 'Doolittle Scuba', 'custom_order_id': o['name']}}}
    if dry: return dict(rep, status='dry-run', printful=order)
    r = AO.printful('POST', '/v2/orders', order)['data']; oid = r['id']; c = {}
    for _ in range(20):
        c = AO.printful('GET', f'/v2/orders/{oid}')['data']['costs']
        if c.get('calculation_status') == 'done': break
        time.sleep(3)
    return dict(rep, status='draft', printful_id=oid, costs={k: c.get(k) for k in ('subtotal', 'shipping', 'tax', 'total', 'currency')},
                dashboard=f'https://www.printful.com/dashboard/default/orders?search={oid}')


def series_item(l, p, n, o, out, dry):
    """A series custom line → one Printful catalog item: the catalog files (pixel positions on the plan's print area)
    turned into v2 layers in inches; recoloured light-ink art is made and uploaded first."""
    os.makedirs(out, exist_ok=True)
    def up(data, name):
        path = os.path.join(out, f'line{n + 1}_{name}'); open(path, 'wb').write(data)
        return 'file://' + path if dry else AO.upload([path], f'{o["name"]} series custom {n + 1}')[0]
    files = SC.materialise(p['files'], up)
    pl = []
    for f in files:
        k = {'default': 'front'}.get(f['type'], f['type']); W, H = AREA[k]; ps = f['position']; s = W / ps['area_width']
        pl.append({'placement': k, 'technique': 'dtg', 'layers': [{'type': 'file', 'url': f['url'], 'position': {
            'top': round(ps['top'] * s, 3), 'left': round(ps['left'] * s, 3), 'width': round(ps['width'] * s, 3), 'height': round(ps['height'] * s, 3)}}]})
    colour = next(c['name'] for c in SC.colours()[l['tone']] if c['slug'] == l['colour'])
    return {'source': 'catalog', 'catalog_variant_id': p['variant_id'], 'quantity': l['qty'], 'external_id': l['line_id'],
            'name': f'{SC.SERIES[l["ser"]]["title"]} custom · {l["design"]} · {colour} · {l["size"]}', 'retail_price': f'{float(l["price"]):.2f}',
            'placements': pl}


def main():
    a = sys.argv[1:]
    def opt(k, d=None): return a[a.index(k) + 1] if k in a else d
    if opt('--catalog'):   # catalog facts only (placements, techniques, options): no store or buyer data
        d = AO.printful('GET', f'/v2/catalog-products/{int(opt("--catalog"))}')['data']
        for pl in d.get('placements', []): print(json.dumps(pl))
        print('product_options', json.dumps(d.get('product_options')))
        return
    if opt('--confirm'):
        AO.printful('POST', f'/v2/orders/{opt("--confirm")}/confirmation'); print('confirmed: in production'); return
    dry = '--dry' in a
    reps = []
    for o in orders(int(opt('--days', 3)), opt('--order')):
        try: r = handle(o, dry)
        except (Exception, SystemExit) as e:   # Printful refused, a file failed, ...: report it and go on to the next order
            r = dict(order=o['name'], external_id='MY' + re.sub(r'\D', '', o['name']), lines=[], status='held',
                     reason=f'error: {e}'[:300], reason_kind='error')
            msg = str(e)[:160]
            if re.search(r'recipient|address|email|phone|name', msg, re.I): msg = '(details withheld from the public log: see the run with --order locally)'
            print(f'{o["name"]:8s} error    {msg}')   # public repo: Printful/Shopify error text only when it carries no buyer data
        if r: reps.append(r)
    # The repo is public, so job logs are too: print order numbers and statuses only, never names, lines of text or links.
    for r in reps:
        print(f'{r["order"]:8s} {r["status"]:8s} {len(r["lines"])} line(s) {r.get("printful_id") or ""}')
        if '--verbose' in a:
            for l in r['lines']: print('   ', l.get('summary') or ('HOLD ' + l.get('hold', '')))
    if not reps: print('no custom orders in the window')
    json.dump([{k: v for k, v in r.items() if k in ('order', 'status', 'printful_id', 'external_id', 'costs', 'dashboard', 'reason_kind', 'fee_due', 'fee_paid', 'fee_refund', 'design_edits')}
               | {'lines': len(r['lines'])} for r in reps], open(opt('--report', 'custom_orders.json'), 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
