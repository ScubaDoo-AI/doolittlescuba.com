/* Make it yours: the custom shirt builder (/custom/) and the custom hat builder (/custom/hats/).
   Each page carries its own choices and its data (id="custom-data"; the hats page also id="cap-preview"). */
(function(){
  var D=JSON.parse(document.getElementById('custom-data').textContent);
  var $=function(s,r){return (r||document).querySelector(s)}, $$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
  var SVGNS='http://www.w3.org/2000/svg', XL='http://www.w3.org/1999/xlink';
  var FONTS={hand:'"Almendra","Palatino Linotype",Palatino,Georgia,serif',plain:'"Alegreya Sans","Gill Sans","Trebuchet MS",system-ui,sans-serif',mono:'"IBM Plex Mono",ui-monospace,Menlo,Consolas,monospace'};
  /* One script, two pages (4 Dec 2026): /custom/ builds shirts, /custom/hats/ builds caps. The page says which with
     <body data-product>, and data-base is the path back to /custom/ for the art. An old cap link to /custom/ moves on. */
  var PAGE=document.body.getAttribute('data-product')==='cap'?'cap':'shirt', BASE=document.body.getAttribute('data-base')||'', DEFCOL=PAGE==='cap'?'navy':'white';   /* Eric, 4 Dec 2026: the shirt page opens on the White shirt, black print */
  function toHats(){ if(PAGE==='shirt'&&/(^|[#&])product=cap(&|$)/.test(location.hash)){ location.replace('/custom/hats/'+location.hash); return true; } return false; }
  if(toHats()) return;
  function tabList(t){ return t==='plates'?D.plates:t==='certs'?D.certs:t==='offworld'?(D.offworld||[]):t==='si'?SI:t==='n73'?N73:[]; }
  var S={product:PAGE,colour:DEFCOL,tab:'plates',back:'black-bart',bsize:'full',chest:'site',site:'black-bart',cpos:'left',sleeve:'shark',spos:'right',upper:'none',text:'',font:'hand',tpos:'chest',logo:null,view:'front',qty:{},ccert:'cert-night',n1:'',n2:'',capqty:0,capq:{SM:0,LXL:0},cf:'site',cs:'dsmark',csp:'left',cb:'tagline'};
  /* The decks (Design handoff, 4 Dec 2026): 16 shirt colours, each with a preset ink scheme; Surface Interval and
     1N73LL1G3NC3 join the plates, Certified-ish and Off-World as designs. Data: id="decks-data" (tools/miy_decks.py). */
  var K=null; try{ K=JSON.parse(document.getElementById('decks-data').textContent); }catch(e){}
  var SCH=(K&&K.sch)||{A:{ink:'#102A54',acc:'#DA291C',label:'navy ink, red accent'},B:{ink:'#FFFFFF',acc:'#DA291C',label:'white ink, red accent'},C:{ink:'#FFFFFF',acc:'#102A54',label:'white ink, navy accent'}};
  var SI=[], N73=[];
  var byId={}; D.plates.forEach(function(p){byId[p.slug]=p}); D.certs.forEach(function(c){byId[c.slug]=c}); (D.offworld||[]).forEach(function(c){c.ow=true; byId[c.slug]=c}); (D.extra||[]).forEach(function(p){byId[p.slug]=p});
  if(K&&PAGE==='shirt'){
    K.data.si.forEach(function(d){ var o={slug:'si-'+d.c.toLowerCase(),name:d.t,code:d.c,kind:'si',f:d.f,b:d.b,g:d.g}; SI.push(o); byId[o.slug]=o; });
    K.data.n73.forEach(function(d){ var o={slug:d.a,name:d.t,kind:'n73',w:d.w,h:d.h,sub:d.sub}; N73.push(o); byId[o.slug]=o; });
    K.data.ow.forEach(function(d){ if(byId[d.a]){ byId[d.a].mw=d.w; byId[d.a].mh=d.h; } });
  }
  function kindOf(){ var d=S.back!=='none'&&byId[S.back]; return d?(d.kind||(d.ow?'ow':d.flag?'sig':'cert')):''; }
  function scheme(){ var c=colour(); return (c&&c.sch)||(c&&c.dark?'B':'A'); }
  function hexOf(c){ return PAGE==='shirt'&&c.thex?c.thex:c.hex; }
  function nameOf(c){ return PAGE==='shirt'&&c.tname?c.tname:c.name; }
  /* names on Surface Interval shirts: {N} {B} {W} take the first name, {D} {A} {H} the second (as the order job reads them) */
  function nameSlots(d){ var t=(d.f.join(' ')+' '+d.b.join(' ')); return (/\{(N|B|W)\}/.test(t)?1:0)+(/\{(D|A|H)\}/.test(t)?1:0); }
  function esc(s){ return String(s).replace(/[&<>]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;'}[c]}); }
  function siText(s){ var a=esc(S.n1.trim()||'Sam'), b=esc(S.n2.trim()||'Chris'); return esc(s).replace(/\{(N|B|W)\}/g,a).replace(/\{(D|A|H)\}/g,b).replace(/\*(.+?)\*/g,'<span class="r">$1</span>'); }
  var MARKS={shark:{src:'art/mark.webp',wsrc:'art/mark-w.webp',w:D.marks.mark[0],h:D.marks.mark[1],blend:true,name:'Shark signature mark'},dsmark:{src:'art/ds-mark.webp',wsrc:'art/ds-mark-w.webp',w:D.marks['ds-mark'][0],h:D.marks['ds-mark'][1],blend:false,name:'DS mark'},seal:{src:'art/seal.webp',w:D.marks.seal[0],h:D.marks.seal[1],blend:false,name:'Seal'},stack:{src:'art/stack.webp',wsrc:'art/stack-w.webp',w:D.marks.stack[0],h:D.marks.stack[1],blend:false,name:'DS stacked lockup'},wordmark:{src:'art/wordmark.webp',wsrc:'art/wordmark-w.webp',w:D.marks.wordmark[0],h:D.marks.wordmark[1],blend:false,name:'Wordmark'}};
  function colour(){ return D.colours.filter(function(x){return x.slug===S.colour})[0]; }
  function dark(){ return !!colour().dark; }

  /* ---------- state from the link, if any ---------- */
  function fromHash(){
    if(toHats()) return;
    if(!location.hash || location.hash.length<3) return;
    var q=new URLSearchParams(location.hash.slice(1)), keys=['product','colour','tab','back','bsize','chest','site','cpos','sleeve','spos','upper','text','font','tpos','view','cf','cs','csp','cb','ccert','n1','n2'];
    keys.forEach(function(k){ if(q.has(k)) S[k]=q.get(k); });
    if(S.chest==='logo') S.chest='site'; if(S.sleeve==='logo') S.sleeve='shark'; if(S.upper==='logo') S.upper='none'; if(S.cf==='logo') S.cf='site'; if(S.cs==='logo') S.cs='dsmark'; if(S.cb==='logo') S.cb='tagline';
    if(S.cf==='shark') S.cf='dsmark'; if(S.cs==='shark'||S.cs==='seal'||S.cs==='logo') S.cs='dsmark'; if(S.cb==='shark') S.cb='dsmark';
    S.product=PAGE;
    if(S.back!=='none' && !byId[S.back]) S.back='black-bart';
    /* the collection tab: the line pages link here by line name; a link with a tab but no design opens that tab's first design */
    S.tab={certifiedish:'certs','certified-ish':'certs',signature:'plates',aquatic:'si','surface-interval':'si'}[S.tab]||S.tab; if(['plates','certs','si','offworld','n73','none'].indexOf(S.tab)<0) S.tab='plates';
    if(q.has('tab')&&!q.has('back')){ var tl0=tabList(S.tab); S.back=tl0.length?tl0[0].slug:(S.tab==='none'?'none':S.back); }
    if(S.back==='none') S.tab='none'; else if(tabList(S.tab).indexOf(byId[S.back])<0){ S.tab={sig:'plates',cert:'certs',ow:'offworld',si:'si',n73:'n73'}[kindOf()]; }
    if(!byId[S.site]) S.site='black-bart';
    if(!D.certs.some(function(c){return c.slug===S.ccert})) S.ccert='cert-night';
    if(PAGE==='shirt'&&D.gone&&D.gone[S.colour]) S.colour=D.gone[S.colour];   /* a retired shirt colour opens on the nearest of the 16 */
    if(!D.colours.some(function(c){return c.slug===S.colour})) S.colour=DEFCOL;
    S.n1=(S.n1||'').slice(0,12); S.n2=(S.n2||'').slice(0,10);
    S.text=(S.text||'').slice(0,28);
  }
  fromHash();
  window.addEventListener('hashchange',function(){ fromHash(); render(); });

  /* ---------- build the choice widgets ---------- */
  var sw=$('#swatches');
  D.colours.slice().sort(function(x,y){ return PAGE==='shirt'?((x.ord==null?99:x.ord)-(y.ord==null?99:y.ord)):0; }).forEach(function(c){ var b=document.createElement('button'); b.type='button'; b.className='sw'; b.setAttribute('data-colour',c.slug); b.setAttribute('aria-pressed','false'); b.innerHTML='<i style="background:'+hexOf(c)+'"></i><span>'+nameOf(c)+'</span>'; b.addEventListener('click',function(){S.colour=c.slug; render(); track('custom-colour',{colour:c.slug});}); sw.appendChild(b); });
  var sel=$('#chest-site'), sel2=$('#cap-site');
  D.plates.forEach(function(p){ [sel,sel2].forEach(function(x){ if(!x) return; var o=document.createElement('option'); o.value=p.slug; o.textContent=p.name; x.appendChild(o); }); });
  if(sel2) (D.extra||[]).forEach(function(p){ var o=document.createElement('option'); o.value=p.slug; o.textContent=p.name+' (Newnan)'; sel2.appendChild(o); });
  if(sel) sel.addEventListener('change',function(){ S.site=sel.value; render(); }); if(sel2) sel2.addEventListener('change',function(){ S.site=sel2.value; render(); });
  var selc=$('#chest-cert'); if(selc){ D.certs.forEach(function(c){ var o=document.createElement('option'); o.value=c.slug; o.textContent=c.name; selc.appendChild(o); }); selc.addEventListener('change',function(){ S.ccert=selc.value; render(); }); }
  $$('[data-capsize]').forEach(function(i){ i.addEventListener('input',function(){ S.capq[i.getAttribute('data-capsize')]=parseInt(i.value,10)||0; S.capqty=S.capq.SM+S.capq.LXL; summary(); }); });
  var sizes=$('#sizes'); if(sizes) D.sizes.forEach(function(z){ var d=document.createElement('div'); d.className='size'; d.innerHTML='<span>'+z+'</span><input type="number" min="0" max="500" inputmode="numeric" placeholder="0" aria-label="Quantity, size '+z+'" data-size="'+z+'">'; sizes.appendChild(d); });
  $$('#sizes input').forEach(function(i){ i.addEventListener('input',function(){ S.qty[i.getAttribute('data-size')]=parseInt(i.value,10)||0; summary(); }); });

  /* Back designs: one collection at a time, two rows shown, the rest behind "Show all" (no scrolling box inside the page). */
  var GOPEN=false, GN=6;
  function grid(){
    var g=$('#dgrid'); if(!g) return; g.innerHTML='';
    var more=$('#dgrid-more'), pick=$('#back-pick'), size=$('#bsize-row'), list=tabList(S.tab), d0=S.back!=='none'&&byId[S.back];
    if(pick) pick.textContent=d0?(d0.kind==='si'?d0.code+' '+d0.name+' · '+d0.g:d0.kind==='n73'?d0.name+' · 1N73LL1G3NC3':d0.name+(d0.flag?' plate · '+d0.place:d0.ow?' · Off-World Hunt Club':' · Certified-ish')):'No back print: the back stays plain';
    g.hidden=S.tab==='none'; if(size) size.hidden=S.tab==='none'||S.tab==='si'||S.tab==='n73';
    if(S.tab==='none'){ if(more) more.hidden=true; return; }
    list.forEach(function(d,i){
      var b=document.createElement('button'); b.type='button'; b.className='dz'+(S.back===d.slug?' on':''); b.setAttribute('role','option'); b.setAttribute('aria-selected',S.back===d.slug?'true':'false');
      if(d.kind==='si'){ b.className+=' dz-t'; b.innerHTML='<small>'+d.code+'</small><span>'+esc(d.name)+'</span><small>'+esc(d.f.join(' ').replace(/\*/g,'').replace(/\{(N|B|W)\}/g,'Sam').replace(/\{(D|A|H)\}/g,'Chris'))+'</small>'; }
      else if(d.kind==='n73') b.innerHTML='<img class="dz-n" src="'+u('deck/'+d.slug+'-l.webp')+'" width="'+d.w+'" height="'+d.h+'" loading="lazy" decoding="async" alt=""><span>'+esc(d.name)+'</span>';
      else
      b.innerHTML='<img src="'+u('t/'+d.slug+'.webp')+'" width="320" height="240" loading="lazy" decoding="async" alt=""><span>'+d.name+'</span>'+(d.place?'<small>'+d.place+'</small>':d.ow?'<small>'+d.text+'</small>':'');
      if(!GOPEN&&i>=GN) b.hidden=true;
      b.addEventListener('click',function(){ S.back=d.slug; if(d.flag && S.chest==='site') S.site=d.slug; render(); track('custom-back',{design:d.slug}); });
      g.appendChild(b);
    });
    if(more){ more.hidden=list.length<=GN; more.textContent=GOPEN?'Show fewer':'Show all '+list.length; more.setAttribute('aria-expanded',GOPEN?'true':'false'); }
  }
  var moreBtn=$('#dgrid-more'); if(moreBtn) moreBtn.addEventListener('click',function(){ GOPEN=!GOPEN; grid(); });

  /* chip groups: one attribute each */
  [['data-dtab','tab'],['data-bsize','bsize'],['data-chest','chest'],['data-cpos','cpos'],['data-sleeve','sleeve'],['data-spos','spos'],['data-upper','upper'],['data-font','font'],['data-tpos','tpos'],['data-cf','cf'],['data-cs','cs'],['data-csp','csp'],['data-cb','cb']].forEach(function(pair){
    $$('['+pair[0]+']').forEach(function(b){ b.addEventListener('click',function(){
      if(b.disabled) return; S[pair[1]]=b.getAttribute(pair[0]);
      if(S.product==='cap'){ var vv={cf:'front',cs:'side',csp:'side',cb:'back'}[pair[1]]; if(vv) S.view=vv; }   /* show the part of the cap being changed */
      if(pair[1]==='tab'){ GOPEN=false; if(S.tab==='none') S.back='none'; else { var tl=tabList(S.tab); if(S.back==='none'||!tl.some(function(x){return x.slug===S.back})) S.back=tl[0].slug; } }
      render(); }); });
  });
  $$('[data-view]').forEach(function(b){ b.addEventListener('click',function(){ S.view=b.getAttribute('data-view'); render(); }); });
  $('#line').addEventListener('input',function(e){ S.text=e.target.value.slice(0,28); render(); });
  [['#n1','n1'],['#n2','n2']].forEach(function(p){ var i=$(p[0]); if(i) i.addEventListener('input',function(){ S[p[1]]=i.value; render(true); }); });

  /* logo: read in the browser only */
  var logoIn=$('#logo'), logoPrev=$('#logo-prev'), logoClear=$('#logo-clear');
  logoIn.addEventListener('change',function(){
    var f=logoIn.files&&logoIn.files[0]; if(!f) return;
    if(f.size>6*1024*1024){ $('#form-status').textContent='That file is over 6 MB; a smaller export of the logo works better here.'; logoIn.value=''; return; }
    var r=new FileReader(); r.onload=function(){ var im=new Image(); im.onload=function(){ S.logo={src:r.result,w:im.naturalWidth||1,h:im.naturalHeight||1,name:f.name}; logoPrev.src=r.result; logoPrev.classList.add('show'); logoClear.hidden=false; if(S.product==='cap'){ if(S.cf!=='logo'&&S.cs!=='logo'&&S.cb!=='logo') S.cf='logo'; } else if(S.chest!=='logo'&&S.sleeve!=='logo'&&S.upper!=='logo'){ S.chest='logo'; } render(); track('custom-logo'); }; im.src=r.result; }; r.readAsDataURL(f);
  });
  logoClear.addEventListener('click',function(){ S.logo=null; logoIn.value=''; logoPrev.classList.remove('show'); logoClear.hidden=true; if(S.chest==='logo') S.chest='site'; if(S.sleeve==='logo') S.sleeve='shark'; if(S.upper==='logo') S.upper='none'; if(S.cf==='logo') S.cf='site'; if(S.cs==='logo') S.cs='dsmark'; if(S.cb==='logo') S.cb='tagline'; render(); });

  /* ---------- the mockup ---------- */
  function el(n,a){ var e=document.createElementNS(SVGNS,n); for(var k in a){ if(k==='href') e.setAttributeNS(XL,'xlink:href',a[k]); else e.setAttribute(k,a[k]); } return e; }
  function fit(w,h,maxW,maxH){ var s=Math.min(maxW/w,maxH/h); return [w*s,h*s]; }
  function u(p){ if(/^(data:|blob:|https?:|\/)/.test(p)) return p; return BASE+p+(D.v&&D.v[p]?'?v='+D.v[p]:''); }
  function img(src,w,h,cx,cy,maxW,maxH,blend,rot){
    var f=fit(w,h,maxW,maxH), e=el('image',{href:u(src),x:cx-f[0]/2,y:cy-f[1]/2,width:f[0],height:f[1],preserveAspectRatio:'xMidYMid meet'});
    if(blend) e.setAttribute('style',dark()?'filter:invert(1)':'mix-blend-mode:multiply');
    if(rot) e.setAttribute('transform','rotate('+rot+' '+cx+' '+cy+')');
    return e;
  }
  function markNode(key,cx,cy,maxW,maxH,rot){
    if(key==='logo'){ if(!S.logo) return null; return img(S.logo.src,S.logo.w,S.logo.h,cx,cy,maxW,maxH,false,rot); }
    var m=MARKS[key]; if(!m) return null; if(key==='dsmark'&&PAGE==='shirt'&&scheme()==='C') return img('deck/mark-c.webp',202,220,cx,cy,maxW,maxH,false,rot); var white=dark()&&m.wsrc; return img(white?m.wsrc:m.src,m.w,m.h,cx,cy,maxW,maxH,m.blend&&!white,rot);
  }
  function ink(){ return dark()?'#fff':(S.product==='cap'?'#333366':'#111'); }   /* light caps stitch in 1966 Navy */
  function siteBlock(p,cx,cy,width){
    /* chest block: flag over the site name and coordinates; set in type here, hand-drawn on the real shirt */
    var g=el('g',{transform:'translate('+cx+' '+cy+') scale('+(width/120)+')'}), fl=el('g',{transform:'translate(-26 -46)'});
    if(p.flag==='us'){ fl.appendChild(el('path',{d:'M2 3 L50 0 L52 28 L4 33 Z',fill:'#C8202A',stroke:'#1a1a1a','stroke-width':'1.2','stroke-linejoin':'round'})); fl.appendChild(el('path',{d:'M6 4 L46 26 L42 29 L4 8 Z',fill:'#fff'})); }
    else { fl.appendChild(el('path',{d:'M2 2 L26 1 L26 31 L3 32 Z',fill:'#fff',stroke:'#1a1a1a','stroke-width':'1.2','stroke-linejoin':'round'})); fl.appendChild(el('path',{d:'M26 1 L52 0 L42 16 L52 30 L26 31 Z',fill:'#1F4FA3',stroke:'#1a1a1a','stroke-width':'1.2','stroke-linejoin':'round'})); }
    g.appendChild(fl);
    var t=el('text',{x:0,y:2,'text-anchor':'middle','font-family':FONTS.hand,'font-weight':'700','font-size':'13',fill:ink()}); t.textContent=p.name; g.appendChild(t);
    var c=p.coords.split('  ');
    var t2=el('text',{x:0,y:13,'text-anchor':'middle','font-family':FONTS.mono,'font-size':'5.6',fill:ink()}); t2.textContent=c[0]; g.appendChild(t2);
    var t3=el('text',{x:0,y:20,'text-anchor':'middle','font-family':FONTS.mono,'font-size':'5.6',fill:ink()}); t3.textContent=c[1]||''; g.appendChild(t3);
    return g;
  }
  function textNode(cx,cy,maxW,size,rot){
    if(!S.text.trim()) return null;
    var t=el('text',{x:cx,y:cy,'text-anchor':'middle','font-family':FONTS[S.font],'font-weight':S.font==='hand'?'700':'500','font-size':size,fill:ink()}); t.textContent=S.text.trim();
    if(rot) t.setAttribute('transform','rotate('+rot+' '+cx+' '+cy+')');
    t.setAttribute('data-maxw',maxW); return t;
  }
  function shrink(svg){ $$('text[data-maxw]',svg).forEach(function(t){ var mw=parseFloat(t.getAttribute('data-maxw')); try{ var w=t.getComputedTextLength(); if(w>mw){ t.setAttribute('textLength',mw); t.setAttribute('lengthAdjust','spacingAndGlyphs'); } }catch(e){} }); }

  /* Surface Interval type on the mockup: the lines as on the deck card, wrapped to the print width, the punch word in the accent at 125% */
  var MEAS=null;
  function siType(G,lines,cx,y,maxW,fs,italic,sc,para){
    if(!MEAS) MEAS=document.createElement('canvas').getContext('2d');
    var fam='"IM Fell English",Georgia,serif', font=function(z){ return (italic?'italic ':'')+z+'px '+fam; }, lh=fs*1.16;
    lines.forEach(function(raw){
      var a=S.n1.trim()||'Sam', b=S.n2.trim()||'Chris', words=[];
      raw.replace(/\{(N|B|W)\}/g,a).replace(/\{(D|A|H)\}/g,b).split(/(\*.+?\*)/).forEach(function(seg){ if(!seg) return; var r=/^\*.+\*$/.test(seg), t=r?seg.slice(1,-1):seg;
        t.split(/( +)/).forEach(function(w){ if(w) words.push({t:w,r:r}); }); });
      var rows=[[]], wd=0;
      words.forEach(function(w){ MEAS.font=font(w.r?fs*1.25:fs); var ww=MEAS.measureText(w.t).width;
        if(wd+ww>maxW&&rows[rows.length-1].length&&w.t.trim()){ rows.push([]); wd=0; }
        if(!rows[rows.length-1].length&&!w.t.trim()) return;
        rows[rows.length-1].push(w); wd+=ww; });
      rows.forEach(function(row){ var t=el('text',{x:cx,y:y,'text-anchor':'middle','font-family':fam,'font-size':fs,fill:sc.ink}); if(italic) t.setAttribute('font-style','italic');
        row.forEach(function(w){ var s=document.createElementNS(SVGNS,'tspan'); s.textContent=w.t; if(w.r){ s.setAttribute('fill',sc.acc); s.setAttribute('font-size',fs*1.25); } t.appendChild(s); });
        t.setAttribute('xml:space','preserve'); t.style.whiteSpace='pre'; G.appendChild(t); y+=lh; });
      if(para) y+=fs*0.3;
    });
    return y-lh+fs*0.4;
  }
  function draw(){
    var F=$('#front-prints'), B=$('#back-prints'); F.innerHTML=''; B.innerHTML='';
    var kind=kindOf(), bd=S.back!=='none'&&byId[S.back], sc=SCH[scheme()];
    if(kind==='si'){
      /* Surface Interval: the DS mark over the slogan on the left chest; the story and the tagline on the back. Type is set here as on the deck card. */
      if(/^Bubble Watcher/.test(bd.g||'')){   /* Bubble Watcher (Eric, 16 Dec 2026): tagline on the chest, the DS mark at the foot of the back */
        F.appendChild(el('image',{href:u(sc.tag),x:383-46,y:206,width:92,height:92*232/720,preserveAspectRatio:'xMidYMid meet'}));
        siType(F,bd.f,383,250,124,9.4,true,sc,false);
        var bb=siType(B,bd.b,300,208,204,11.6,false,sc,true);
        B.appendChild(img(sc.mark,202,220,300,Math.max(bb+28,439),37,40,false,0));   /* 2 in tall, foot 15.5 in down the area */
        return;
      }
      F.appendChild(img(sc.mark,202,220,383,222,40,44,false,0));
      siType(F,bd.f,383,258,124,9.4,true,sc,false);
      var by=siType(B,bd.b,300,208,204,11.6,false,sc,true);
      B.appendChild(el('image',{href:u(sc.tag),x:300-52,y:by+4,width:104,height:104*232/720,preserveAspectRatio:'xMidYMid meet'}));
      return;
    }
    /* sleeves: wearer's right = viewer's left on the front view */
    /* the mark sits along the arm hole: just inside the sleeve hem, turned to follow it */
    var sleeveFront={right:{cx:96,cy:236,rot:63},left:{cx:504,cy:236,rot:-63}}, sleeveBack={right:{cx:504,cy:236,rot:-63},left:{cx:96,cy:236,rot:63}};
    var chest={left:{cx:383,cy:248,w:104,h:104},center:S.chest==='cert'?{cx:300,cy:310,w:216,h:200}:{cx:300,cy:296,w:180,h:150}}[S.cpos];
    /* chest */
    var cn=null;
    if(kind==='n73'){ chest={cx:300,cy:300,w:210,h:210}; cn=img('deck/'+bd.slug+(scheme()==='A'?'-l':'-d')+'.webp',bd.w,bd.h,300,300,210,210,false,0); }   /* 1N73LL1G3NC3 art prints on the front, in its own colours */
    else if(S.chest==='site') cn=siteBlock(byId[S.site],chest.cx,chest.cy,S.cpos==='left'?100:170);
    else if(S.chest==='cert'){ var cd=byId[S.ccert]; cn=img('art/'+cd.slug+'.webp',cd.w,cd.h,chest.cx,chest.cy,chest.w,chest.h,true,0); }
    else if(S.chest!=='none') cn=markNode(S.chest,chest.cx,chest.cy,chest.w,chest.h,0);
    if(cn) F.appendChild(cn);
    /* text under the chest print */
    if(S.tpos==='chest'&&kind==='n73'){ var tn7=textNode(300,300+fit(bd.w,bd.h,210,210)[1]/2+24,220,16,0); if(tn7) F.appendChild(tn7); }
    else if(S.tpos==='chest'){ var fh=S.chest==='cert'?fit(byId[S.ccert].w,byId[S.ccert].h,chest.w,chest.h)[1]:chest.h; var ty=S.cpos==='left'?(S.chest==='none'?248:S.chest==='site'?292:chest.cy+fh/2+16):(S.chest==='none'?300:chest.cy+fh/2+22); var tn=textNode(chest.cx,ty,S.cpos==='left'?116:220,S.cpos==='left'?11:16,0); if(tn) F.appendChild(tn); }
    /* sleeve */
    var sf=sleeveFront[S.spos], sb=sleeveBack[S.spos];
    if(S.sleeve!=='none'){ var sn=markNode(S.sleeve,sf.cx,sf.cy,58,36,sf.rot); if(sn) F.appendChild(sn); var sn2=markNode(S.sleeve,sb.cx,sb.cy,58,36,sb.rot); if(sn2) B.appendChild(sn2); }
    /* text on the other sleeve */
    if(S.tpos==='sleeve'){ var o=S.spos==='right'?'left':'right', of=sleeveFront[o], ob=sleeveBack[o]; var t1=textNode(of.cx,of.cy+3,60,9,of.rot); if(t1) F.appendChild(t1); var t2=textNode(ob.cx,ob.cy+3,60,9,ob.rot); if(t2) B.appendChild(t2); }
    /* upper back mark or line */
    var hasUpper=(S.upper!=='none'&&(S.upper!=='logo'||S.logo))||(S.tpos==='upper'&&S.text.trim());
    if(S.upper!=='none'){ var un=markNode(S.upper,300,S.tpos==='upper'&&S.text.trim()?172:188,150,62,0); if(un) B.appendChild(un); }
    if(S.tpos==='upper'){ var tu=textNode(300,S.upper!=='none'&&S.upper!=='logo'||(S.upper==='logo'&&S.logo)?222:196,260,15,0); if(tu) B.appendChild(tu); }
    /* back design */
    if(kind==='ow'&&bd.mw){   /* Off-World: the text in the main ink, the punch word in the accent (two layers cut from the art) */
      var of=fit(bd.mw,bd.mh,200,250), ot=hasUpper?242:196, ox=300-of[0]/2;
      [['m',sc.ink],['c',sc.acc]].forEach(function(l){ var id='owk-'+l[0], mk=el('mask',{id:id,maskUnits:'userSpaceOnUse',x:ox,y:ot,width:of[0],height:of[1]}); mk.setAttribute('style','mask-type:alpha');
        mk.appendChild(el('image',{href:u('deck/'+bd.slug+'-'+l[0]+'.webp'),x:ox,y:ot,width:of[0],height:of[1],preserveAspectRatio:'xMidYMid meet'})); B.appendChild(mk);
        B.appendChild(el('rect',{x:ox,y:ot,width:of[0],height:of[1],fill:l[1],mask:'url(#'+id+')'})); });
    } else
    if(kind!=='n73' && S.back!=='none' && byId[S.back]){ var d=byId[S.back], full=S.bsize==='full', mw=full?200:140, mh=full?250:150, f=fit(d.w,d.h,mw,mh), top=hasUpper?242:196; /* top edge about 4 in. below the collar, like a printed back */ var bsrc='art/'+d.slug+'.webp', bw=d.w, bh=d.h, bbl=true; if(full&&d.flag){ bsrc='art/'+d.slug+'-back.webp'; bw=750; bh=1000; f=fit(bw,bh,mw,mh); } if(d.ow){ bbl=false; if(dark()) bsrc='art/'+d.slug+'-w.webp'; } /* Off-World art keeps its red: no blend, a white-ink twin on dark garments */ /* a plate's full back is the whole print: plate plus facts, species and water; the smaller upper-back print is the plate alone */ var bn=img(bsrc,bw,bh,300,top+f[1]/2,mw,mh,bbl,0); B.appendChild(bn); }
    shrink($('#tee'));
  }

  /* Cap preview on real photos (21 Nov 2026): Printful's studio photo of the blank Flexfit 6277 in the chosen colour, with the
     stitch files the order uses laid on it at true size, where Printful embroiders them (custom/cap-preview.json, written by
     tools/cap_preview.py). A file is fitted to its area, top-aligned and centred, as tools/custom_cap.py positions it. */
  var CP=null; try{ CP=JSON.parse($('#cap-preview').textContent); }catch(e){}
  function capArea(k){ return CP&&CP.areas[k]; }
  function capPlace(G,view,k,src,wIn,hIn){
    var A=capArea(k); if(!A||A.view!==view) return;
    var r=A.rect, ppi=r[2]/A.inches[0], sc=Math.min(1,A.inches[0]/wIn,A.inches[1]/hIn), w=wIn*sc*ppi, h=hIn*sc*ppi;
    G.appendChild(el('image',{href:src,x:r[0]+(r[2]-w)/2,y:r[1],width:w,height:h,preserveAspectRatio:'xMidYMid meet'}));
  }
  function capArt(G,view,k,a){ if(a) capPlace(G,view,k,u(a.src),a.w,a.h); }
  function capLogo(G,view,k){ if(!S.logo) return; var A=capArea(k); if(!A) return; var f=fit(S.logo.w,S.logo.h,A.inches[0],A.inches[1]); capPlace(G,view,k,S.logo.src,f[0],f[1]); }
  function capText(G,view,k,twoLines){
    var A=capArea(k), tx=S.text.trim(); if(!A||A.view!==view||!tx) return;
    var r=A.rect, cls=CP.cls[S.colour]||'dark', lines=[tx];
    if(twoLines&&tx.length>12&&tx.indexOf(' ')>0){ var sp=[], i; for(i=0;i<tx.length;i++) if(tx[i]===' ') sp.push(i); var mid=sp.reduce(function(m,x){return Math.abs(x-tx.length/2)<Math.abs(m-tx.length/2)?x:m},sp[0]); lines=[tx.slice(0,mid),tx.slice(mid+1)]; }
    var fs=Math.min(r[3]/(lines.length*1.18), r[2]/Math.max.apply(null,lines.map(function(l){return Math.max(l.length,4)*0.56})));
    lines.forEach(function(l,i){ var t=el('text',{x:r[0]+r[2]/2,y:r[1]+fs*0.86+i*fs*1.18,'text-anchor':'middle','font-family':FONTS[S.font],'font-weight':S.font==='hand'?'700':'500','font-size':fs.toFixed(1),fill:CP.ink[cls]}); t.textContent=l; t.setAttribute('data-maxw',r[2]); G.appendChild(t); });
  }
  function drawCap(){
    var G=$('#cap-prints'); G.innerHTML=''; if(!CP) return;
    var cls=CP.cls[S.colour]||'dark', view=S.view==='side'?S.csp:(S.view==='back'?'back':'front'), ph=(CP.photos[S.colour]||CP.photos.navy)[view];
    $('#cap-photo').setAttributeNS(XL,'xlink:href',u(ph)); $('#cap-photo').setAttribute('href',u(ph));
    $('#cap').setAttribute('aria-label','Cap mockup: '+colour().name+' Flexfit 6277, '+(S.view==='side'?S.csp+' side':S.view));
    /* front: a catalog site front, a brand front, your line (large front), or your logo */
    if(S.cf==='site') capArt(G,view,'embroidery_front',(CP.art['site:'+S.site]||{})[cls]);
    else if(CP.art['mark:'+S.cf]) capArt(G,view,'embroidery_front',CP.art['mark:'+S.cf][cls]);
    else if(S.cf==='line') capText(G,view,'embroidery_front_large',true);
    else if(S.cf==='logo') capLogo(G,view,'embroidery_front');
    /* side: the DS mark on the chosen side panel (seen in the side view) */
    if(S.cs==='dsmark') capArt(G,view,'embroidery_'+S.csp,CP.art['side:dsmark'][cls]);
    /* back: the tagline, the DS mark, your line or your logo, low on the back panel */
    if(S.cb==='tagline'||S.cb==='dsmark') capArt(G,view,'embroidery_back',CP.art['back:'+S.cb][cls]);
    else if(S.cb==='line') capText(G,view,'embroidery_back',true);
    else if(S.cb==='logo') capLogo(G,view,'embroidery_back');
    shrink($('#cap'));
  }

  var DS={dsmark:1,seal:1,stack:1};
  var CAPBRAND={dsmark:1,seal:1,stack:1,wordmark:1};   /* cap fronts that are Doolittle Scuba branding */   /* the seal and the stacked lockup carry the DS mark inside them */
  function plateBack(){ return S.product!=='cap' && S.back!=='none' && !!(byId[S.back]&&byId[S.back].flag); }
  function ensureMark(){
    var note=$('#mark-note'); note.textContent='';
    if(S.product!=='cap'){ var kk=kindOf();
      if(kk==='si') return;                                   /* a Surface Interval shirt carries the DS mark on the chest already */
      if(kk==='n73'){ if(S.chest!=='none'){ S.pchest=S.chest; S.chest='none'; } }   /* the front is the art */
      else if(S.pchest){ S.chest=S.pchest; S.pchest=null; } }
    if(S.product==='cap'){
      /* Eric, 14 Nov: every custom cap carries Doolittle Scuba branding (a DS logo front or the DS mark); the side DS mark is
         the preferred place, so it is the default and the fix. No seal on the side; a customer logo means the DS mark goes on the side. */
      if(S.cs==='seal'||S.cs==='logo') S.cs='dsmark';
      if((S.cf==='logo'||S.cb==='logo')&&S.cs!=='dsmark'){ S.cs='dsmark'; note.textContent='Your logo is on the cap, so the DS mark goes on the side.'; return; }
      if(CAPBRAND[S.cf]||S.cs==='dsmark'||S.cb==='dsmark') return;
      S.cs='dsmark'; note.textContent='Every cap carries Doolittle Scuba branding: the DS mark went on the side.';
      return;
    }
    /* the shark mark belongs to Signature Series shirts only (a plate on the back) */
    if(!plateBack()){
      var swapped=false;
      ['chest','sleeve','upper'].forEach(function(k){ if(S[k]==='shark'){ S[k]='dsmark'; swapped=true; } });
      if(swapped) note.textContent='The shark mark is for Signature Series backs; the DS mark took its place.';
    }
    /* a logo or your own artwork on the chest: the DS mark goes on the sleeve, always (Eric, 13 Nov) */
    /* and no shark signature with it, even on a Signature Series back: the signature belongs to our own artwork */
    if(S.chest==='logo'){ var msg=''; if(S.upper==='shark'){ S.upper='none'; msg=' The shark signature stays off a logo shirt.'; }
      if(S.sleeve!=='dsmark'){ S.sleeve='dsmark'; msg='Your logo is on the chest, so the DS mark goes on the sleeve.'+msg; }
      if(msg) note.textContent=msg.trim(); return; }
    var has=function(k){ return S[k]==='shark'||DS[S[k]]; };
    if(has('chest')||has('sleeve')||has('upper')) return;
    var m=plateBack()?'shark':'dsmark', nm=m==='shark'?'the shark mark':'the DS mark';
    if(S.sleeve==='none'){ S.sleeve=m; note.textContent='Every shirt carries '+nm+': it went on the sleeve.'; }
    else if(S.upper==='none'){ S.upper=m; note.textContent='Every shirt carries '+nm+': it went on the upper back.'; }
    else { S.sleeve=m; note.textContent='Every shirt carries '+nm+': the sleeve is now '+nm+'.'; }
  }

  function certBack(){ return S.product!=='cap' && S.back!=='none' && !!(byId[S.back]&&!byId[S.back].flag); }
  /* For reference while building: the design's catalog shirt (the shop's own mockups), front, back and sleeve turning over.
     The edition follows the shirt colour: the light one on bright shirts, the dark one on dark shirts, whichever exists. */
  var REF={key:'',i:0,views:[],timer:null}, RVIEWS=[['front','Front'],['back','Back'],['side','Sleeve']];
  function refPaint(){ var v=REF.views[REF.i]; if(!v) return; $('#ref-img').src=v[0]; $('#ref-img').alt=REF.name+' catalog shirt, '+v[1].toLowerCase(); $('#ref-view').textContent=v[1]+' · '+(REF.i+1)+' of '+REF.views.length+' · tap the photo for the next view'; }
  function refShow(){
    var box=$('#ref'); if(!box||!K||!K.ref) return;
    var d=S.back!=='none'&&byId[S.back], r=d&&K.ref[d.slug], ed=r&&(scheme()==='A'?(r.l||r.d):(r.d||r.l)), key=ed||'';
    if(key===REF.key) return; REF.key=key; clearInterval(REF.timer); box.hidden=!ed; if(!ed) return;
    REF.i=0; REF.name=d.name; REF.views=RVIEWS.map(function(v){ return [K.cdn+ed+'-'+v[0]+'.webp?width=600',v[1]]; });
    REF.views.forEach(function(v){ var im=new Image(); im.src=v[0]; });
    $('#ref-name').textContent=d.name+(r.l&&r.d?(ed===r.l?' · light edition':' · dark edition'):'');
    refPaint();
    if(!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)) REF.timer=setInterval(function(){ REF.i=(REF.i+1)%REF.views.length; refPaint(); },3200);
  }
  var refBtn=$('#ref-btn'); if(refBtn) refBtn.addEventListener('click',function(){ if(!REF.views.length) return; REF.i=(REF.i+1)%REF.views.length; refPaint(); });
  function show(s,on){ var n=$(s); if(n) n.style.display=on?'':'none'; }
  function setVal(s,v){ var n=$(s); if(n) n.value=v; }
  function lock(s,on,why){ var n=$(s); if(n){ n.disabled=on; n.title=on?why:''; } }
  function lockSeries(){
    if(S.product==='cap') return; var R=seriesRoute();
    if(R){ if(!S.lk) S.lk={chest:S.chest,sleeve:S.sleeve,spos:S.spos,upper:S.upper,text:S.text,tpos:S.tpos};
      S.chest=R.ser==='OW'?'dsmark':'none'; S.sleeve=R.ser==='N73'?'dsmark':'none'; S.spos='right'; S.upper='none'; S.text=''; }
    else if(S.lk){ var k; for(k in S.lk) S[k]=S.lk[k]; S.lk=null; }
  }
  function render(keepNames){
    lockSeries();
    ensureMark();
    /* Eric, 4 Dec 2026: nothing prints centre chest except 1N73LL1G3NC3 (its art is drawn full front on its own). Chest prints are left chest;
       an old link asking for a centre print or a Certified-ish front opens on the left-chest site block. */
    if(S.product!=='cap'){ if(S.chest==='cert') S.chest='site'; S.cpos='left'; }
    if(certBack()) S.bsize='full';   /* a Certified-ish design is full front or full back, nothing smaller */
    var cap=S.product==='cap', c=colour();
    if(!cap&&S.view==='side') S.view='front';
    if(!c||(cap&&!c.cap)||(!cap&&c.cap&&!c.tee)){ S.colour=DEFCOL; c=colour(); }
    var tee=$('#tee'), capS=$('#cap');
    if(tee) tee.style.setProperty('--tee',hexOf(c)); if(capS) capS.style.setProperty('--cap',c.hex);
    $('#sw-name').textContent=nameOf(c)+(cap?' cap':'');
    if(!cap){ var kd=kindOf(), bdd=S.back!=='none'&&byId[S.back], sch=scheme(), slots=kd==='si'?nameSlots(bdd):0;
      var hide=function(s,on){ var n=$(s); if(n) n.hidden=on; };
      var rt=!!seriesRoute(); hide('#st-chest',kd==='si'||kd==='n73'||rt); hide('#st-sleeve',kd==='si'||rt); hide('#st-upper',kd==='si'||rt); hide('#st-text',kd==='si'||rt); hide('#st-logo',kd==='si'||rt);
      hide('#st-names',!slots); hide('#n2-f',slots<2);
      var i1=$('#n1'), i2=$('#n2'); if(i1){ i1.maxLength=slots>1?10:12; if(!keepNames){ i1.value=S.n1; i2.value=S.n2; } }
      var inote=$('#ink-note'); if(inote) inote.textContent=rt?nameOf(c)+' prints the '+SERN[seriesRoute().ser]+' design exactly as the catalog shirt has it, in its '+(sch==='A'?'light-shirt':'dark-shirt')+' inks, placed as shown.':nameOf(c)+' prints in '+(kd==='n73'?(sch==='A'?'its light art':'its dark art'):(kd==='sig'||kd==='cert')?(sch==='A'?'black ink':'white ink'):SCH[sch].label)+'. The inks are set by the shirt colour.';
    }
    $$('.sw').forEach(function(b){ var col=D.colours.filter(function(x){return x.slug===b.getAttribute('data-colour')})[0]; b.hidden=cap?!col.cap:(!!col.cap&&!col.tee); });
    $$('.sw').forEach(function(b){ var on=b.getAttribute('data-colour')===S.colour; b.classList.toggle('on',on); b.setAttribute('aria-pressed',on); });
    [['data-dtab','tab'],['data-bsize','bsize'],['data-chest','chest'],['data-cpos','cpos'],['data-sleeve','sleeve'],['data-spos','spos'],['data-upper','upper'],['data-font','font'],['data-tpos','tpos'],['data-view','view'],['data-cf','cf'],['data-cs','cs'],['data-csp','csp'],['data-cb','cb']].forEach(function(pair){
      $$('['+pair[0]+']').forEach(function(b){ var on=b.getAttribute(pair[0])===S[pair[1]]; b.classList.toggle('on',on); b.setAttribute('aria-pressed',on); });
    });
    /* a choice that cannot be used is not shown: "Your logo" appears once a logo is added, the shark mark with a Signature Series back */
    $$('[data-needs-logo]').forEach(function(b){ b.disabled=!S.logo; b.hidden=!S.logo; });
    $$('[data-needs-plate]').forEach(function(b){ b.disabled=!plateBack(); b.hidden=!plateBack(); });
    show('#cap-site-row',S.cf==='site'); setVal('#cap-site',S.site); setVal('#cap-qty-sm',S.capq.SM||''); setVal('#cap-qty-lxl',S.capq.LXL||'');
    show('#cap-side-row',S.cs!=='none');
    suggest(c);
    show('#chest-site-row',S.chest==='site'); setVal('#chest-site',S.site);
    show('#chest-cert-row',S.chest==='cert'); setVal('#chest-cert',S.ccert);
    show('#chest-pos-row',S.chest!=='none'); show('#sleeve-pos-row',S.sleeve!=='none');
    lock('#bsize-upper',certBack(),'A Certified-ish or Off-World design goes full back, not smaller');
    lock('#cpos-left',S.chest==='cert','A Certified-ish design goes full front, not on the pocket');
    $('#line').value=S.text;
    show('#tee-front',S.view==='front'); show('#tee-back',S.view==='back');
    grid(); if(cap) drawCap(); else { draw(); refShow(); } summary();
  }

  /* ---------- colour suggestion: the red diver-down flag sits better on cool colours, the blue alpha flag on warm ones ---------- */
  function suggest(c){
    var note=$('#sug-note'), kq=S.product==='cap'?'':kindOf(), flag=(S.product==='cap'?S.cf==='site':(S.chest==='site'&&kq!=='si'&&kq!=='n73'))?byId[S.site].flag:null;
    $$('.sw').forEach(function(b){ b.classList.remove('sug'); });
    if(!flag){ note.innerHTML=''; return; }
    var want=flag==='us'?'cool':'warm', flagName=flag==='us'?'red diver-down flag':'blue alpha flag', tone=flag==='us'?'cooler':'warmer';
    $$('.sw').forEach(function(b){ var col=D.colours.filter(function(x){return x.slug===b.getAttribute('data-colour')})[0]; if(col.tone===want||col.tone==='neutral') b.classList.add('sug'); });
    var names=D.colours.filter(function(x){return x.tone===want&&(PAGE==='cap'?x.cap:(!x.cap||x.tee))}).map(function(x){return nameOf(x)}).join(', ');
    var head='<b>Suggested with the '+byId[S.site].name+' block:</b> the '+tone+' colours (marked &middot;), '+names+', and the neutrals. The '+flagName+' clashes less there.';
    if(c.tone===want||c.tone==='neutral') note.innerHTML=head+' <b>'+nameOf(c)+'</b> is one of them.';
    else note.innerHTML=head+' <b>'+nameOf(c)+'</b> is a '+(c.tone==='warm'?'warm':'cool')+' colour, so the flag will fight it a little. Your call; it still prints fine.';
  }

  /* ---------- the request ---------- */
  function cname(){ return nameOf(colour()); }
  function label(k){ return k==='none'?'none':k==='site'?'Site block, '+byId[S.site].name:k==='cert'?'Certified-ish, '+byId[S.ccert].name+' (full front)':k==='logo'?'your logo'+(S.logo?' ('+S.logo.name+')':''):k==='tagline'?'Do - A - Little Scuba':k==='line'?'your line "'+S.text.trim()+'"':MARKS[k]?MARKS[k].name:k; }
  function lines(){
    var L=[];
    if(S.product==='cap'){
      L.push('Item: Flexfit 6277 fitted cap, '+cname());
      L.push('Front: '+label(S.cf)); L.push('Side: '+label(S.cs)+(S.cs==='none'?'':', '+S.csp+' side')); L.push('Back: '+label(S.cb));
      if(S.text.trim()&&(S.cf==='line'||S.cb==='line')) L.push('Lettering: '+{hand:'hand-lettered',plain:'plain',mono:'mono'}[S.font]);
      if(S.logo) L.push('Logo: '+S.logo.name+' (attached to this email)');
      L.push('Brand mark: '+(S.cs==='dsmark'?'DS mark on the side':CAPBRAND[S.cf]?label(S.cf)+' on the front':label(S.cb)+' on the back'));
      L.push('Sizes: '+(S.capqty>0?['SM','LXL'].filter(function(z){return S.capq[z]>0}).map(function(z){return (z==='SM'?'S/M':'L/XL')+' x '+S.capq[z]}).join(', '):'(not filled in yet)'));
      var cp=price();
      if(hasLogo()) L.push('Price: wholesale quote by quantity, plus the one-time embroidery digitization of the logo (the embroiderer\'s fee + $0.50, once per design: not charged again for a logo we have already digitized)');
      else { L.push('Price: $'+cp.each+' each ('+cp.why+')'+(cp.n?' · '+cp.n+' cap'+(cp.n>1?'s':'')+' = $'+(cp.total-cp.fee):''));
        if(cp.fee) L.push('Embroidery digitization: $'+cp.fee.toFixed(2)+' once for this design ('+cp.newp+' new stitch file'+(cp.newp>1?'s':'')+'), however many caps'); }
      L.push('Mockup link: '+link()); return L;
    }
    L.push('Garment: Comfort Colors 1717, '+cname());
    var kd=kindOf(), bd=S.back!=='none'&&byId[S.back], sch=scheme();
    L.push('Inks: '+(kd==='n73'?(sch==='A'?'the light art':'the dark art'):(kd==='sig'||kd==='cert')?(sch==='A'?'black ink':'white ink'):SCH[sch].label)+' (set by the shirt colour)');
    if(kd==='si'){
      L.push('Design: Surface Interval '+bd.code+' '+bd.name+' ('+bd.g+')'); L.push('Front: DS mark over the slogan, left chest'); L.push('Back: the story, with the Do A Little Scuba tagline');
      var ns=nameSlots(bd); if(ns) L.push('Name'+(ns>1?'s':'')+': '+(ns>1?((S.n1.trim()||'(first name not filled in)')+' / '+(S.n2.trim()||'(second name not filled in)')):(S.n1.trim()||'(not filled in yet)')));
    } else {
    if(kd==='n73'){ L.push('Front: 1N73LL1G3NC3 '+bd.name+', full front'); L.push('Back: no back print'); } else {
    L.push('Back: '+(S.back==='none'?'no back print':byId[S.back].name+(byId[S.back].flag?' plate':byId[S.back].ow?' (Off-World Hunt Club)':' (Certified-ish)')+', '+(S.bsize==='full'?'full back':'upper back, smaller')));
    L.push('Chest: '+label(S.chest)+(S.chest==='none'?'':', '+(S.cpos==='left'?'left chest':'centre chest')));
    }
    L.push('Sleeve: '+label(S.sleeve)+(S.sleeve==='none'?'':', '+S.spos+' sleeve, along the arm hole'));
    L.push('Upper back: '+label(S.upper));
    var isB=function(k){ return S[k]==='shark'||DS[S[k]]; };
    L.push('Brand mark: '+(isB('chest')?label(S.chest)+' on the chest':isB('sleeve')?label(S.sleeve)+' on the sleeve':label(S.upper)+' on the upper back'));
    if(S.text.trim()) L.push('Your line: "'+S.text.trim()+'" in '+{hand:'hand-lettered',plain:'plain',mono:'mono'}[S.font]+' lettering, '+{chest:'under the chest print',upper:'upper back',sleeve:'on the other sleeve'}[S.tpos]);
    }
    if(S.logo) L.push('Logo: '+S.logo.name+' (attached to this email)');
    var q=D.sizes.filter(function(z){return S.qty[z]>0}).map(function(z){return z+' x '+S.qty[z]});
    L.push('Sizes: '+(q.length?q.join(', '):'(not filled in yet)'));
    var p=price(); if(hasLogo()){ var shop=($('#c-shop')&&$('#c-shop').value.trim())||'(shop name not filled in)'; L.unshift('Wholesale / dive shop logo shirts for: '+shop); L.push('Price: wholesale quote by quantity'); }
    else L.push('Price: $'+p.each+' each, $'+p.big+' in 2XL and 3XL ('+p.why+')'+(p.n?' · '+p.n+' shirt'+(p.n>1?'s':'')+' = $'+p.total:''));
    L.push('Mockup link: '+link());
    return L;
  }
  function link(){
    var q=new URLSearchParams(); (S.product==='cap'?['product','colour','site','cf','cs','csp','cb','text','font']:kindOf()==='si'?['colour','tab','back','n1','n2']:['colour','tab','back','bsize','chest','site','ccert','cpos','sleeve','spos','upper','text','font','tpos']).forEach(function(k){ if(S[k]!==undefined&&S[k]!==null&&S[k]!=='') q.set(k,S[k]); });
    return location.origin+location.pathname+'#'+q.toString();
  }
  /* ---------- the price ---------- */
  /* Catalog tee $42 ($45 in 2XL and 3XL), catalog site cap $35 (Flexfit 6277). Personalization, either product: +$5 for your design and colour, +$6 when a line of your own or your logo goes on it. */
  var PRICE={base:42,big:45,bigFrom:['2XL','3XL'],cap:35,tierA:5,tierB:6};
  /* One editor for every Make it yours tee (Eric, 8 Dec 2026: "all the make it yours shirts combined into a full design and
     shirt editor"). Off-World Hunt Club, 1N73LL1G3NC3 and Surface Interval · Boat Banter designs go to the cart as the series
     custom tee (SKU DS-CU-<SER>-<L|D>-<size>, tools/series_custom.py in the custom-orders job): the catalog print, same
     placements and inks as the catalog shirt (light shirts the light-line inks, dark and red shirts the white inks), on the
     chosen colour. Their extra placements are locked while one of them is picked. Series price + $5, +$3 in 2XL and 3XL; Boat Banter at the catalog price since the regular tee comes in every colour too (Eric, 31 Dec 2026). */
  var SERV={OW:{p:43,L:[51117318996154,51117319028922,51117319061690,51117319094458,51117319127226,51117319159994],D:[51117319192762,51117319225530,51117319258298,51117319291066,51117319323834,51117319356602]},
    N73:{p:41,L:[51117329023162,51117329055930,51117329088698,51117329121466,51117329154234,51117329187002],D:[51117329252538,51117329285306,51117329318074,51117329350842,51117329383610,51117329416378]},
    SIB:{p:38,add:0,L:[51117330333882,51117330366650,51117330399418,51117330432186,51117330464954,51117330497722],D:[51117330563258,51117330596026,51117330628794,51117330661562,51117330694330,51117330727098]}};
  var SERN={OW:'Off-World Hunt Club',N73:'1N73LL1G3NC3',SIB:'Surface Interval · Boat Banter'};
  var SURCHARGE_SER=5;
  function seriesRoute(){
    if(S.product==='cap'||S.back==='none') return null; var d=byId[S.back]; if(!d) return null; var k=kindOf();
    var ser=k==='ow'?'OW':k==='n73'?'N73':(k==='si'&&/^Boat Banter/.test(d.g||''))?'SIB':null; if(!ser) return null;
    var slug=ser==='SIB'?'ac-'+d.code.toLowerCase()+'-'+d.name.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,''):d.slug;
    return {ser:ser,tone:scheme()==='A'?'L':'D',slug:slug,name:d.name};
  }
  function hasLogo(){ return !!S.logo && (S.product==='cap' ? (S.cf==='logo'||S.cb==='logo') : (S.chest==='logo'||S.sleeve==='logo'||S.upper==='logo')); }
  function hasLine(){ if(S.product!=='cap'&&kindOf()==='si') return nameSlots(byId[S.back])>0; return !!S.text.trim() && (S.product==='cap' ? (S.cf==='line'||S.cb==='line') : !!S.tpos); }
  /* Until the print files and the order job follow the three ink schemes (Design, 4 Dec 2026), only what today's job prints as shown goes to the cart. */
  /* Bubble Watcher (16 Dec 2026): its own shop listings, any of the 16 colours. BW_LIVE opens the cart once the samples pass;
     the variant ids (design → colour → size) are in custom/bw-variants.json, written by tools/bubble_watcher.py variants. */
  var BW_LIVE=false;
  function bwOn(){ var d=S.product!=='cap'&&byId[S.back]; return !!d&&kindOf()==='si'&&/^Bubble Watcher/.test(d.g||''); }
  function requestOnly(){ if(bwOn()) return BW_LIVE?'':'Bubble Watcher, while the samples are checked'; if(S.product==='cap'||seriesRoute()) return ''; var k=kindOf(); return k==='si'?'Surface Interval in your colour':k==='n73'?'1N73LL1G3NC3 in your colour':k==='ow'?'Off-World Hunt Club in the new inks':scheme()==='C'?'the Red shirt':''; }
  function personal(){ return hasLogo()||hasLine(); }
  /* Embroidery digitization (Eric, 14 Nov): the embroiderer's fee ($6.50 first new file, $2.95 each further one) + $0.50, ONCE per design.
     Only "Your line" makes a new stitch file on a cap: every other element reuses a catalog file. Shopify "Embroidery digitization" DS-DIGI-n. */
  var DIGI={1:51027378864314,2:51027378897082,3:51027378929850};
  function newPlacements(){ return S.product!=='cap'||!S.text.trim()?0:(S.cf==='line'?1:0)+(S.cb==='line'?1:0); }
  function digiFee(n){ return n?Math.round((6.50+2.95*(n-1)+0.50)*100)/100:0; }
  /* Language check on "Your line" (Eric, 14 Nov): the same word list and rules as the store's name fields and the
     order job (tools/name_rules.py → /js/ds-name-rules.json). Words only: any punctuation is fine here. */
  var LANG=null;
  fetch('/js/ds-name-rules.json').then(function(r){return r.json()}).then(function(j){
    var dec=function(b){ return new TextDecoder().decode(Uint8Array.from(atob(b),function(c){return c.charCodeAt(0)})).split('\n'); };
    LANG={words:new Set(dec(j.w)),inside:dec(j.i),leet:j.leet}; summary();
  }).catch(function(){ /* unreachable: the order job still checks the line */ });
  function textBad(){ if(S.product!=='cap'&&kindOf()==='si'){ var ns=nameSlots(byId[S.back]); return (ns>0&&wordsBad(S.n1))||(ns>1&&wordsBad(S.n2)); } return wordsBad(S.text); }
  function wordsBad(TXT){
    if(!LANG||!TXT) return false;
    var norm=function(t){ return t.toLowerCase().replace(/^@/,'').replace(/[0-9]/g,function(d){return LANG.leet[d]||d}); };
    var sq=function(t){ return t.replace(/(.)\1+/g,'$1'); };
    var toks=TXT.split(/[^A-Za-zÀ-ÖØ-öø-ÿ0-9@]+/).filter(Boolean).map(norm); if(!toks.length) return false;
    var pairs=[],runs=[],cur='';
    for(var i=0;i<toks.length-1;i++){ pairs.push(toks[i]+toks[i+1]); pairs.push(toks[i]+' '+toks[i+1]); }
    toks.concat(['']).forEach(function(t){ if(t.length===1) cur+=t; else { if(cur.length>1) runs.push(cur); cur=''; } });
    var c=toks.concat(pairs,runs,toks.map(sq),runs.map(sq));
    if(c.some(function(t){return LANG.words.has(t)})) return true;
    return toks.concat(runs).some(function(t){ return LANG.inside.some(function(w){ return sq(t).indexOf(sq(w))>=0; }); });
  }
  function backTooLong(){ return S.product==='cap'&&S.cb==='line'&&S.text.trim().length>20; }
  function price(){
    var R=seriesRoute(); if(R){ var e=SERV[R.ser].p, sa=SERV[R.ser].add===0?0:SURCHARGE_SER, rn=0, rt=0; D.sizes.forEach(function(z){ var q=S.qty[z]||0; rn+=q; rt+=q*(PRICE.bigFrom.indexOf(z)>-1?e+3:e); });
      return {each:e,big:e+3,add:sa,n:rn,total:rt,cap:false,fee:0,newp:0,why:'the '+SERN[R.ser]+' print as it comes, on your colour: '+(sa?'the $'+(e-sa)+' tee + $'+sa:'the same $'+e+' as the catalog tee')}; }
    var cap=S.product==='cap', add=personal()?PRICE.tierB:PRICE.tierA, base=cap?PRICE.cap:PRICE.base, each=base+add, big=PRICE.big+add, n=0, total=0;
    var newp=newPlacements(), fee=cap&&!hasLogo()?digiFee(newp):0;
    if(cap){ n=S.capqty||0; total=n*each+(n?fee:0); }
    else D.sizes.forEach(function(z){ var q=S.qty[z]||0; n+=q; total+=q*(PRICE.bigFrom.indexOf(z)>-1?big:each); });
    var item=cap?'cap':'tee';
    return {each:each,big:big,add:add,n:n,total:total,cap:cap,fee:fee,newp:newp,why:personal()?'your design, colour and your '+(hasLogo()?'logo':(!cap&&kindOf()==='si')?'names':'line')+': the $'+base+' '+item+' + $'+add:'your design and colour: the $'+base+' '+item+' + $'+add};
  }
  function showPrice(){
    var p=price();
    if(hasLogo()){ $('#price-each').textContent='Wholesale quote'; $('#price-why').textContent=p.cap?'Logo caps for dive shops and resellers are priced by quantity, plus a one-time embroidery digitization of your logo (the embroiderer\'s fee + $0.50, once per design). Send the request and we reply with a proof and a quote.':'Logo shirts for dive shops and resellers are priced by quantity: send the request and we reply with a proof and a quote.'; $('#price-total').textContent=''; var r=$('#c-shop-row'); if(r) r.hidden=false; return; }
    var rr=$('#c-shop-row'); if(rr) rr.hidden=true;
    $('#price-each').textContent='$'+p.each+' each';
    $('#price-why').textContent=p.why+(p.cap?' · S/M or L/XL'+(p.fee?' · + $'+p.fee.toFixed(2)+' one-time embroidery digitization for your line, once per design however many caps':''):' · $'+p.big+' in 2XL and 3XL');
    $('#price-total').textContent=p.n?p.n+' '+(p.cap?'cap':'shirt')+(p.n>1?'s':'')+(p.fee?' + digitization':'')+' · $'+(p.cap?p.total.toFixed(2).replace(/\.00$/,''):p.total):'';
  }
  function summary(){ showPrice(); $('#summary').textContent=lines().join('\n'); if(typeof buyState==='function') buyState(); }
  function copy(text,st,msg){ var done=function(){ st.textContent=msg; setTimeout(function(){st.textContent='';},4000); }; if(navigator.clipboard&&navigator.clipboard.writeText){ navigator.clipboard.writeText(text).then(done,function(){ st.textContent='Could not copy; select the text and copy it by hand.'; }); } else { st.textContent='Copy is not available in this browser.'; } }
  $('#copy-link').addEventListener('click',function(){ copy(link(),$('#link-status'),'Link copied. It reopens this mockup (without your logo file).'); });
  $('#copy-summary').addEventListener('click',function(){ copy(lines().join('\n'),$('#form-status'),'Summary copied.'); });

  var form=$('#custom-form'), st=$('#form-status');
  form.addEventListener('submit',function(e){
    e.preventDefault(); var bad=null;
    $$('[required]',form).forEach(function(elm){ var v=elm.value.trim(), ok=v.length>0; if(ok&&elm.type==='email') ok=/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v); elm.setAttribute('aria-invalid',ok?'false':'true'); if(!ok&&!bad) bad=elm; });
    if(bad){ st.textContent='Please fill in '+(bad.id==='c-email'?'your email':'your name')+'.'; bad.focus(); return; }
    var body=['Custom '+(S.product==='cap'?'cap':'shirt')+' request from '+$('#c-name').value.trim()+' <'+$('#c-email').value.trim()+'>',''].concat(lines());
    var notes=$('#c-notes').value.trim(); if(notes) body.push('','Notes:',notes);
    if(S.logo) body.push('','(Logo file attached: '+S.logo.name+')');
    var subj=S.product==='cap'?'Custom cap: '+label(S.cf)+' on '+cname():'Custom shirt: '+(S.back==='none'?label(S.chest):byId[S.back].name)+' on '+cname();
    var to=form.getAttribute('data-to');
    if(hasLogo()){ var shop=$('#c-shop').value.trim(); subj='Wholesale logo '+(S.product==='cap'?'caps':'shirts')+(shop?' for '+shop:'')+': '+cname(); to='shop@doolittlescuba.com'; }
    track('custom-send',{design:S.back,colour:S.colour});
    location.href='mailto:'+to+'?subject='+encodeURIComponent(subj)+'&body='+encodeURIComponent(body.join('\n'));
    st.textContent='Your email app should open with everything filled in. '+(S.logo?'Attach your logo file, then press send.':'Just press send.');
  });
  function track(n,d){ try{ window.umami && umami.track(n,d||{}); }catch(err){} }

  /* ---------- Add to cart: the Make it yours tee, with the design on the order line ----------
     The order watcher (tools/custom_order.py, GitHub "Custom orders") reads _design, builds the print files and drafts the
     Printful order. A logo needs a person, so a logo design goes by email instead. Caps: email for now. */
  var SHOP='https://shop.doolittlescuba.com', MYV={A:{S:50824329199802,M:50824329232570,L:50824329265338,XL:50824329298106,'2XL':50824329330874,'3XL':50824329363642},B:{S:50824329396410,M:50824329429178,L:50824329461946,XL:50824329494714,'2XL':50824329527482,'3XL':50824329560250}};
  var MYC={A:{SM:50828254871738,LXL:50873148473530},B:{SM:50828254904506,LXL:50873148506298}};
  function design(){ var q=new URLSearchParams(); (S.product==='cap'?['colour','site','cf','cs','csp','cb','text','font']:kindOf()==='si'?['colour','tab','back','n1','n2']:['colour','tab','back','bsize','chest','site','ccert','cpos','sleeve','spos','upper','text','font','tpos']).forEach(function(k){ if(S[k]!==undefined&&S[k]!==null&&S[k]!=='') q.set(k,S[k]); }); return q.toString(); }
  function buyState(){ var b=$('#buy-now'); if(!b) return; var cap=S.product==='cap', logo=hasLogo(), n=D.sizes.reduce(function(a,z){return a+(S.qty[z]||0)},0);
    if(cap) n=S.capqty||0; var long=backTooLong(), bad=textBad(), si=!cap&&kindOf()==='si', ro=requestOnly(); $('#line-bad').hidden=!bad||si; var nb=$('#name-bad'); if(nb) nb.hidden=!(bad&&si);
    var bn=$('#buy-note'); if(bn){ bn.hidden=!ro; bn.textContent=ro?'Coming soon to the cart: '+ro+'. For now, send the request and we will reply with a proof.':''; }
    b.hidden=false; b.disabled=logo||!n||long||bad||!!ro; b.title=ro?'Coming soon to the cart: send the request for now':bad?'That line can\'t be printed: choose other words':logo?'A logo needs a quick check first: send the request email with the file attached':long?'About 20 characters fit on the back of a cap: shorten the line or put it on the front':!n?(cap?'Pick how many caps first':'Pick your sizes first'):''; }
  $('#buy-now').addEventListener('click',function(){
    if(hasLogo()||backTooLong()||textBad()||requestOnly()) return;
    var tier=hasLine()?'B':'A', f=document.createElement('form'), i=0, cap=S.product==='cap';
    f.method='POST'; f.action=SHOP+'/cart/add'+(window.DS_SRC_UTM?'?'+window.DS_SRC_UTM:''); f.style.display='none';
    var add=function(k,v){ var e=document.createElement('input'); e.type='hidden'; e.name=k; e.value=v; f.appendChild(e); };
    if(bwOn()){
      var bd=byId[S.back], code=bd.code;
      fetch('/custom/bw-variants.json').then(function(r){ return r.json(); }).then(function(V){
        var v=(V[code]||{})[S.colour]; if(!v){ st.textContent='That colour is not set up yet: send the request instead.'; return; }
        D.sizes.forEach(function(z){ var q=S.qty[z]||0; if(!q||!v[z]) return;
          add('items['+i+'][id]',v[z]); add('items['+i+'][quantity]',q);
          if(nameSlots(bd)>1){ add('items['+i+'][properties][Non-diver]',S.n1.trim()); add('items['+i+'][properties][Diver]',S.n2.trim()); }
          else add('items['+i+'][properties][Name on the shirt]',S.n1.trim());
          add('items['+i+'][properties][Mockup]',link()); add('items['+i+'][properties][_design]',design()); i++; });
        if(!i){ st.textContent='Pick your sizes first.'; return; }
        add('return_to','/cart'); document.body.appendChild(f); track('custom-add-to-cart',{design:S.back,colour:S.colour,tier:'bw'}); f.submit();
      });
      return;
    }
    var desc=lines().filter(function(l){ return !/^(Sizes|Price|Mockup link|Embroidery digitization):/.test(l); }).join(' · ');
    var R=seriesRoute();
    if(R){
      D.sizes.forEach(function(z,zi){ var q=S.qty[z]||0; if(!q) return;
        add('items['+i+'][id]',SERV[R.ser][R.tone][zi]); add('items['+i+'][quantity]',q);
        add('items['+i+'][properties][Design]',R.name); add('items['+i+'][properties][Shirt colour]',nameOf(colour()));
        add('items['+i+'][properties][Mockup]',link());
        add('items['+i+'][properties][_design]',R.slug); add('items['+i+'][properties][_colour]',S.colour); i++; });
    } else
    if(cap){
      ['SM','LXL'].forEach(function(z){ var q=S.capq[z]||0; if(!q) return;
        add('items['+i+'][id]',MYC[tier][z]); add('items['+i+'][quantity]',q);
        add('items['+i+'][properties][Your design]',desc.slice(0,480)); add('items['+i+'][properties][Mockup]',link());
        add('items['+i+'][properties][_design]',design()); i++; });
      var np=newPlacements();   /* one digitization line for the design, however many caps */
      if(i&&np){ add('items['+i+'][id]',DIGI[np]); add('items['+i+'][quantity]',1);
        add('items['+i+'][properties][For design]',desc.slice(0,480)); add('items['+i+'][properties][_design]',design()); i++; }
    } else
    D.sizes.forEach(function(z){ var q=S.qty[z]||0; if(!q) return;
      add('items['+i+'][id]',MYV[tier][z]); add('items['+i+'][quantity]',q);
      add('items['+i+'][properties][Your design]',desc.slice(0,480)); add('items['+i+'][properties][Mockup]',link());
      add('items['+i+'][properties][_design]',design()); i++; });
    if(!i){ st.textContent='Pick your sizes first.'; return; }
    add('return_to','/cart'); document.body.appendChild(f); track('custom-add-to-cart',{design:S.back,colour:S.colour,tier:tier}); f.submit();
  });

  /* the deck cards' "Customize this shirt": open the builder on that design and colour */
  window.DSCustom={pick:function(o){
    if(o.colour&&D.colours.some(function(c){return c.slug===o.colour})) S.colour=o.colour;
    if(o.back&&byId[o.back]){ S.back=o.back; S.tab={sig:'plates',cert:'certs',ow:'offworld',si:'si',n73:'n73'}[kindOf()]; GOPEN=tabList(S.tab).indexOf(byId[S.back])>=GN;
      var k=kindOf(); if(k==='sig'&&S.chest==='site') S.site=S.back; S.view=(k==='si'||k==='n73')?'front':'back'; }
    if(o.n1!=null) S.n1=String(o.n1).slice(0,12); if(o.n2!=null) S.n2=String(o.n2).slice(0,10);
    render(); track('custom-deck-pick',{design:S.back,colour:S.colour});
    var t=$('#builder'); if(t) t.scrollIntoView({block:'start'});
  }};

  render();
  if(PAGE==='shirt'){
    /* a link that names a design opens on the builder, below the decks; the mockup type is re-set once the web fonts are in */
    if(/(^|[#&])(back|chest|text)=/.test(location.hash)) setTimeout(function(){ var t=$('#builder'); if(t) t.scrollIntoView({block:'start'}); },60);
    if(document.fonts&&document.fonts.ready) document.fonts.ready.then(function(){ render(); });
  }
})();
