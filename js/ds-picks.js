/* Start here picks (7 Dec 2026, Eric: "Make these Start here items continually rotate their sides" and
   "each time the site opens rotate the products and designs to be shown here").

   Used on doolittlescuba.com (#start) and on the shop home (sections/ds-start-here.liquid).
   - Every visit: one product drawn at random from each line, read live from the shop (Storefront API),
     so a new design shows up here as soon as it's in its collection. The page's own picks stay if the
     shop can't be reached.
   - Every card turns through its views (back, front, side; left/right on rash guards), a few seconds
     apart and staggered so the row never flips all at once. Stops while off screen or in a hidden tab,
     and doesn't turn at all for visitors who ask for reduced motion.
   Markup: <div class="pick-grid" data-ds-picks='[{"c":"collection-handle" or "q":"product search","l":"Label","u":"/line-page/","t":"T-shirt"},...]'
            data-shop="https://shop.doolittlescuba.com" data-pill="Coming soon"> */
(function () {
  var TOKEN = 'b048eedb23178c86ccff32db1f44d1f8', API = 'https://shop.doolittlescuba.com/api/2026-10/graphql.json';
  var TURN = 3200, STAGGER = 450, FADE = 600, CACHE = 'ds-picks-pool-v5', TTL = 6 * 3600 * 1000;
  var SKIP = /make-it-yours|custom|personali[sz]ed|home-port/;   // the made-to-order pieces have their own spot (Make it yours)
  var LAUNCHED = true;   // 9 Dec 2026: the pill shows only on lines held as Coming soon (tag hold:coming-soon)
  var grid = document.querySelector('[data-ds-picks]');
  if (!grid) return;
  var slots; try { slots = JSON.parse(grid.getAttribute('data-ds-picks')); } catch (e) { return; }
  var shop = grid.getAttribute('data-shop') || '', pill = grid.getAttribute('data-pill') || '';
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  var css = '.pick-grid .ph{position:relative}.pick-grid .ph img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}'
    + '.pick-grid .ph img.ds-v{opacity:0;transition:opacity ' + FADE + 'ms ease,transform .25s}.pick-grid .ph img.ds-v.on{opacity:1}'
    + '.pick-grid figure{transition:opacity .35s ease}.pick-grid.ds-swap figure{opacity:0}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  function gql(q, v) {
    return fetch(API, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Shopify-Storefront-Access-Token': TOKEN },
      body: JSON.stringify({ query: q, variables: v || {} }) }).then(function (r) { return r.json(); })
      .then(function (j) { if (!j || !j.data) throw new Error('no data'); return j.data; });
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  // On the light site the pictures are the light copies in /img/light/cdn/ (tools/light_site.py); tried under the shop's file name, then without its _uuid ending; one that has no copy yet falls back to the shop's own.
  var LIGHT = document.documentElement.getAttribute('data-theme') === 'light' && !!document.querySelector('link[href*="/css/light.css"]');
  function shown(u) {
    if (!LIGHT) return 'src="' + esc(sized(u)) + '"';
    var f = u.split('?')[0].split('/').pop().replace(/\.\w+$/, ''), bare = f.replace(/_[0-9a-f]{8}-[0-9a-f-]{27}$/, '');
    return 'src="/img/light/cdn/' + esc(f) + '.webp?v=5" onerror="var n=this.dataset.next||this.dataset.own;if(!this.dataset.next)this.onerror=null;this.removeAttribute(\'data-next\');this.src=n"'
      + (bare === f ? '' : ' data-next="/img/light/cdn/' + esc(bare) + '.webp?v=5"') + ' data-own="' + esc(sized(u)) + '"';
  }
  function sized(u) { return u + (u.indexOf('?') < 0 ? '?' : '&') + 'width=600'; }
  function store(k, v) { try { localStorage.setItem(k, JSON.stringify({ t: Date.now(), v: v })); } catch (e) {} }
  function load(k) { try { var o = JSON.parse(localStorage.getItem(k)); return o && Date.now() - o.t < TTL ? o.v : null; } catch (e) { return null; } }

  // 1. The handles in each line (cached for a few hours; small).
  function pool() {
    var hit = load(CACHE); if (hit && hit.length === slots.length) return Promise.resolve(hit);
    var q = 'query{' + slots.map(function (s, i) {
      var f = '{nodes{handle productType}}';
      return 'c' + i + ':' + (s.q ? 'products(first:250,query:' + JSON.stringify(s.q) + ')' + f
                                  : 'collection(handle:' + JSON.stringify(s.c) + '){products(first:250)' + f + '}');
    }).join(' ') + '}';
    return gql(q).then(function (d) {
      var out = slots.map(function (s, i) {
        var c = d['c' + i]; if (!c) return [];
        var ns = s.q ? c.nodes : c.products.nodes;
        return ns.filter(function (p) { return (!s.t || p.productType === s.t) && !SKIP.test(p.handle); }).map(function (p) { return p.handle; });
      });
      store(CACHE, out); return out;
    });
  }

  // 2. One random product per line, with its photos and price.
  function draw(lists) {
    var picks = slots.map(function (s, i) { var l = lists[i] || []; return l.length ? l[Math.floor(Math.random() * l.length)] : null; });
    var q = 'query{' + picks.map(function (h, i) {
      return h ? 'p' + i + ':product(handle:' + JSON.stringify(h) + '){handle title productType tags priceRange{minVariantPrice{amount} maxVariantPrice{amount}} images(first:8){nodes{url altText}}}' : '';
    }).join(' ') + '}';
    return gql(q).then(function (d) { return slots.map(function (s, i) { return d['p' + i] || null; }); });
  }

  // "Certified-ish — Night Diver tee" -> "Night Diver tee"; "Black Bart — Signature Series tee" -> "Black Bart tee";
  // "Vuna Reef — Signature Series rash guard · Youth long sleeve" -> "Vuna Reef rash guard · youth long sleeve" (the cut sets the price);
  // "Vuna Reef — Dive Site organic cap" -> "Vuna Reef organic cap"; "Lost & Found — Achievement Sticker" -> "Lost & Found sticker".
  function shortName(t) {
    var parts = t.split(' — ');
    if (parts.length < 2) return t.split(' · ')[0];
    var a = parts[0], rest = parts.slice(1).join(' — ').split(' · ')[0], m;
    var cut = t.split(' · ')[1];
    if (/^Signature Series\b/.test(rest)) return a + ' ' + rest.replace(/^Signature Series\s*/, '').replace(/^(Dark|Light)\s+/i, '') + (cut && /rash guard/i.test(rest) ? ' · ' + cut.charAt(0).toLowerCase() + cut.slice(1) : '');
    if (/^(Certified-ish|Off-World|1N73LL1G3NC3|Surface Interval)/.test(a)) return rest;
    if ((m = rest.match(/(organic )?(dad hat|cap|visor|beanie|sticker pack|sticker|tee)$/i))) return a + ' ' + m[0].toLowerCase();
    return a;
  }
  // The turning views: photos named front/back/side/left/right (not the flat design card), in the shop's photo order.
  function views(p) {
    var all = p.images.nodes, v = all.filter(function (n) { return /[-_](front|back|side|left|right)(?=[-_.])/i.test(n.url.split('?')[0].split('/').pop()); });
    if (v.length < 2) v = all;
    return v.slice(0, 4);
  }
  function money(p) {
    var lo = +p.priceRange.minVariantPrice.amount, hi = +p.priceRange.maxVariantPrice.amount;
    if (!lo) return '';
    return (hi > lo ? 'from ' : '') + '$' + (lo % 1 ? lo.toFixed(2) : lo.toFixed(0));
  }

  function card(s, p) {
    var name = shortName(p.title), href = shop + '/products/' + p.handle, vs = views(p);
    var imgs = vs.map(function (n, k) {
      return '<img class="ds-v' + (k ? '' : ' on') + '" ' + (k ? 'data-' : '') + shown(n.url) + ' width="600" height="600" decoding="async" alt="' + esc(k ? '' : name) + '"' + (k ? ' aria-hidden="true"' : '') + '>';
    }).join('');
    return '<figure data-buy="' + esc(p.handle) + '"><a class="ph" href="' + esc(href) + '" data-umami-event="home-pick" data-umami-event-item="' + esc(p.handle) + '">' + imgs + '</a>'
      + '<figcaption><span class="k"><a href="' + esc(s.u) + '" data-umami-event="home-pick-line">' + esc(s.l) + '</a></span>'
      + '<span class="n"><a href="' + esc(href) + '" data-umami-event="home-pick" data-umami-event-item="' + esc(p.handle) + '">' + esc(name) + '</a></span>'
      + '<span class="p">' + money(p) + '</span>' + (pill && (!LAUNCHED || (p.tags || []).indexOf('hold:coming-soon') >= 0) ? '<span class="pill available">' + esc(pill) + '</span>' : '') + '</figcaption></figure>';
  }

  // Turning. One timer for the row; each card steps on its own offset.
  var visible = true, timer = null, t0 = Date.now();
  function step() {
    if (!visible || document.hidden) return;
    var figs = grid.querySelectorAll('.ph'), now = Date.now() - t0;
    for (var i = 0; i < figs.length; i++) {
      var im = figs[i].querySelectorAll('img.ds-v'); if (im.length < 2) continue;
      var want = Math.floor(Math.max(0, now - i * STAGGER) / TURN) % im.length;
      var cur = figs[i].querySelector('img.ds-v.on');
      var nxt = im[want]; if (cur === nxt) {
        var after = im[(want + 1) % im.length]; if (after.getAttribute('data-src')) { after.src = after.getAttribute('data-src'); after.removeAttribute('data-src'); }
        continue;
      }
      if (nxt.getAttribute('data-src')) { nxt.src = nxt.getAttribute('data-src'); nxt.removeAttribute('data-src'); }
      if (!nxt.complete) continue;   // wait for it, rather than fade to an empty frame
      nxt.classList.add('on'); if (cur) cur.classList.remove('on');
    }
  }
  function startTurning() {
    if (still || timer) return;
    timer = setInterval(step, 200);
    if ('IntersectionObserver' in window) new IntersectionObserver(function (e) { visible = e[0].isIntersecting; }, { rootMargin: '100px' }).observe(grid);
  }

  pool().then(draw).then(function (ps) {
    var html = '', n = 0;
    slots.forEach(function (s, i) { if (ps[i]) { html += card(s, ps[i]); n++; } });
    if (n < Math.ceil(slots.length / 2)) { startTurning(); return; }   // too little came back: keep the page's own picks
    grid.classList.add('ds-swap');
    setTimeout(function () {
      grid.innerHTML = html;
      requestAnimationFrame(function () { grid.classList.remove('ds-swap'); });
      t0 = Date.now(); startTurning();
    }, 200);
  }).catch(function () { startTurning(); });
})();
