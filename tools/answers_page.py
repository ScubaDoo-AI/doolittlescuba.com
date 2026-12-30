#!/usr/bin/env python3
"""The puzzle answers page, /answers/ (20 Dec 2026, Eric: "Add a section on the mazes and Dive and Seek for spoilers, the
answers to the puzzles").

Nothing is given away until it is asked for: every puzzle is a closed <details>, and inside it a Dive & Seek answer shows one
find at a time (close-up plus the spot on the towel) or all forty; a maze shows its route when a size is tapped.

Data:   tools/puzzle_answers.json   Dive & Seek finds from each print package's Source/*_finds.json: canvas size (w, h) and
                                    [label, x, y, r] in canvas units, in the order of the list printed on the towel
        tools/seek_towels.json      the 20 scenes (title, shop handle, thumbnail)
        tools/woven_mazes.json      the 8 maze blankets
        MAZE_TOWELS below           the two maze beach towels (solved from the print files 20 Dec 2026; one route each)
Images: img/answers/oiNN.webp (the plain towel), ds-maze-NN-<size>.webp (the solution files from the print packages),
        hyper-maze.webp, sea-turtle-maze.webp (+ -t.webp thumbnails)
The shell is copied from stickers/index.html. Run, then tools/site_nav.py and tools/bust.py.
A new Dive & Seek or maze design needs its entry in the data files and its images, then re-run this.
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOP = 'https://shop.doolittlescuba.com/products/'
E = lambda s: html.escape(s, quote=True)
load = lambda n: json.load(open(os.path.join(ROOT, 'tools', n), encoding='utf-8'))
SEEK, MAZES, FINDS = load('seek_towels.json'), load('woven_mazes.json'), load('puzzle_answers.json')
SIZES = [('37x52', '37 × 52 in'), ('50x60', '50 × 60 in'), ('60x80', '60 × 80 in')]
MAZE_TOWELS = [('hyper-maze', 'Hyper Maze', 'hyper-maze-beach-towel', 'Start at 130 ft, finish at the surface. One route, 4,877 squares long.'),
               ('sea-turtle-maze', 'Sea Turtle Maze', 'sea-turtle-maze-beach-towel', 'In at the back flipper, out at the top of the head. One route, 1,151 squares long.')]
TITLE = 'Puzzle answers: Dive & Seek™ and the mazes · Do A Little Scuba @ Doolittle Scuba'
DESC = 'Spoilers. Answers to the Dive & Seek™ beach towels, all forty finds on each, and the solved routes for the maze blankets and maze beach towels. Nothing shows until you ask for it.'

STYLE = '''<style>
/* Puzzle answers */
.an-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 18px;margin-top:16px;grid-auto-flow:dense}
.an-list > details[open]{grid-column:1/-1}
@media (max-width:720px){.an-list{grid-template-columns:minmax(0,1fr)}}
.an{border:1px solid var(--rule);border-radius:8px;background:var(--panel);scroll-margin-top:12px}
.an > summary{display:flex;align-items:center;gap:14px;padding:10px 14px;cursor:pointer;list-style:none;min-height:44px}
.an > summary::-webkit-details-marker{display:none}
.an > summary:focus-visible,.an button:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
.an > summary img{width:56px;height:56px;object-fit:cover;border-radius:5px;background:#122A55;flex:none}
.an-n{font-weight:700;color:var(--ink);font-size:var(--s0);line-height:1.25}
.an-n small{display:block;font-weight:400;color:var(--muted);font-size:.92em}
.an > summary::after{content:"Answers";margin-left:auto;flex:none;font-family:var(--f-data);font-size:var(--s-1);color:var(--red)}
.an[open] > summary::after{content:"Close"}
.an-in{padding:4px 14px 18px;border-top:1px solid var(--rule)}
.an-in > p{margin:12px 0;color:var(--muted);max-width:72ch}
.an-btns{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
.an button.an-b{font:inherit;font-size:.95rem;line-height:1.2;color:var(--ink);background:transparent;border:1px solid var(--rule);border-radius:6px;padding:9px 12px;min-height:42px;cursor:pointer;text-align:left}
.an button.an-b:hover{border-color:var(--ink)}
.an button.an-b[aria-pressed=true]{background:var(--deep);border-color:var(--deep);color:#fff}
.an-h{font-size:var(--s0);margin:18px 0 0;color:var(--ink)}
.an-view{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px;align-items:start;max-width:820px;margin:14px 0;scroll-margin-top:12px}
.an-view.wide{grid-template-columns:minmax(0,2fr) minmax(0,3fr)}
.an-view.port{max-width:560px;grid-template-columns:minmax(0,3fr) minmax(0,2fr)}
@media (max-width:720px){.an-view.wide{grid-template-columns:minmax(0,1fr)}}
.an-view svg,.an-all svg,.an-sol img{display:block;width:100%;height:auto;border-radius:6px;background:#122A55}
.an-view p{grid-column:1/-1;margin:0;font-weight:700;color:var(--ink)}
.an-all{margin:14px 0;overflow-x:auto}
.an-all.port{max-width:760px}
@media (max-width:720px){.an-all.wide svg{width:1100px;max-width:none}.an-all.port svg{width:640px;max-width:none}}
.an-sol{margin:14px 0;max-width:760px}
.an-sol figcaption{margin-top:8px;color:var(--muted)}
.an [hidden]{display:none!important}
.an-note{margin:18px 0 0;color:var(--muted)}
</style>'''

JS = r'''<script>(function(){
var D=JSON.parse(document.getElementById('an-data').textContent),NS='http://www.w3.org/2000/svg';
function el(n,a,p){var e=document.createElementNS(NS,n);for(var k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e;}
function ring(s,f,w){el('circle',{cx:f[1],cy:f[2],r:f[3]*1.35,fill:'none',stroke:'#fff','stroke-width':w*2},s);el('circle',{cx:f[1],cy:f[2],r:f[3]*1.35,fill:'none',stroke:'#E11D2E','stroke-width':w},s);}
function pic(s,d,src){el('image',{href:src,x:0,y:0,width:d.w,height:d.h,preserveAspectRatio:'none'},s);}
function track(n,o){if(window.umami&&umami.track)umami.track(n,o);}
function press(box,b){box.querySelectorAll('.an-b').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false');});}
function show(e){var r=e.getBoundingClientRect();if(r.top<0||r.top+Math.min(r.height,320)>innerHeight)e.scrollIntoView({block:'start',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'});}
document.querySelectorAll('.an[data-seek]').forEach(function(box){
  var c=box.dataset.seek,d=D[c],src=box.dataset.img,view=box.querySelector('.an-view'),all=box.querySelector('.an-all');
  box.addEventListener('click',function(ev){
    var b=ev.target.closest('.an-b');if(!b)return;
    if(b.dataset.i===undefined){
      view.hidden=true;all.hidden=false;press(box,b);
      if(!all.firstChild){var s=el('svg',{viewBox:'0 0 '+d.w+' '+d.h,role:'img','aria-label':'The whole towel with all forty finds circled and numbered'},all);pic(s,d,src);
        var u=Math.max(d.w,d.h)/7400;
        d.f.forEach(function(f,i){ring(s,f,9*u);var x=f[1]+f[3]*1.1,y=f[2]-f[3]*1.1;el('circle',{cx:x,cy:y,r:38*u,fill:'#E11D2E'},s);
          var t=el('text',{x:x,y:y+17*u,'text-anchor':'middle','font-size':48*u,'font-weight':700,'font-family':'sans-serif',fill:'#fff'},s);t.textContent=i+1;});}
      show(all);track('answers-all',{towel:c});return;}
    var f=d.f[+b.dataset.i],h=f[3]*3.6,x=Math.min(Math.max(f[1],h),d.w-h),y=Math.min(Math.max(f[2],h),d.h-h);
    all.hidden=true;view.hidden=false;view.textContent='';press(box,b);
    var p=document.createElement('p');p.textContent=b.textContent;p.setAttribute('role','status');view.appendChild(p);
    var z=el('svg',{viewBox:[x-h,y-h,h*2,h*2].join(' '),role:'img','aria-label':'Close-up: '+b.textContent},view);pic(z,d,src);ring(z,f,h*.014);
    var m=el('svg',{viewBox:'0 0 '+d.w+' '+d.h,role:'img','aria-label':'Where it is on the towel'},view);pic(m,d,src);
    var g=f.slice();g[3]=f[3]*2.4;ring(m,g,d.w*(d.w>d.h?.006:.012));
    show(view);track('answers-find',{towel:c});
  });});
document.querySelectorAll('.an[data-maze]').forEach(function(box){
  var fig=box.querySelector('.an-sol'),img=fig.querySelector('img'),cap=fig.querySelector('figcaption');
  box.addEventListener('click',function(ev){var b=ev.target.closest('.an-b');if(!b)return;
    press(box,b);img.src=b.dataset.full;img.width=b.dataset.w;img.height=b.dataset.h;img.alt=b.dataset.alt;cap.querySelector('a').href=b.dataset.full;
    cap.querySelector('span').textContent=b.dataset.cap;fig.hidden=false;show(fig);track('answers-maze',{maze:box.dataset.maze});});});
function open(){var e=location.hash.length>1&&document.getElementById(location.hash.slice(1));if(e&&e.matches('.an')){e.open=true;e.scrollIntoView({block:'start'});}}
addEventListener('hashchange',open);open();
})();</script>'''


def seek_row(b):
    d = FINDS[b['code']]
    shape = 'wide' if d['w'] > d['h'] else 'port'
    btn = lambda i: f'<button type="button" class="an-b" data-i="{i}" aria-pressed="false">{i + 1}. {E(d["f"][i][0].capitalize())}</button>'
    n = d['things']
    sub = 'Photo edition' if b['kind'] == 'photo' else ('Lengthwise towel' if shape == 'port' else 'Sideways towel')
    return (f'<details class="an" id="{b["img"]}" data-seek="{b["code"]}" data-img="/img/answers/{b["img"]}.webp?v={ver(b["img"])}">'
            f'<summary data-umami-event="answers-open" data-umami-event-puzzle="{b["code"]}"><img src="/img/towels/seek/{b["img"]}-t.webp" alt="" width="56" height="56" loading="lazy" decoding="async">'
            f'<span class="an-n">{E(b["title"])}<small>{sub}</small></span></summary><div class="an-in">'
            '<p>Stuck on one? Tap it and only that one is given away.</p>'
            '<div class="an-view ' + shape + '" hidden></div>'
            '<div class="an-all ' + shape + '" tabindex="0" role="group" aria-label="All forty answers" hidden></div>'
            '<div class="an-btns"><button type="button" class="an-b" aria-pressed="false">Show all 40 at once</button></div>'
            f'<h3 class="an-h">Things</h3><div class="an-btns">{"".join(btn(i) for i in range(n))}</div>'
            f'<h3 class="an-h">Creatures and characters</h3><div class="an-btns">{"".join(btn(i) for i in range(n, len(d["f"])))}</div>'
            f'<a class="txt" href="{SHOP}{b["handle"]}" data-umami-event="answers-shop" data-umami-event-puzzle="{b["code"]}">{E(b["title"])} in the shop &rarr;</a></div></details>')


def ver(stem):
    import hashlib
    return hashlib.sha1(open(os.path.join(ROOT, 'img', 'answers', stem + '.webp'), 'rb').read()).hexdigest()[:8]


def maze_row(key, name, sub, thumb, handle, what, views):
    from PIL import Image
    bs = ''
    for stem, label, cap in views:
        w, h = Image.open(os.path.join(ROOT, 'img', 'answers', stem + '.webp')).size
        bs += (f'<button type="button" class="an-b" aria-pressed="false" data-full="/img/answers/{stem}.webp?v={ver(stem)}" data-w="{w}" data-h="{h}" '
               f'data-cap="{E(cap)}" data-alt="{E(name)} with the solved route drawn in red">{label}</button>')
    ask = 'Each size is its own maze. Pick yours to see the route.' if len(views) > 1 else sub
    return (f'<details class="an" id="{key}" data-maze="{E(name)}"><summary data-umami-event="answers-open" data-umami-event-puzzle="{E(name)}">'
            f'<img src="{thumb}" alt="" width="56" height="56" loading="lazy" decoding="async"><span class="an-n">{E(name)}<small>{what}</small></span></summary>'
            f'<div class="an-in"><p>{E(ask)}</p><div class="an-btns">{bs}</div>'
            '<figure class="an-sol" hidden><img alt=""><figcaption><span></span> <a class="txt" href="#" target="_blank" rel="noopener">Open it full size</a></figcaption></figure>'
            f'<a class="txt" href="{SHOP}{handle}" data-umami-event="answers-shop" data-umami-event-puzzle="{E(name)}">{E(name)} in the shop &rarr;</a></div></details>')


def main_block():
    blankets = ''.join(maze_row(c['img'], c['name'], '', f'/img/woven/mazes/{c["img"]}-art-t.webp', c['handle'], 'Maze blanket, 3 sizes',
                                [(f'{c["img"]}-{s}', lab, f'{c["name"]}, {lab}. In at the top, down to the octopus, and back out by the other way.') for s, lab in SIZES]) for c in MAZES)
    towels = ''.join(maze_row(k, n, s, f'/img/answers/{k}-t.webp', h, 'Maze beach towel', [(k, 'Show the route', s)]) for k, n, h, s in MAZE_TOWELS)
    seek = ''.join(seek_row(b) for b in SEEK)
    data = json.dumps({k: {'w': v['w'], 'h': v['h'], 'f': v['f']} for k, v in FINDS.items()}, separators=(',', ':'))
    return f'''<main>
  <div class="deep hero-band"><div class="wrap">
    <div class="hero" style="grid-template-columns:minmax(0,1fr)">
      <div class="hero-copy">
        <p class="eyebrow">Doolittle Scuba &middot; Puzzle answers</p>
        <h1>Spoilers below.</h1>
        <p class="lede">The answers to the Dive &amp; Seek™ towels and the mazes. Nothing is given away until you tap it, so you can look up the one thing you can&rsquo;t find and leave the rest hidden.</p>
        <div class="cta">
          <a class="btn" href="#dive-and-seek" data-umami-event="answers-jump-seek">Dive &amp; Seek™</a>
          <a class="btn ghost" href="#mazes" data-umami-event="answers-jump-mazes">Mazes</a>
        </div>
      </div>
    </div>
  </div></div>
  <div class="wrap">
    <noscript><p class="an-note">The answers need JavaScript. Email shop@doolittlescuba.com and we&rsquo;ll send the one you need.</p></noscript>
    <section id="dive-and-seek" aria-labelledby="as-h">
      <div class="head"><h2 id="as-h">Dive &amp; Seek™</h2>
        <p>{len(SEEK)} towels, forty finds on each. Open yours, then tap a find for a close-up and its spot on the towel.</p></div>
      <div class="an-list">{seek}</div>
    </section>
    <section id="mazes" aria-labelledby="am-h">
      <div class="head"><h2 id="am-h">Mazes</h2>
        <p>The route is drawn in red. On the blankets you go in at the top, find the octopus, and leave by a different way; the beach towels run from the bottom up.</p></div>
      <div class="an-list">{blankets}{towels}</div>
    </section>
    <section id="get-one" aria-labelledby="ag-h">
      <div class="head"><h2 id="ag-h">Haven&rsquo;t got one yet?</h2></div>
      <div class="cta"><a class="btn" href="/towels/#dive-and-seek" data-umami-event="answers-to-towels">See the Dive &amp; Seek™ towels</a>
        <a class="btn ghost" href="/blankets-pillows/#wv-mazes" data-umami-event="answers-to-blankets">See the maze blankets</a></div>
    </section>
  </div>
  <script type="application/json" id="an-data">{data}</script>
</main>'''


def build():
    src = open(f'{ROOT}/stickers/index.html', encoding='utf-8').read()
    head, rest = src.split('<main>', 1)
    tail = rest.split('</main>', 1)[1]
    url = 'https://doolittlescuba.com/answers/'
    head = re.sub(r'<title>.*?</title>', lambda m: f'<title>{E(TITLE)}</title>', head)
    head = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head)
    head = head.replace('https://doolittlescuba.com/stickers/', url)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + 'Puzzle answers: Dive &amp; Seek™ and the mazes', head)
    head = re.sub(r'(<meta property="og:image" content=")[^"]*', r'\1https://doolittlescuba.com/img/og/towels.jpg', head)
    head = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', r'\1Doolittle Scuba towels on navy', head)
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'WebPage', 'name': TITLE, 'url': url, 'description': DESC}, ensure_ascii=False)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: f'<script type="application/ld+json">{ld}</script>', head, flags=re.S)
    head, n = re.subn(r'<style>\n/\* Stickers:.*?</style>', lambda m: STYLE, head, flags=re.S)
    assert n == 1, 'stickers style block not found'
    tail, n = re.subn(r'<script>DS\.lightbox\(\);.*?</script>', lambda m: JS, tail, flags=re.S)
    assert n == 1, 'stickers script not found'
    os.makedirs(f'{ROOT}/answers', exist_ok=True)
    open(f'{ROOT}/answers/index.html', 'w', encoding='utf-8').write(head + main_block() + tail)
    print('answers/index.html:', len(SEEK), 'Dive & Seek,', len(MAZES), 'maze blankets,', len(MAZE_TOWELS), 'maze towels')


if __name__ == '__main__':
    build()
