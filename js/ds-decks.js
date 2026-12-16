/* Make it yours decks (/custom/): every shirt line as a pile of compact shirt cards under a sticky bar.
   Approved by Eric on 4 Dec 2026 from the Design project's "Make It Yours Decks" test; this is that test, on the site.
   Line tabs, the Surface Interval set row, the 16 shirt colours (each with its preset inks), live names, a design counter,
   "Next set", "Top", and on every card "Customize this shirt", which opens the builder below on that design and colour.
   Data: id="decks-data" (tools/miy_decks.py). Art: custom/deck/, recoloured here with a CSS mask. */
(function(){
  var box=document.getElementById('decks'), K=null, V={};
  try{ K=JSON.parse(document.getElementById('decks-data').textContent); V=JSON.parse(document.getElementById('custom-data').textContent).v||{}; }catch(e){}
  if(!box||!K||!K.data){ if(box) box.hidden=true; return; }
  var $=function(id){ return document.getElementById(id); };
  var deck=$('dk-deck'), chips=$('dk-chips'), cols=$('dk-cols'), tabs=$('dk-tabs'), n1=$('dk-n1'), n2=$('dk-n2'), bar=$('dk-bar'), hint=$('dk-hint'), totop=$('dk-totop');
  var LINES=K.lines, COL=K.col, SCH=K.sch, DATA=K.data;
  var line=LINES[0][0], col=Math.max(0,COL.map(function(c){ return c[0]; }).indexOf('white')), cur=-1, cards=[], set='', sets=[];
  function u(p){ return p+(V[p]?'?v='+V[p]:''); }
  function esc(s){ return String(s).replace(/[&<>"]/g,function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
  function txt(s){ var a=esc(n1.value.trim()||'Sam'), b=esc(n2.value.trim()||'Chris'); return esc(s).replace(/\{(N|B|W)\}/g,a).replace(/\{(D|A|H)\}/g,b).replace(/\*(.+?)\*/g,'<span class="r">$1</span>'); }
  function slug(d){ return line==='si'?'si-'+d.c.toLowerCase():line==='sig'?d.a.replace(/^sig-/,''):d.a; }   /* the builder's name for the design */
  function takesNames(d){ return line==='si'&&/\{/.test(d.f.join('')+d.b.join('')); }

  function card(d){
    var s=COL[col][3], top='<div class="dk-top"><span>'+(d.c?d.c+' · ':'')+esc(d.t)+'</span>'+(d.sub?'<span class="dk-tag">'+esc(d.sub)+'</span>':'')+'</div>';
    var use='<button type="button" class="dk-use" data-back="'+esc(slug(d))+'">Customize this shirt</button>';
    /* Bubble Watcher (Eric, 16 Dec 2026): the tagline over the slogan on the chest, the DS mark at the foot of the back */
    if(line==='si'&&/^Bubble Watcher/.test(d.g||'')) return top+'<div class="dk-front"><div class="dk-lab">Front · left chest</div><img class="dk-ftg" src="'+u(SCH[s].tag)+'" width="720" height="232" alt="Do A Little Scuba"><p>'+d.f.map(txt).join('<br>')+'</p></div><div class="dk-back"><div class="dk-lab">Back</div>'+d.b.map(function(x){ return '<p>'+txt(x)+'</p>'; }).join('')+'<img class="dk-bmk" src="'+u(SCH[s].mark)+'" width="202" height="220" alt="DS mark"></div>'+use;
    if(line==='si') return top+'<div class="dk-front"><div class="dk-lab">Front · left chest</div><img src="'+u(SCH[s].mark)+'" width="202" height="220" alt="DS mark"><p>'+d.f.map(txt).join('<br>')+'</p></div><div class="dk-back"><div class="dk-lab">Back</div>'+d.b.map(function(x){ return '<p>'+txt(x)+'</p>'; }).join('')+'<img class="dk-tg" src="'+u(SCH[s].tag)+'" width="720" height="232" alt="Do A Little Scuba"></div>'+use;
    var ratio='style="aspect-ratio:'+d.w+'/'+d.h+'"';
    if(line==='n73') return top+'<div class="dk-artbox"><div class="dk-art" '+ratio+'><img loading="lazy" src="'+u('deck/'+d.a+(s==='A'?'-l':'-d')+'.webp')+'" width="'+d.w+'" height="'+d.h+'" alt="'+esc(d.t)+'"></div></div>'+use;
    if(line==='ow') return top+'<div class="dk-artbox"><div class="dk-art" '+ratio+' role="img" aria-label="'+esc(d.t)+'"><i style="--u:url(\''+u('deck/'+d.a+'-m.webp')+'\')"></i><i class="c" style="--u:url(\''+u('deck/'+d.a+'-c.webp')+'\')"></i></div></div>'+use;
    /* Signature Series and Certified-ish: black ink on the bright shirts, white on the dark ones and on Red */
    return top+'<div class="dk-artbox"><div class="dk-art" '+ratio+' role="img" aria-label="'+esc(d.t)+'"><i style="--u:url(\''+u('deck/'+d.a+'.webp')+'\')'+(s==='A'?';background:#111':'')+'"></i></div></div>'+use;
  }
  function render(){
    var L=DATA[line].filter(function(d){ return d.g===set; });
    deck.innerHTML='';
    cards=L.map(function(d,i){ var c=document.createElement('article'); c.className='dk-card'; c.style.zIndex=i+1; c.innerHTML=card(d); deck.appendChild(c); return c; });
    if(L.length&&sets.length>1){ var i=sets.indexOf(set), nx=sets[(i+1)%sets.length], b=document.createElement('button'); b.type='button'; b.className='dk-next'; b.textContent='Next set: '+nx+' →'; b.onclick=function(){ setSet(nx,true); }; deck.appendChild(b); }
    cur=-1; mark();
  }
  function toTop(){ window.scrollTo({top:window.scrollY+box.getBoundingClientRect().top}); }
  function setSet(g,jump){
    set=g; [].forEach.call(chips.children,function(b){ b.setAttribute('aria-current',b.getAttribute('data-g')===g?'true':'false'); });
    var b=[].filter.call(chips.children,function(x){ return x.getAttribute('data-g')===g; })[0]; if(b) chips.scrollTo({left:b.offsetLeft-chips.clientWidth/2+b.clientWidth/2});
    $('dk-names').hidden=!(line==='si'&&DATA.si.some(function(d){ return d.g===g&&takesNames(d); }));
    render(); size(); if(jump) toTop();
  }
  function setLine(k,jump){
    line=k; var m=LINES.filter(function(x){ return x[0]===k; })[0];
    [].forEach.call(tabs.children,function(b){ b.setAttribute('aria-selected',b.getAttribute('data-k')===k?'true':'false'); });
    hint.textContent=m[2];
    chips.innerHTML=''; sets=[]; DATA[k].forEach(function(d){ if(sets.indexOf(d.g)<0) sets.push(d.g); });
    sets.forEach(function(g){ var b=document.createElement('button'); b.type='button'; b.setAttribute('data-g',g); b.textContent=g+' · '+DATA[k].filter(function(d){ return d.g===g; }).length; b.onclick=function(){ setSet(g,true); }; chips.appendChild(b); });
    chips.hidden=sets.length<2; setSet(sets[0],jump); setCol(col);
  }
  function setCol(k){
    col=k; var c=COL[k], s=c[3], sc=SCH[s], st=box.style;
    st.setProperty('--shirt',c[2]); st.setProperty('--dki',sc.ink); st.setProperty('--dka',sc.acc); st.setProperty('--dkr',sc.rule);
    [].forEach.call(cols.children,function(b,i){ b.setAttribute('aria-pressed',i===k?'true':'false'); });
    var cb=cols.children[k]; if(cb) cols.scrollTo({left:cb.offsetLeft-cols.clientWidth/2+cb.clientWidth/2});   /* keep the chosen colour in view */
    $('dk-cap').textContent=c[1]+' · '+(line==='n73'?(s==='A'?'light art':'dark art'):(line==='sig'||line==='cert')?(s==='A'?'black ink':'white ink'):sc.label);
    render();
  }
  /* which card is on top of the pile: the last one whose natural place has scrolled up under the bar */
  function mark(){
    var y=-deck.getBoundingClientRect().top+bar.offsetHeight+38, t=0, i=0;
    cards.forEach(function(c,k){ if(y>=t) i=k; t+=c.offsetHeight+10; });
    if(i!==cur){ cur=i; $('dk-count').textContent=cards.length?(i+1)+' / '+cards.length:''; }
  }
  function size(){ box.style.setProperty('--dk-hh',bar.offsetHeight+'px'); }

  LINES.forEach(function(l){ var b=document.createElement('button'); b.type='button'; b.setAttribute('role','tab'); b.setAttribute('data-k',l[0]); b.textContent=l[1]; b.onclick=function(){ setLine(l[0],true); if(window.umami) try{ umami.track('custom-deck-line',{line:l[0]}); }catch(e){} }; tabs.appendChild(b); });
  COL.forEach(function(c,k){ var b=document.createElement('button'); b.type='button'; b.style.background=c[2]; b.title=c[1]; b.setAttribute('aria-label',c[1]); b.onclick=function(){ setCol(k); }; cols.appendChild(b); });
  n1.oninput=n2.oninput=render;
  deck.addEventListener('click',function(e){
    var b=e.target.closest&&e.target.closest('.dk-use'); if(!b||!window.DSCustom) return;
    window.DSCustom.pick({colour:COL[col][0], back:b.getAttribute('data-back'), n1:$('dk-names').hidden?null:n1.value.trim(), n2:$('dk-names').hidden?null:n2.value.trim()});
  });
  totop.onclick=toTop;
  addEventListener('scroll',function(){ var r=box.getBoundingClientRect(); totop.hidden=!(r.top<-300&&r.bottom>window.innerHeight*0.5); mark(); },{passive:true});
  addEventListener('resize',function(){ size(); mark(); });

  /* a line page's "Open Make it yours" link (#tab=...) opens that line's deck */
  var want=(new URLSearchParams(location.hash.slice(1)).get('tab')||'');
  var start={plates:'sig',signature:'sig',certs:'cert',certifiedish:'cert','certified-ish':'cert',aquatic:'si','surface-interval':'si',si:'si',offworld:'ow',n73:'n73'}[want]||LINES[0][0];
  setLine(start,false);
  if(document.fonts&&document.fonts.ready) document.fonts.ready.then(function(){ size(); mark(); });
})();
