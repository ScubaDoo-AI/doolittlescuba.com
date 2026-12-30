#!/usr/bin/env python3
"""The Coming soon page, /coming-soon/ (Eric, 24 Dec 2026: "Show all across all platforms - not open for orders").
The products still in design or at proof stage: shoes, scarves and small gear, wrapping paper. No price is approved for
any of them, so the page shows none, and nothing on it can be ordered.

The list is tools/coming_soon.json: groups (part, name, note) and their items (name, description, slug, thumb size).
Pictures: img/coming-soon/<slug>.webp and <slug>-t.webp, already on the light ground, so they need no copy in img/light/.
Shoes also have single views, <slug>-1.webp, -2.webp ... (and -1-t.webp ...): the card turns through them by itself while it is on
screen (Eric, 29 Dec 2026: "Shoes should rotate like shirts and caps"). The shop page and search keep <slug>.webp.
When a product goes on sale, give it its real listing and page, then take it out of the list and run this again.

  tools/coming_soon_page.py          # coming-soon/index.html, then site_nav.py, search_extra.py, bust.py, light_site.py
  tools/coming_soon_page.py --shop   # prints the body of the shop's page (Online Store > Pages > Coming soon)

The shell is copied from bags/index.html. The shop page loads its pictures from this site, so publish the site first.
"""
import hashlib, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://doolittlescuba.com'
E = lambda s: html.escape(s, quote=True)
GROUPS = json.load(open(os.path.join(ROOT, 'tools', 'coming_soon.json'), encoding='utf-8'))
PARTS = [('shoes', 'Shoes', 'Sneakers, high tops, clogs, slides, slippers and boots, from the seabed chart to the dive flag.'),
         ('scarves-gear', 'Scarves and small gear', 'For the ride home, the hot deck and the bottom of the dive bag.'),
         ('wrapping-paper', 'Wrapping paper', 'Papers for the seasons and the big days, then some for any day. Each pattern repeats down the roll.')]
TITLE = 'Coming soon: shoes, scarves, small gear and wrapping paper · Do A Little Scuba @ Doolittle Scuba'
DESC = ('What is next from Doolittle Scuba: dive-flag and sea-chart shoes, fringed scarves, hooded blankets, folding fans and wrapping '
        'paper. Shown early, not open for orders yet.')
STYLE = '''<style>
/* Coming soon: the picture cards */
.hero .sheet img{width:100%;height:auto;display:block;border-radius:3px;border:1px solid rgba(255,255,255,.14)}
.cs-jump{display:flex;flex-wrap:wrap;gap:8px 10px;margin:14px 0 0;padding:0;list-style:none}
.cs-jump a{display:inline-block;padding:6px 12px;border:1px solid #C9C2B2;border-radius:999px;font-family:var(--f-data,ui-monospace,monospace);font-size:var(--s-1);color:var(--ink);text-decoration:none}
.cs-jump a:hover,.cs-jump a:focus-visible{border-color:#C8202A;color:#C8202A}
main section[id],.cs-set{scroll-margin-top:90px}
.cs-set{margin-top:clamp(22px,3.5vw,36px)}
.cs-set h3{margin-bottom:12px;font-size:var(--s2);color:var(--ink);display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
.cs-set h3 .mono{font-size:var(--s-1);color:var(--muted)}
.cs-set > p{color:var(--muted);max-width:72ch;margin:6px 0 14px}
.cs-grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:26px 22px;max-width:1120px}
.cs-grid.four{grid-template-columns:repeat(4,minmax(0,1fr))}
@media (max-width:820px){.cs-grid,.cs-grid.four{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 12px}}
.cs .sh-img{aspect-ratio:4/3;border:1px solid var(--rule);border-radius:8px;background:#F4F5F9}
.cs .sh-img img{border-radius:7px;object-fit:cover}
.four .cs .sh-img{aspect-ratio:1}
.cs-turn{position:relative;display:block;width:100%;height:100%;perspective:1100px;overflow:hidden;border-radius:7px;background:#F4F5F9}
.cs-turn img{position:absolute;inset:0;width:100%;height:100%}
.cs-soon{display:block;margin-top:4px;font-weight:700;color:#C8202A}
</style>'''


def count(part):
    return sum(len(g['items']) for g in GROUPS if g['part'] == part)


# Shoe cards turn like the shirt and cap decks: the same swing (42 degrees and a fade) and pace, only while on screen and never with reduced motion
TURN = '''<script>
(function(){
  if(!window.IntersectionObserver||!Element.prototype.animate||matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var lb=document.getElementById('sh-lb');
  document.querySelectorAll('.sh-img[data-views]').forEach(function(b,n){
    var box=b.querySelector('.cs-turn'), v=b.dataset.views.split(' '), k=0, t=0, on=false, busy=false;
    function next(){ clearTimeout(t); if(on) t=setTimeout(turn,2800); }
    function turn(){
      if(!on||busy) return; if(document.hidden||(lb&&lb.open)) return next();
      var j=(k+1)%v.length, old=box.querySelector('img'), im=old.cloneNode(); busy=true;
      im.removeAttribute('loading'); im.style.opacity=0;
      im.onerror=function(){ im.remove(); busy=false; };
      im.onload=function(){ im.onload=null;
        var go={duration:900,easing:'ease-in-out',fill:'both'};
        box.appendChild(im);
        old.animate([{opacity:1,transform:'rotateY(0)'},{opacity:0,transform:'rotateY(42deg)'}],go);
        im.animate([{opacity:0,transform:'rotateY(-42deg)'},{opacity:1,transform:'rotateY(0)'}],go).onfinish=function(){ im.style.opacity=''; this.cancel(); old.remove(); k=j; b.dataset.front=v[j].replace('-t.webp','.webp').split('?')[0]; busy=false; next(); };
      };
      im.src=v[j];
    }
    new IntersectionObserver(function(e){ var was=on; on=e[e.length-1].isIntersecting; clearTimeout(t); if(on&&!was) t=setTimeout(turn,1200+(n%3)*500); },{threshold:.35}).observe(b);
  });
})();
</script>'''


TOTAL = sum(len(g['items']) for g in GROUPS)


def n_designs(n):
    return f'{n} design' + ('' if n == 1 else 's')


def sha(f):
    return hashlib.sha1(open(os.path.join(ROOT, f), 'rb').read()).hexdigest()[:8]


def card(g, it):
    s, name = it['slug'], it['name'] + ('' if g['id'] == 'small-gear' else ' ' + g['kind'])
    img = lambda t, w, h: f'<img src="/img/coming-soon/{t}-t.webp" width="{w}" height="{h}" loading="lazy" decoding="async" draggable="false" alt="{E(name)}">'
    n = 0
    while os.path.exists(os.path.join(ROOT, 'img', 'coming-soon', f'{s}-{n + 1}-t.webp')):
        n += 1
    full, views, pic = s, '', img(s, it['w'], it['h'])
    if n > 1:
        full, pic = s + '-1', '<span class="cs-turn">' + img(s + '-1', 600, 450) + '</span>'
        views = ' data-views="' + ' '.join(f'/img/coming-soon/{s}-{i}-t.webp?v=' + sha(f'img/coming-soon/{s}-{i}-t.webp') for i in range(1, n + 1)) + '"'
    return (f'<figure class="sh cs" id="d-{s}" data-kind="coming-soon" data-line="{g["part"]}" data-slug="{s}">'
            f'<button type="button" class="sh-img" data-front="/img/coming-soon/{full}.webp"{views} data-cap="{E(name)} · coming soon" data-umami-event="soon-open" data-umami-event-piece="{s}">'
            f'{pic}</button>'
            f'<figcaption><span class="dz-row"><span class="dz-t">{E(it["name"])}</span></span><span class="dz-s">{E(it["desc"])}</span>'
            f'<span class="cs-soon">Coming soon</span></figcaption></figure>')


def section(part, name, note):
    out = ''
    for g in (g for g in GROUPS if g['part'] == part):
        four = ' four' if part == 'wrapping-paper' else ''
        out += (f'<div class="cs-set" id="{g["id"]}"><h3>{E(g["name"])} <span class="mono">{n_designs(len(g["items"]))}</span></h3>'
                + (f'<p>{E(g["sub"])}</p>' if g['sub'] else '') + f'<div class="sh-grid cs-grid{four}">' + ''.join(card(g, i) for i in g['items']) + '</div></div>\n')
    return (f'<section id="{part}" aria-labelledby="{part}-h">\n<div class="head"><h2 id="{part}-h">{E(name)}</h2><p>{E(note)}</p></div>\n{out}</section>')


def page():
    src = open(os.path.join(ROOT, 'bags', 'index.html'), encoding='utf-8').read()
    head, rest = src.split('<main>', 1)
    tail = rest.split('</main>', 1)[1]
    pic = f'{SITE}/img/coming-soon/dive-flag-court-low-top-sneakers.webp'
    head = re.sub(r'<title>.*?</title>', f'<title>{TITLE}</title>', head)
    head = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head)
    head = head.replace(f'{SITE}/bags/', f'{SITE}/coming-soon/')
    for prop, val in (('og:title', 'Coming soon from Doolittle Scuba'), ('og:image', pic), ('og:image:width', '1200'), ('og:image:height', '900'),
                      ('og:image:alt', 'Dive Flag Court low-top sneakers')):
        head = re.sub(rf'(<meta property="{prop}" content=")[^"]*', lambda m: m.group(1) + val, head)
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'Coming soon · Do A Little Scuba @ Doolittle Scuba',
                     'url': f'{SITE}/coming-soon/', 'description': DESC}, ensure_ascii=False)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: f'<script type="application/ld+json">{ld}</script>', head, flags=re.S)
    a = head.index('<style>'); z = head.index('</style>', a) + 8     # the bags page's own card styles
    assert '.bg-' in head[a:z]
    head = head[:a] + STYLE + head[z:]
    jump = ''.join(f'<li><a href="#{p}" data-umami-event="soon-jump">{E(n)}</a></li>' for p, n, _ in PARTS)
    main = f'''<main>
  <div class="deep hero-band"><div class="wrap">
    <div class="hero">
      <div class="hero-copy">
        <p class="eyebrow">Doolittle Scuba &middot; Coming soon</p>
        <h1>Coming soon.</h1>
        <p class="lede">{TOTAL} designs we are still working on: shoes, scarves, small gear and wrapping paper. Have a look around. Nothing here is open for orders yet.</p>
        <div class="cta">
          <a class="btn" data-umami-event="hero-soon" href="#shoes">See the shoes</a>
          <a class="btn ghost" data-umami-event="hero-soon-paper" href="#wrapping-paper">The wrapping paper</a>
        </div>
      </div>
      <figure class="sheet" style="margin:0">
        <div class="coord mono">{count('shoes')} SHOES &nbsp;&middot;&nbsp; {count('scarves-gear')} SCARVES &amp; GEAR &nbsp;&middot;&nbsp; {count('wrapping-paper')} PAPERS</div>
        <img src="/img/coming-soon/dive-flag-court-low-top-sneakers.webp" alt="Dive Flag Court low-top sneakers" width="1200" height="900">
      </figure>
    </div>
  </div></div>
  <div class="wrap">
    <ul class="cs-jump" aria-label="Jump to a part of the page">{jump}</ul>
{chr(10).join(section(*p) for p in PARTS)}
    <p class="dz-note">These are mockups, not photographs, and details can change before they go on sale. Designs &copy; 2026 Doolittle Scuba L.L.C.</p>
  </div>
</main>'''
    os.makedirs(os.path.join(ROOT, 'coming-soon'), exist_ok=True)
    open(os.path.join(ROOT, 'coming-soon', 'index.html'), 'w', encoding='utf-8').write(head + main + tail.replace('</body>', TURN + '\n</body>', 1))
    p = os.path.join(ROOT, 'sitemap.xml'); s = open(p, encoding='utf-8').read()
    if '/coming-soon/' not in s:
        open(p, 'w', encoding='utf-8').write(s.replace('</urlset>', f'  <url><loc>{SITE}/coming-soon/</loc><changefreq>weekly</changefreq><priority>0.7</priority></url>\n</urlset>'))
    print('coming-soon/index.html:', TOTAL, 'cards')


def shop():
    """The shop page's body: pictures, names, no prices, no links to buy."""
    def pic(s):
        f = f'img/coming-soon/{s}-t.webp'
        return f'{SITE}/{f}?v=' + hashlib.sha1(open(os.path.join(ROOT, f), 'rb').read()).hexdigest()[:8]
    o = [f'<p>{TOTAL} designs we are still working on: shoes, scarves, small gear and wrapping paper. Nothing here is open for orders yet.</p>']
    for p, n, note in PARTS:
        o.append(f'<h2 id="{p}">{E(n)}</h2><p>{E(note)}</p>')
        for g in (g for g in GROUPS if g['part'] == p):
            o.append(f'<h3>{E(g["name"])}</h3>' + (f'<p>{E(g["sub"])}</p>' if g['sub'] else '')
                     + '<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,150px),1fr));gap:20px 16px;margin:12px 0 32px">'
                     + ''.join(f'<div><img src="{pic(i["slug"])}" width="{i["w"]}" height="{i["h"]}" loading="lazy" alt="{E(i["name"])} {E("" if g["id"] == "small-gear" else g["kind"])}" '
                               f'style="width:100%;height:auto;display:block;border-radius:8px"><strong>{E(i["name"])}</strong><br><span>{E(i["desc"])}</span></div>' for i in g['items']) + '</div>')
    o.append('<p>These are mockups, not photographs, and details can change before they go on sale.</p>')
    return ''.join(o)


if __name__ == '__main__':
    print(shop()) if '--shop' in sys.argv else page()
