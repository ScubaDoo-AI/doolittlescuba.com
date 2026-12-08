/* Make it yours: custom swim shirts (/custom/swim-shirts/), 7 Dec 2026.
   Eric: "Choose a color set, colorways are set, you choose your design and cut."
   The 28 colour sets are the rash guard line's own (14 colours, each Light or Dark); the designs are the 14 Signature
   Series site plates; the cuts are the line's five. Data: id="swim-data" (tools/custom_swim.py).
   Add to cart posts the Make it yours swim shirt (SKU DS-MYR-<cut>-<size>) with the choices in the line property
   _design. The order job (tools/custom_order.py) turns the line into a Printful draft from print files built ahead
   for every pairing (tools/data/rg_custom_files.json); it holds the order only if that cannot be done. */
(function(){
  var D=JSON.parse(document.getElementById('swim-data').textContent);
  var $=function(s,r){return (r||document).querySelector(s)}, $$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
  var NS='http://www.w3.org/2000/svg', XL='http://www.w3.org/1999/xlink', SHOP='https://shop.doolittlescuba.com', NAVY='#1B2C4C';
  var SET={}, PL={}, CUT={};
  D.sets.forEach(function(s){ SET[s.site+'|'+s.tone]=s; }); D.plates.forEach(function(p){ PL[p.slug]=p; }); D.cuts.forEach(function(c){ CUT[c.k]=c; });
  var S={set:'bridge-span-14',tone:'dark',design:'black-bart',cut:'mls',view:'front',qty:{}};

  /* ---- the link: #set=bali&tone=light&design=black-bart&cut=mls ---- */
  function readHash(){ var q=new URLSearchParams(location.hash.replace(/^#/,''));
    var s=q.get('set'), t=q.get('tone'), d=q.get('design'), c=q.get('cut');
    if(t==='light'||t==='dark') S.tone=t; if(s&&SET[s+'|'+S.tone]) S.set=s; if(d&&PL[d]) S.design=d; if(c&&CUT[c]) S.cut=c; }
  function hash(){ return 'set='+S.set+'&tone='+S.tone+'&design='+S.design+'&cut='+S.cut; }
  function link(){ return location.origin+location.pathname+'#'+hash(); }
  function cur(){ return SET[S.set+'|'+S.tone]; }
  function same(){ return S.set===S.design; }
  function track(n,d){ try{ window.umami&&umami.track(n,d||{}); }catch(e){} }
  function el(n,a,p){ var e=document.createElementNS(NS,n); for(var k in a){ if(k==='href'){ e.setAttributeNS(XL,'href',a[k]); e.setAttribute('href',a[k]); } else e.setAttribute(k,a[k]); } if(p) p.appendChild(e); return e; }
  function esc(s){ return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]}); }

  /* ---- the drawing: a flat raglan swim shirt in the set's two colours, the plate on the chest ---- */
  var SHAPE={
    long:{body:'M410,92 Q500,150 590,92 L702,330 Q694,640 690,962 Q500,978 310,962 Q306,640 298,330 Z',
          l:'M410,92 L262,128 Q170,470 92,858 L176,882 Q250,590 298,330 Z', r:'M590,92 L738,128 Q830,470 908,858 L824,882 Q750,590 702,330 Z'},
    fitted:{body:'M410,92 Q500,150 590,92 L700,330 Q664,610 696,962 Q500,978 304,962 Q336,610 300,330 Z',
          l:'M410,92 L266,128 Q176,470 100,858 L182,882 Q254,590 300,330 Z', r:'M590,92 L734,128 Q824,470 900,858 L818,882 Q746,590 700,330 Z'},
    short:{body:'M410,92 Q500,150 590,92 L702,330 Q694,640 690,962 Q500,978 310,962 Q306,640 298,330 Z',
          l:'M410,92 L262,128 Q196,260 150,404 L246,436 Q276,380 298,330 Z', r:'M590,92 L738,128 Q804,260 850,404 L754,436 Q724,380 702,330 Z'}};
  function shapeOf(){ return S.cut==='mss'?SHAPE.short:S.cut==='wls'?SHAPE.fitted:SHAPE.long; }
  function flag(g,kind,x,y){   /* the diver-down flag (US sites) or the alpha flag (international), 44 x 30 */
    if(kind==='us'){ el('rect',{x:x,y:y,width:44,height:30,fill:'#C8202A'},g); el('path',{d:'M'+x+','+y+'h8L'+(x+44)+','+(y+24)+'v6h-8L'+x+','+(y+6)+'z',fill:'#fff'},g); }
    else { el('rect',{x:x,y:y,width:22,height:30,fill:'#fff'},g); el('path',{d:'M'+(x+22)+','+y+'h22l-9,15l9,15h-22z',fill:'#1F4FA3'},g); }
  }
  function draw(){
    var svg=$('#shirt'), c=cur(), p=PL[S.design], sh=shapeOf(), back=S.view==='back', short=S.cut==='mss';
    var ink=c.ink;      /* the set's own chest ink, read from the print files: an accent colour on Light sets, the pastel on Dark sets */
    while(svg.firstChild) svg.removeChild(svg.firstChild);
    var defs=el('defs',{},svg);
    el('path',{d:sh.l,fill:c.sleeve},svg); el('path',{d:sh.r,fill:c.sleeve},svg); el('path',{d:sh.body,fill:c.hex},svg);
    el('path',{d:sh.body,fill:'none',stroke:'rgba(0,0,0,.16)','stroke-width':2},svg);
    el('path',{d:back?'M410,92 Q500,118 590,92':'M410,92 Q500,150 590,92',fill:'none',stroke:c.sleeve,'stroke-width':13,'stroke-linecap':'round'},svg);
    function art(id,src,x,y,w,h,fill){ var m=el('mask',{id:id,maskUnits:'userSpaceOnUse',x:x,y:y,width:w,height:h,style:'mask-type:alpha'},defs);
      el('image',{href:src,x:x,y:y,width:w,height:h,preserveAspectRatio:'xMidYMid meet'},m); el('rect',{x:x,y:y,width:w,height:h,fill:fill,mask:'url(#'+id+')'},svg); }
    if(!back){
      var w=320, h=Math.round(w*p.h/p.w); art('m-plate',D.art+p.slug+'.webp'+(D.av[p.slug]?'?v='+D.av[p.slug]:''),500-w/2,268,w,h,ink);
      if(!short){ var t=el('text',{x:0,y:0,'text-anchor':'middle',transform:'translate(806,520) rotate(76)',fill:c.hex,style:'font:700 33px "Almendra","Palatino Linotype",Georgia,serif;letter-spacing:.02em'},svg); t.textContent=p.coords.replace(/\s{2,}/g,'   '); }
    } else {
      art('m-mark',D.art+'ds-mark.webp'+(D.av['ds-mark']?'?v='+D.av['ds-mark']:''),500-52,186,104,113,ink);
      var tg=el('text',{x:500,y:352,'text-anchor':'middle',fill:ink,style:'font:700 40px "Almendra","Palatino Linotype",Georgia,serif;letter-spacing:.06em'},svg); tg.textContent='DO · A · LITTLE'; var tg2=el('text',{x:500,y:392,'text-anchor':'middle',fill:ink,style:'font:700 30px "Almendra","Palatino Linotype",Georgia,serif;letter-spacing:.22em'},svg); tg2.textContent='SCUBA';
      if(short){ var gs=el('g',{transform:'translate(232,268) rotate(-18)'},svg); flag(gs,p.flag,-22,-15); }
      else { var g=el('g',{transform:'translate(206,410) rotate(104)'},svg); flag(g,p.flag,-150,-17); var n=el('text',{x:-92,y:11,fill:c.hex,style:'font:700 34px "Almendra","Palatino Linotype",Georgia,serif'},g); n.textContent=p.name; }
    }
    var lab=el('text',{x:500,y:1040,'text-anchor':'middle',class:'mock-label'},svg); lab.textContent='Illustration · not a proof · © 2026 Doolittle Scuba L.L.C.';
    svg.setAttribute('aria-label',CUT[S.cut].name+' swim shirt in '+c.name+' ('+S.tone+'), '+p.name+' on the chest, '+(back?'back':'front')+' view');
  }

  /* ---- the choices ---- */
  function swatches(){
    var box=$('#sets'); box.innerHTML=D.order.map(function(site){ var s=SET[site+'|'+S.tone];
      return '<button type="button" class="sw'+(site===S.set?' on':'')+'" data-set="'+site+'" aria-pressed="'+(site===S.set)+'" title="'+esc(s.name)+': the colour of our '+esc(PL[site].name)+' rash guard"><i style="background:linear-gradient(135deg,'+s.hex+' 0 60%,'+s.sleeve+' 60%)"></i><span>'+esc(s.name)+'</span></button>'; }).join('');
    $$('#tone button').forEach(function(b){ var on=b.getAttribute('data-tone')===S.tone; b.classList.toggle('on',on); b.setAttribute('aria-pressed',on); });
    var c=cur(); $('#set-sub').textContent=c.name+' · '+(S.tone==='light'?'pastel body, deeper sleeves':'deep body, pastel sleeves');
  }
  function designs(){
    $('#designs').innerHTML=D.plates.map(function(p){
      return '<button type="button" class="dz'+(p.slug===S.design?' on':'')+'" data-design="'+p.slug+'" aria-pressed="'+(p.slug===S.design)+'"><img src="'+D.art+p.slug+'.webp'+(D.av[p.slug]?'?v='+D.av[p.slug]:'')+'" alt="" width="'+p.w+'" height="'+p.h+'" loading="lazy"><span>'+esc(p.name)+'</span><small>'+esc(p.place)+'</small></button>'; }).join('');
    $('#design-sub').textContent=PL[S.design].name+' · '+PL[S.design].place;
  }
  function cuts(){
    $('#cuts').innerHTML=D.cuts.map(function(c){ return '<button type="button" class="chip'+(c.k===S.cut?' on':'')+'" data-cut="'+c.k+'" aria-pressed="'+(c.k===S.cut)+'">'+esc(c.name)+'<b>$'+c.price+'</b></button>'; }).join('');
    var c=CUT[S.cut]; $('#cut-sub').textContent='sizes '+c.range;
    $('#sizes').innerHTML=c.sizes.map(function(z){ var q=(S.qty[S.cut]||{})[z[0]]||''; return '<label class="size"><span>'+z[0]+(z[1]!==c.price?' · $'+z[1]:'')+'</span><input type="number" min="0" max="99" inputmode="numeric" placeholder="0" data-size="'+z[0]+'" value="'+q+'" aria-label="How many in size '+z[0]+'"></label>'; }).join('');
  }
  function refs(){
    var c=cur(), own=SET[S.design+'|'+S.tone], k=S.cut, w='&width=640';
    function fig(id,s,cap){ var m=s.media[k]||[], f=$(id); f.querySelector('img').src=m[S.view==='back'&&m[1]?1:0]+w; f.querySelector('img').alt=cap; f.querySelector('figcaption').innerHTML=cap; f.querySelector('a').href=SHOP+'/products/'+s.handles[k]; }
    fig('#ref-set',c,'<b>The colour set</b> '+esc(c.name)+', as we sell it on '+esc(PL[c.site].name));
    fig('#ref-design',own,'<b>The design</b> '+esc(PL[S.design].name)+', as we sell it in '+esc(own.name));
    $('#ref-design').hidden=same();
  }
  function count(){ var q=S.qty[S.cut]||{}, n=0, t=0; CUT[S.cut].sizes.forEach(function(z){ var v=q[z[0]]||0; n+=v; t+=v*z[1]; }); return {n:n,total:t}; }
  function order(){
    var c=CUT[S.cut], k=count(), s=cur(), p=PL[S.design], dup=same();
    $('#price-each').textContent='$'+c.price+' each';
    $('#price-why').textContent='the $'+(c.price-D.add)+' '+c.name.toLowerCase()+' + $'+D.add+' for your own pairing'+(c.up?' · '+c.up:'');
    $('#price-total').textContent=k.n?k.n+' shirt'+(k.n>1?'s':'')+' · $'+k.total:'';
    $('#summary').textContent=lines().join('\n');
    var d=$('#same'); d.hidden=!dup;
    if(dup){ d.querySelector('a').href=SHOP+'/products/'+s.handles[S.cut]; d.querySelector('span').textContent=p.name+' in '+s.name+' is the pairing we already make, for $'+(c.price-D.add)+'. No custom charge needed: '; }
    var b=$('#buy-now'); b.disabled=dup||!k.n; b.title=dup?'This pairing is already in the shop':!k.n?'Pick your sizes first':'';
    $('#sw-name').textContent=s.name+' · '+S.tone+' · '+c.name;
  }
  function lines(){ var c=CUT[S.cut], s=cur(), p=PL[S.design], q=S.qty[S.cut]||{};
    var z=c.sizes.filter(function(x){return q[x[0]]}).map(function(x){return x[0]+' × '+q[x[0]]}).join(', ');
    return ['Custom swim shirt','Colour set: '+s.name+' ('+(S.tone==='light'?'Light':'Dark')+')','Design: '+p.name+' · '+p.place,'Cut: '+c.name,'Sizes: '+(z||'none picked yet'),'Mockup link: '+link()]; }
  function render(){ swatches(); designs(); cuts(); draw(); refs(); order();
    $$('#view button').forEach(function(b){ var on=b.getAttribute('data-view')===S.view; b.classList.toggle('on',on); b.setAttribute('aria-pressed',on); });
    try{ history.replaceState(null,'','#'+hash()); }catch(e){} }

  document.addEventListener('click',function(e){
    var t=e.target.closest&&e.target.closest('[data-set],[data-tone],[data-design],[data-cut],[data-view]'); if(!t||!$('main').contains(t)) return;
    if(t.hasAttribute('data-set')) S.set=t.getAttribute('data-set');
    else if(t.hasAttribute('data-tone')) S.tone=t.getAttribute('data-tone');
    else if(t.hasAttribute('data-design')){ S.design=t.getAttribute('data-design'); S.view='front'; }
    else if(t.hasAttribute('data-cut')) S.cut=t.getAttribute('data-cut');
    else S.view=t.getAttribute('data-view');
    render();
  });
  $('#sizes').addEventListener('input',function(e){ var z=e.target.getAttribute('data-size'); if(!z) return; var v=Math.max(0,Math.min(99,parseInt(e.target.value,10)||0)); (S.qty[S.cut]=S.qty[S.cut]||{})[z]=v; order(); });
  function copy(text,st,msg){ var done=function(){ st.textContent=msg; setTimeout(function(){st.textContent='';},4000); };
    if(navigator.clipboard&&navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done,function(){ st.textContent='Could not copy; select the address bar and copy it by hand.'; }); else st.textContent='Copy is not available in this browser.'; }
  $('#copy-link').addEventListener('click',function(){ copy(link(),$('#link-status'),'Link copied. It reopens this shirt.'); });

  $('#buy-now').addEventListener('click',function(){
    var c=CUT[S.cut], q=S.qty[S.cut]||{}, st=$('#form-status'); if(same()) return;
    var f=document.createElement('form'), i=0; f.method='POST'; f.action=SHOP+'/cart/add'+(window.DS_SRC_UTM?'?'+window.DS_SRC_UTM:''); f.style.display='none';
    var add=function(k,v){ var e=document.createElement('input'); e.type='hidden'; e.name=k; e.value=v; f.appendChild(e); };
    var desc=lines().filter(function(l){ return !/^(Sizes|Mockup link):/.test(l); }).join(' · ');
    c.sizes.forEach(function(z){ var n=q[z[0]]||0; if(!n) return;
      add('items['+i+'][id]',z[2]); add('items['+i+'][quantity]',n);
      add('items['+i+'][properties][Your design]',desc); add('items['+i+'][properties][Mockup]',link());
      add('items['+i+'][properties][_design]','kind=swim&'+hash()); i++; });
    if(!i){ st.textContent='Pick your sizes first.'; return; }
    add('return_to','/cart'); document.body.appendChild(f); track('custom-swim-add-to-cart',{set:S.set+'-'+S.tone,design:S.design,cut:S.cut}); f.submit();
  });

  readHash(); render();
  window.addEventListener('hashchange',function(){ readHash(); render(); });
  if(document.fonts&&document.fonts.ready) document.fonts.ready.then(draw);
})();
