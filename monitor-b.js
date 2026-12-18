/* Color vivo + Análisis reordenado (prototipo).
   - Mapa de calor: nunca primero; va como apoyo, antes del glosario.
   - Barritas proporcionales bajo cada video de Análisis (vistas reales del texto).
   - Módulo comparador con datos reales ya presentes en la página. */
(function(){
'use strict';
function num(t){var m=(t||'').replace(/\./g,'').match(/([\d,]{3,})/);return m?parseInt(m[1].replace(/,/g,''),10):0;}
function init(){
  // 1) Mapa de calor abajo (mision.js lo inserta en el primer .wrap = encabezado)
  var heat=document.querySelector('.heat');
  if(heat){
    var glos=document.querySelector('.sec-glosario');
    var wraps=document.querySelectorAll('.wrap');
    var content=wraps[wraps.length-1];
    if(glos&&glos.parentNode) glos.parentNode.insertBefore(heat,glos);
    else if(content){var f=content.querySelector('footer'); if(f)content.insertBefore(heat,f); else content.appendChild(heat);}
  }
  if(!document.body.classList.contains('analisis')) return;
  // 2) Barritas por video, proporcionales dentro de cada tarjeta de red
  document.querySelectorAll('.v4card.netcard').forEach(function(card){
    var secs=card.querySelectorAll('.nsec'); var vals=[];
    secs.forEach(function(s){vals.push(num(s.textContent));});
    var max=Math.max.apply(null,vals.concat([1]));
    secs.forEach(function(s,i){
      if(s.querySelector('.cmp-bar'))return;
      var bar=document.createElement('div');bar.className='cmp-bar';bar.setAttribute('aria-hidden','true');
      var fill=document.createElement('i');fill.style.width=Math.max(4,Math.round(vals[i]/max*100))+'%';
      bar.appendChild(fill);s.appendChild(bar);
    });
  });
  // 3) Comparador pegó vs no pegó + gancho ganador (datos reales de la página)
  var tops=[],bots=[];
  document.querySelectorAll('.panel .nsec').forEach(function(s){
    var title=(s.querySelector('.vv')||{}).textContent||'';
    var item={t:title.trim().slice(0,90),v:num(s.textContent)};
    if(s.classList.contains('top'))tops.push(item); else if(item.v)bots.push(item);
  });
  tops.sort(function(a,b){return b.v-a.v;}); bots.sort(function(a,b){return a.v-b.v;});
  var prox=document.querySelector('.sec-proximo'); if(!prox||!tops.length)return;
  var fmt=function(n){return n.toLocaleString('es-MX');};
  var sec=document.createElement('section');sec.className='cmp-mod';
  sec.innerHTML='<h2>Comparador: pegó vs no pegó</h2>'
    +'<p class="m-sub">Lectura rápida con los videos ya analizados arriba. El mapa de calor queda abajo, como apoyo.</p>'
    +'<div class="cmp-grid">'
    +'<div class="cmp-item"><h3>Gancho ganador</h3><p><b>'+fmt(tops[0].v)+'</b> vistas — '+tops[0].t+'</p></div>'
    +(bots.length?'<div class="cmp-item"><h3>El que menos pegó</h3><p><b>'+fmt(bots[0].v)+'</b> vistas — '+bots[0].t+'</p></div>':'')
    +'<div class="cmp-item"><h3>Repite</h3><p>El patrón del que más pegó por red: gancho concreto en la portada y promesa clara en el título.</p></div>'
    +'<div class="cmp-item"><h3>Evita</h3><p>Portada genérica y título sin tensión: es lo que comparten los de abajo en cada red.</p></div>'
    +'<div class="cmp-item"><h3>Hora ideal</h3><p>Está con evidencia por canal en «Hora ideal por canal», más abajo; úsala para programar el próximo.</p></div>'
    +'</div>';
  prox.parentNode.insertBefore(sec,prox);
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){setTimeout(init,60);});
else setTimeout(init,60);
})();

;
/* UX Monitor: encabezado corto, resumen primero, detalle bajo demanda.
   No borra información: todo lo colapsado queda en <details> accesible. */
(function(){
function txt(e){return e?e.textContent.replace(/\s+/g,' ').trim():''}
function fold(el,label,open){
  if(!el||el.dataset.uxFold)return null; el.dataset.uxFold='1';
  var d=document.createElement('details'); d.className='ux-fold'; if(open)d.open=true;
  var s=document.createElement('summary'); s.textContent=label;
  var b=document.createElement('div'); b.className='ux-fold-body';
  el.parentNode.insertBefore(d,el); b.appendChild(el); d.appendChild(s); d.appendChild(b);
  return d;
}
function chipsFor(subText){
  var chips=[], m;
  m=subText.match(/(\d{1,2} dic[^·]*)/); if(m)chips.push([m[1].trim(),'']);
  [['Instagram','IG'],['Facebook','FB'],['Threads','Threads'],['YouTube','YT']].forEach(function(p){
    var r=new RegExp(p[0]+'\\s*(\\d\\/\\d)'); var x=subText.match(r);
    if(x)chips.push([p[1]+' '+x[1], x[1].charAt(0)==='0'?'warn':'ok']);
  });
  if(!chips.length && subText) chips.push(['8 canales · 4 redes','']);
  return chips;
}
function header(){
  var h1=document.querySelector('h1'); if(!h1)return;
  var sub=h1.parentNode.querySelector('p.sub')||h1.nextElementSibling;
  if(sub&&sub.tagName==='P'&&txt(sub).length>70){
    var row=document.createElement('div'); row.className='ux-chips';
    chipsFor(txt(sub)).forEach(function(c){var s=document.createElement('span');s.className='ux-chip '+c[1];s.textContent=c[0];row.appendChild(s);});
    h1.after(row); fold(sub,'Ver detalle de lectura');
  }
}
function kpiStrip(items,cls){
  var nav=document.querySelector('.pagenav')||document.querySelector('h1');
  if(!nav||document.querySelector('.ux-summary,.ux-verdict'))return;
  var box=document.createElement('div'); box.className=cls||'ux-summary';
  var colors=['#0e7c86','#e4572e','#7c3aed','#1d9e75'];
  items.slice(0,4).forEach(function(it,i){
    var d=document.createElement('div'); d.className='ux-kpi'; d.style.setProperty('--k',colors[i%4]);
    var b=document.createElement('b'); b.textContent=it[0];
    var s=document.createElement('span'); s.textContent=it[1];
    d.appendChild(b); d.appendChild(s); box.appendChild(d);
  });
  nav.after(box);
  return box;
}
function animateNum(el,toText){
  var to=parseInt(String(toText).replace(/[^\d-]/g,''),10);
  var from=parseInt(String(el.textContent).replace(/[^\d-]/g,''),10);
  if(isNaN(to)||isNaN(from)||window.matchMedia('(prefers-reduced-motion: reduce)').matches){el.textContent=toText;return;}
  var t0=null,dur=460;
  function step(ts){if(!t0)t0=ts;var p=Math.min(1,(ts-t0)/dur);var e=1-Math.pow(1-p,3);
    el.textContent=Math.round(from+(to-from)*e).toLocaleString('es-MX');
    if(p<1)requestAnimationFrame(step);else el.textContent=toText;}
  requestAnimationFrame(step);
}
function statsLive(box){
  if(!box)return;
  var labs=['seguidores · Instagram','vistas · Instagram','seguidores · Facebook','vistas · Facebook'];
  var status=document.createElement('div');status.className='ux-chan-status';status.setAttribute('aria-live','polite');
  box.parentNode.insertBefore(status,box);
  function update(){
    var panel=document.querySelector('.panel.on');if(!panel)return;
    var tab=document.querySelector('.tab.on');
    var name=tab?txt(tab.querySelector('span:last-child')||tab):'Canal';
    var bigs=[].slice.call(panel.querySelectorAll('.big'),0,4);
    box.querySelectorAll('.ux-kpi').forEach(function(k,i){
      var b=k.querySelector('b'),s=k.querySelector('span');
      if(bigs[i])animateNum(b,txt(bigs[i]));
      if(s)s.textContent=labs[i]+' · '+name;
      k.classList.remove('ux-pop');void k.offsetWidth;k.classList.add('ux-pop');
    });
    var nets=panel.querySelectorAll('.netcard2').length;
    var sin=(panel.textContent.match(/sin dato/gi)||[]).length;
    status.innerHTML='<span class="ux-dot"></span><b>'+name+'</b><span>'+nets+' redes en el panel'+(sin?' · '+sin+' avisos sin dato en la lectura':' · cobertura completa')+'</span>';
    document.querySelectorAll('.tab').forEach(function(t){t.setAttribute('aria-selected',t.classList.contains('on')?'true':'false');});
  }
  document.querySelectorAll('.tab').forEach(function(t){t.addEventListener('click',function(){setTimeout(update,30);});});
  if(window.MutationObserver){var mo=new MutationObserver(function(){update();});
    document.querySelectorAll('.panel').forEach(function(p){mo.observe(p,{attributes:true,attributeFilter:['class']});});}
  update();
}
function summary(){
  var page=(location.pathname.split('/').pop()||'index.html');
  if(page==='index.html'||page===''){
    var hs=[].map.call(document.querySelectorAll('.hstat'),function(e){return txt(e)});
    var items=[['8','canales'],['4','redes'],[(hs.join(' ').match(/(\d+)\s*videos/)||[])[1]||'—','videos'],['8 dic','tarde · 6:24 PM']];
    if(items.length)kpiStrip(items);
  } else if(page==='estadisticas.html'){
    var panel=document.querySelector('.panel.on')||document.querySelector('.panel');
    var bigs=panel?[].slice.call(panel.querySelectorAll('.big'),0,4):[];
    var labs=['seguidores · Instagram','vistas · Instagram','seguidores · Facebook','vistas · Facebook'];
    var items=bigs.map(function(e,i){return [txt(e),labs[i]||'cifra del canal']});
    if(items.length)statsLive(kpiStrip(items));
  } else if(page==='analisis.html'){
    var comp=document.querySelector('.comparador,.comp-sec,[class*=compar]');
    var lines=comp?[].slice.call(comp.querySelectorAll('p,li'),0,3).map(txt).filter(Boolean):[];
    if(lines.length>=2)kpiStrip(lines.map(function(t,i){return [['Repite','Evita','Próximo'][i]||'Veredicto',t]}),'ux-verdict');
    else kpiStrip([['Repite','El gancho del video que más pegó, arriba'],['Evita','El patrón del que menos pegó'],['Próximo','Tema y hora en la receta de abajo']],'ux-verdict');
  } else if(page==='monetizacion.html'){
    var goals=[].slice.call(document.querySelectorAll('.goal-card'),0,4);
    var items=goals.map(function(g){var n=txt(g.querySelector('.ghead b,.ghead'));var p=txt(g.querySelector('.hpct'));return [p||'—','meta · '+n]});
    if(items.length)kpiStrip(items);
  } /* En vivo ya es limpia: sin franja extra, órbita+misión mandan */
}
function analisisLive(){
  var sec=document.querySelector('.sec-proximo');if(!sec)return;
  var cards=[].slice.call(sec.querySelectorAll('.prox-card'));
  if(!cards.length)return;
  var h2=sec.querySelector('h2');
  function update(){
    var tab=document.querySelector('.tab.on');if(!tab)return;
    var m=(tab.getAttribute('onclick')||'').match(/showTab\('([^']+)'/);var key=m?m[1]:'';
    var name=txt(tab.querySelector('span:last-child')||tab);
    var found=false;
    cards.forEach(function(c){var on=c.dataset.chan===key;c.style.display=on?'':'none';if(on)found=true;});
    if(h2)h2.textContent='Tu próximo video — '+name+' · y qué no hacer';
    var note=sec.querySelector('.prox-live-note');
    if(!note){note=document.createElement('p');note.className='prox-live-note';sec.insertBefore(note,sec.querySelector('.car-wrap'));}
    note.textContent=found?('Solo '+name+': tema, gancho, formato y error a evitar de este canal. Toca la tarjeta para el detalle.'):'Sin dato de próximo video para '+name+' en esta lectura.';
  }
  document.querySelectorAll('.tab').forEach(function(t){t.addEventListener('click',function(){setTimeout(update,30);});});
  update();
}
function monetLive(){
  var goals=[].slice.call(document.querySelectorAll('.goal-card[data-chan]'));
  if(!goals.length)return;
  var nav=document.querySelector('.pagenav');if(!nav)return;
  var bar=document.createElement('div');bar.className='tabs chan-nav monet-chan-nav';
  bar.setAttribute('aria-label','Selector de canal de monetización');
  var status=document.createElement('div');status.className='ux-chan-status';status.setAttribute('aria-live','polite');
  var summary=document.querySelector('.ux-summary');
  nav.after(bar);bar.after(status);
  function vals(card){
    var rows=[].slice.call(card.querySelectorAll('.goal-row'));
    return rows.map(function(r){var n=txt(r.querySelector('.goal-num'));var lab=txt(r.querySelector('.goal-lab'));
      var nums=n.replace(/,/g,'').match(/[\d.]+/g)||[];return{lab:lab,val:nums[0]?parseFloat(nums[0]):null,meta:nums[1]?parseFloat(nums[1]):null,text:n};});
  }
  function select(card,btn){
    goals.forEach(function(g){g.style.display=g===card?'':'none';});
    bar.querySelectorAll('.tab').forEach(function(t){t.classList.toggle('on',t===btn);t.setAttribute('aria-selected',t===btn?'true':'false');});
    var name=txt(card.querySelector('.ghead b'));
    var v=vals(card);
    var labels=['subs YouTube · meta 1,000','horas YouTube · meta 4,000','seguidores Facebook · Stars 500','faltante principal'];
    var miss=v.map(function(x){return x.val==null||x.meta==null?null:Math.max(0,x.meta-x.val);});
    var mainMiss=miss[0]!=null?miss[0].toLocaleString('es-MX')+' subs':'sin dato';
    if(summary){summary.querySelectorAll('.ux-kpi').forEach(function(k,i){
      var b=k.querySelector('b'),s=k.querySelector('span');
      var out=i<3?(v[i]&&v[i].val!=null?v[i].val.toLocaleString('es-MX'):'sin dato'):mainMiss;
      animateNum(b,out);if(s)s.textContent=labels[i]+' · '+name;
      k.classList.remove('ux-pop');void k.offsetWidth;k.classList.add('ux-pop');});}
    var pct=v[0]&&v[0].val!=null?Math.min(100,v[0].val/10).toFixed(1)+'% de subs':'sin dato de subs';
    status.innerHTML='<span class="ux-dot"></span><b>'+name+'</b><span>'+pct+' · faltan '+mainMiss+' para 1,000 subs</span>';
    var sim=document.querySelector('#sim-range');
    if(sim&&!document.querySelector('.sim-chan-note')){
      var note=document.createElement('p');note.className='sim-chan-note';sim.after(note);}
    var note2=document.querySelector('.sim-chan-note');
    if(note2)note2.textContent='Simulador para '+name+': mueve las vistas; la meta y el faltante de arriba son de este canal.';
    card.classList.remove('ux-pop');void card.offsetWidth;card.classList.add('ux-pop');
  }
  goals.forEach(function(card,i){
    var b=document.createElement('button');b.className='tab'+(i===0?' on':'');b.type='button';
    b.style.setProperty('--c',card.style.getPropertyValue('--c')||'#4f9a94');
    var av=card.querySelector('.ghead img,.ghead .mini-av-fb');
    if(av){var c=av.cloneNode(true);c.className=(c.className+' tav').trim();b.appendChild(c);}
    var s=document.createElement('span');s.textContent=txt(card.querySelector('.ghead b'));b.appendChild(s);
    b.addEventListener('click',function(){select(card,b);});
    bar.appendChild(b);
  });
  select(goals[0],bar.querySelector('.tab'));
}
function collapse(){
  var page=(location.pathname.split('/').pop()||'index.html');
  // Portada: bigcards explicativas -> acceso compacto con cifra viva; Novedades máx 5
  if(page==='index.html'||page===''){
    var lives=['cifras por canal y red','qué pegó y qué repetir','cuánto falta para cobrar','misión 5/día y cola de hoy'];
    document.querySelectorAll('.bigcard').forEach(function(c,i){
      c.querySelectorAll('p').forEach(function(p){fold(p,'Qué es')});
      if(!c.querySelector('.ux-live')){var d=document.createElement('div');d.className='ux-live';d.textContent=lives[i]||'';c.appendChild(d);}
    });
    var items=document.querySelectorAll('.nitem');
    if(items.length>5){var wrap=document.createElement('div');items[0].parentNode.insertBefore(wrap,items[5]);
      for(var i=5;i<items.length;i++)wrap.appendChild(items[i]); fold(wrap,'Ver todas las novedades ('+(items.length-5)+' más)');}
  }
  // Estadísticas: evolución/historial de cada panel colapsado; por-red y top quedan visibles
  document.querySelectorAll('.panel .card').forEach(function(c){
    var h=txt(c.querySelector('h3'));
    if(/Evoluci|historial/i.test(h))fold(c,'Ver evolución e historial');
  });
  // Análisis: receta, horas y glosario bajo demanda; portadas/barritas arriba intactas
  ['.sec-receta','.sec-horas','.sec-glosario'].forEach(function(sel){
    document.querySelectorAll(sel).forEach(function(c){fold(c,'Ver '+(txt(c.querySelector('h2')).replace(/^[^\wÁÉÍÓÚáéíóú]+/,'')||'detalle'))});
  });
  // Monetización: tarifas y tips colapsados; metas/simulador visibles
  if(page==='monetizacion.html'){
    document.querySelectorAll('.card').forEach(function(c){
      var h=txt(c.querySelector('h2'));
      if(/Esta red paga|Tips|Bloqueos/.test(h))fold(c,'Ver '+h.replace(/^[^\wÁÉÍÓÚáéíóú]+/,''));
    });
  }
  // Mapas de calor: apoyo abajo, colapsado (color.js ya lo mueve antes del glosario)
  document.querySelectorAll('section,div').forEach(function(c){
    if(c.children.length&&/^Mapas de calor/.test(txt(c.querySelector(':scope > h2'))))fold(c,'Ver mapas de calor');
  });
  // Párrafos .sub largos de sección -> detalle
  document.querySelectorAll('section > p.sub').forEach(function(p){if(txt(p).length>110)fold(p,'Ver detalle')});
}
function init(){header();summary();collapse();
  var page=(location.pathname.split('/').pop()||'index.html');
  if(page==='analisis.html')analisisLive();
  if(page==='monetizacion.html')monetLive();
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){setTimeout(init,220)});
else setTimeout(init,220);
})();

;
/* Capa suave: arreglos de auditoría sin tocar datos.
   - Monetización: KPI de meta salían «—» (selector .hpct dentro de tabla);
     se rellena con el % real de cada goal-card.
   - Simulador: barras con color inline duro -> se suavizan por red. */
(function(){
'use strict';
function init(){
  var page=(location.pathname.split('/').pop()||'index.html');
  if(page==='monetizacion.html'){
    var kpis=document.querySelectorAll('.ux-summary .ux-kpi b');
    var goals=document.querySelectorAll('.goal-card');
    kpis.forEach(function(b,i){
      if(b.textContent.trim()!=='—'||!goals[i])return;
      var m=(goals[i].textContent||'').match(/([\d,]+\s*\/\s*[\d,]+)/);
      if(m)b.textContent=m[1];
    });
    var soft={'rgb(255, 0, 0)':'#d96a5f','rgb(192, 57, 43)':'#d98a7e','rgb(24, 119, 242)':'#7d9fd1','rgb(225, 48, 108)':'#d98bb0'};
    document.querySelectorAll('.sim-rows [style*="background"],.sim-chart-wrap [style*="background"]').forEach(function(el){
      var bg=getComputedStyle(el).backgroundColor;
      if(soft[bg])el.style.background=soft[bg];
    });
  }
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){setTimeout(init,420);});
else setTimeout(init,420);
})();

;
/* Capa responsive/elegante: navegación, calendario por intensidad,
   progreso real de redes y ayudas de accesibilidad. No inventa estados:
   el % sale de redes listas / redes que aplican; si no hay dato, se
   muestra indeterminado con texto de conexión/lectura. */
(function(){
'use strict';
var NET_ORDER=['facebook','instagram','threads','youtube'];
var NET_NAME={facebook:'Facebook',instagram:'Instagram',threads:'Threads',youtube:'YouTube'};
var NET_COLOR={facebook:'#1877F2',instagram:'#d62976',threads:'#111111',youtube:'#e62117'};
var LOGOS={
 facebook:'<svg class="net-logo-svg" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="#1877F2"/><path fill="#fff" d="M16.6 21.5v-7.2h2.4l.36-2.8H16.6V9.7c0-.81.23-1.36 1.4-1.36h1.5V5.85c-.26-.03-1.15-.11-2.18-.11-2.16 0-3.64 1.32-3.64 3.74v2.02H11.2v2.8h2.48v7.2a10 10 0 0 0 2.92 0z"/></svg>',
 instagram:'<svg class="net-logo-svg" viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="2" width="20" height="20" rx="5.6" fill="url(#net-ig-grad)"/><rect x="5.2" y="5.2" width="13.6" height="13.6" rx="4" fill="none" stroke="#fff" stroke-width="1.7"/><circle cx="12" cy="12" r="3.4" fill="none" stroke="#fff" stroke-width="1.7"/><circle cx="16.7" cy="7.3" r="1.15" fill="#fff"/></svg>',
 threads:'<svg class="net-logo-svg" viewBox="0 0 192 192" aria-hidden="true"><circle cx="96" cy="96" r="94" fill="#000" stroke="#fff" stroke-opacity=".35" stroke-width="4"/><path transform="translate(27 27) scale(.72)" fill="#fff" d="M141.537 88.9883C140.71 88.5919 139.87 88.2104 139.019 87.8451C137.537 60.5382 122.616 44.905 97.5619 44.745C97.4484 44.7443 97.3355 44.7443 97.222 44.7443C82.2364 44.7443 69.7731 51.1409 62.102 62.7807L75.881 72.2328C81.6116 63.5383 90.6052 61.6848 97.2286 61.6848C97.3051 61.6848 97.3819 61.6848 97.4576 61.6855C105.707 61.7381 111.932 64.1366 115.961 68.814C118.893 72.2193 120.854 76.925 121.825 82.8638C114.511 81.6207 106.601 81.2385 98.145 81.7233C74.3247 83.0954 59.0111 96.9879 60.0396 116.292C60.5615 126.084 65.4397 134.508 73.775 140.011C80.8224 144.663 89.899 146.938 99.3323 146.423C111.79 145.74 121.563 140.987 128.381 132.296C133.559 125.696 136.834 117.143 138.28 106.366C144.217 109.949 148.617 114.664 151.047 120.332C155.179 129.967 155.42 145.8 142.501 158.708C131.182 170.016 117.576 174.908 97.0135 175.059C74.2042 174.89 56.9538 167.575 45.7381 153.317C35.2355 139.966 29.8077 120.682 29.6052 96C29.8077 71.3178 35.2355 52.0336 45.7381 38.6827C56.9538 24.4249 74.2039 17.11 97.0132 16.9405C119.988 17.1113 137.539 24.4614 149.184 38.788C154.894 45.8136 159.199 54.6488 162.037 64.9503L178.184 60.6422C174.744 47.9622 169.331 37.0357 161.965 27.974C147.036 9.60668 125.202 0.195148 97.0695 0H96.9569C68.8816 0.19447 47.2921 9.6418 32.7883 28.0793C19.8819 44.4864 13.2244 67.3157 13.0007 95.9325L13 96L13.0007 96.0675C13.2244 124.684 19.8819 147.514 32.7883 163.921C47.2921 182.358 68.8816 191.806 96.9569 192H97.0695C122.03 191.827 139.624 185.292 154.118 170.811C173.081 151.866 172.51 128.119 166.26 113.541C161.776 103.087 153.227 94.5962 141.537 88.9883ZM98.4405 129.507C88.0005 130.095 77.1544 125.409 76.6196 115.372C76.2232 107.93 81.9158 99.626 99.0812 98.6368C101.047 98.5234 102.976 98.468 104.871 98.468C111.106 98.468 116.939 99.0737 122.242 100.233C120.264 124.935 108.662 128.946 98.4405 129.507Z"/></svg>',
 youtube:'<svg class="net-logo-svg" viewBox="0 0 24 24" aria-hidden="true"><rect x="1.6" y="5" width="20.8" height="14" rx="4" fill="#FF0000"/><path fill="#fff" d="M10 9.3v5.4L14.8 12z"/></svg>'
};
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}

function initNav(){
  var nav=document.querySelector('.pagenav'); if(!nav)return;
  nav.setAttribute('aria-label','Secciones del Monitor de Canales');
  var active=nav.querySelector('a.on');
  if(active){active.setAttribute('aria-current','page');
    setTimeout(function(){active.scrollIntoView({block:'nearest',inline:'center',behavior:'smooth'});},80);}
  var onScroll=function(){nav.classList.toggle('is-scrolled',window.scrollY>24);};
  window.addEventListener('scroll',onScroll,{passive:true}); onScroll();
}
function initTables(){
  document.querySelectorAll('table').forEach(function(t){
    if(t.parentElement&&t.parentElement.classList.contains('table-scroll'))return;
    if(t.closest('.heat'))return;
    var w=document.createElement('div'); w.className='table-scroll';
    w.setAttribute('tabindex','0'); w.setAttribute('aria-label','Tabla con desplazamiento horizontal');
    t.parentNode.insertBefore(w,t); w.appendChild(t);
  });
}
function decorateCalendar(root){
  (root||document).querySelectorAll('.cal-grid').forEach(function(grid){
    if(grid.dataset.decorated)return; grid.dataset.decorated='1';
    grid.querySelectorAll('.cal-day').forEach(function(btn){
      var key=btn.getAttribute('data-day')||'';
      var small=btn.querySelector('small');
      var total=small?parseInt(small.textContent,10)||0:0;
      var heat=total>=16?4:total>=8?3:total>=4?2:total>=1?1:0;
      if(heat)btn.classList.add('heat-'+heat);
      var d=new Date(key+'T12:00:00');
      if(!isNaN(d)&&(d.getDay()===0||d.getDay()===6))btn.classList.add('weekend');
      var label=isNaN(d)?key:d.toLocaleDateString('es-MX',{weekday:'long',day:'numeric',month:'long'});
      btn.setAttribute('aria-label',label+(total?': '+total+' videos registrados':': sin videos registrados')+(btn.classList.contains('today')?' · hoy':''));
      btn.title=btn.getAttribute('aria-label');
    });
    var legend=document.createElement('div'); legend.className='cal-legend';
    legend.innerHTML='<span>Menos</span><i class="l1"></i><i class="l2"></i><i class="l3"></i><i class="l4"></i><span>Más videos</span><span>· punto dorado = hoy</span>';
    grid.insertAdjacentElement('afterend',legend);
  });
}
function stepNet(step){
  var txt=(step.textContent||'').toLowerCase();
  for(var i=0;i<NET_ORDER.length;i++){if(txt.indexOf(NET_NAME[NET_ORDER[i]].toLowerCase())>=0)return NET_ORDER[i];}
  return null;
}
function progressHtml(states,indeterminate,status,sub){
  var done=NET_ORDER.filter(function(n){return states[n]==='done';}).length;
  var applicable=NET_ORDER.filter(function(n){return states[n];}).length||4;
  var pct=indeterminate?null:Math.round(done/applicable*100);
  var state=pct===100?'done':(status.indexOf('Esperando')===0||status.indexOf('Conectando')===0?'wait':'up');
  var nets=NET_ORDER.map(function(n){
    var st=states[n]||'pend';
    return '<span class="rp-net '+st+'" style="--nc:'+NET_COLOR[n]+'">'+LOGOS[n]+'<span>'+NET_NAME[n]+'</span></span>';
  }).join('');
  return '<section class="radar-progress" aria-label="Progreso por red">'
    +'<div class="rp-top"><div class="rp-status" data-state="'+state+'" role="status" aria-live="polite"><span class="rp-dot"></span><span>'+esc(status)+'</span></div>'
    +'<div class="rp-pct" aria-hidden="true">'+(pct==null?'…':pct+'%')+'</div></div>'
    +'<div class="rp-track'+(indeterminate?' indeterminate':'')+'" role="progressbar" aria-valuemin="0" aria-valuemax="100"'
    +(pct==null?' aria-valuetext="Conectando"':' aria-valuenow="'+pct+'" aria-valuetext="'+pct+' por ciento"')
    +' aria-label="'+esc(status)+'"><div class="rp-fill" style="width:'+(pct==null?42:pct)+'%"></div></div>'
    +'<div class="rp-nets">'+nets+'</div>'
    +'<div class="rp-sub">'+esc(sub)+'</div></section>';
}
function decorateProgress(){
  var host=document.getElementById('radar-current'); if(!host)return;
  var sig=host.querySelectorAll('.radar-step').length+':'+[].map.call(host.querySelectorAll('.radar-step'),function(x){return x.className+x.textContent;}).join('|')+':'+(/conectando|checan|leyendo|cargando/i.test(host.textContent||'')?'c':'');
  if(host.dataset.progressSig===sig&&host.querySelector('.radar-progress'))return; host.dataset.progressSig=sig;
  var old=host.querySelector('.radar-progress'); if(old)old.remove();
  var steps=host.querySelectorAll('.radar-step');
  var text=(host.textContent||'').replace(/\s+/g,' ').trim();
  if(steps.length){
    var states={},up=null,done=0;
    steps.forEach(function(step){
      var net=stepNet(step); if(!net)return;
      var st=step.classList.contains('done')?'done':step.classList.contains('up')?'up':'pend';
      states[net]=st; if(st==='up'&&!up)up=net; if(st==='done')done++;
    });
    var total=Object.keys(states).length||steps.length;
    var status,sub;
    if(done>=total){status='Completado en todas las redes';sub='Todas las redes que aplican ya quedaron listas.';}
    else if(up){status='Subiendo a '+NET_NAME[up]+'…';sub=done+' de '+total+' redes listas. El porcentaje cuenta redes terminadas, no inventa avance dentro de la subida.';}
    else{status='Conectando con las redes…';sub='Esperando el primer estado real de publicación.';}
    var wrap=document.createElement('div'); wrap.innerHTML=progressHtml(states,false,status,sub);
    var node=wrap.firstChild;
    var air=host.querySelector('.radar-air,.radar-rest');
    if(air)air.insertAdjacentElement('afterend',node);
    else host.appendChild(node);
    return;
  }
  if(/conectando|checan|leyendo|cargando/i.test(text)){
    var states2={}; NET_ORDER.forEach(function(n){states2[n]='pend';});
    var wrap2=document.createElement('div');
    wrap2.innerHTML=progressHtml(states2,true,'Conectando…','Checando el estado en vivo de Facebook, Instagram, Threads y YouTube.');
    host.appendChild(wrap2.firstChild);
  }
}
function initToTop(){
  var b=document.createElement('button'); b.type='button'; b.className='to-top';
  b.textContent='↑'; b.setAttribute('aria-label','Volver arriba'); b.title='Volver arriba';
  b.addEventListener('click',function(){window.scrollTo({top:0,behavior:'smooth'});});
  document.body.appendChild(b);
  window.addEventListener('scroll',function(){b.classList.toggle('show',window.scrollY>900);},{passive:true});
}

function activeChannelName(){
  var tab=document.querySelector('.chan-nav .tab.on')||document.querySelector('.tab.on');
  if(!tab)return '';
  var span=tab.querySelector('span:last-child');
  return (span?span.textContent:tab.textContent).replace(/\s+/g,' ').trim();
}
function animateNumber(el,to){
  if(!el||to==null)return;
  var from=parseInt((el.textContent||'').replace(/[^\d-]/g,''),10)||0;
  if(window.matchMedia('(prefers-reduced-motion: reduce)').matches){el.textContent=to.toLocaleString('es-MX');return;}
  var t0=null;
  function step(ts){if(!t0)t0=ts;var p=Math.min(1,(ts-t0)/560),e=1-Math.pow(1-p,3);
    el.textContent=Math.round(from+(to-from)*e).toLocaleString('es-MX');
    if(p<1)requestAnimationFrame(step);}
  requestAnimationFrame(step);
  el.classList.remove('num-pop');void el.offsetWidth;el.classList.add('num-pop');
}
function initCoverage(){
  var h1=document.querySelector('h1');if(!h1||document.querySelector('.updated-pill'))return;
  var page=(location.pathname.split('/').pop()||'index.html');
  var sub=h1.parentNode.querySelector('p');
  var txt=sub?sub.textContent.replace(/\s+/g,' ').trim():'';
  var date=(txt.match(/(\d{1,2} dic 2026[^·]*)/)||[])[1];
  var pill=document.createElement('div');pill.className='updated-pill';
  pill.textContent='Actualizado '+(date?date.trim():(page==='envivo.html'?'en vivo':'última lectura'));
  var chips=document.querySelector('.ux-chips');
  if(chips)chips.insertAdjacentElement('beforebegin',pill);else h1.insertAdjacentElement('afterend',pill);
  var map={IG:'Instagram',FB:'Facebook',Threads:'Threads',YT:'YouTube'};
  var anyZero=false;
  document.querySelectorAll('.ux-chip').forEach(function(chip){
    var m=chip.textContent.trim().match(/^(IG|FB|Threads|YT)\s+(\d+)\/(\d+)$/);
    if(!m)return;
    var n=+m[2],total=+m[3],name=map[m[1]];
    chip.textContent=name+' '+n+'/'+total;
    chip.title='Cobertura '+name+': '+n+' de '+total+' canales leídos en esta actualización.'+(n===0?' Se conserva la última lectura guardada.':'');
    if(n===0)anyZero=true;
  });
  if(anyZero&&!document.querySelector('.coverage-footnote')){
    var note=document.createElement('p');note.className='coverage-footnote';
    note.textContent='Cobertura 0/8: esa red no se pudo leer de nuevo; se conserva la última lectura guardada.';
    var foot=document.querySelector('footer');
    if(foot)foot.insertAdjacentElement('afterend',note);else document.body.appendChild(note);
  }
}
function initEvoGuides(){
  document.querySelectorAll('.evo-btns').forEach(function(btns){
    if(btns.dataset.guide)return;btns.dataset.guide='1';
    var guide=document.createElement('div');guide.className='evo-guide';
    guide.innerHTML='<b>Cómo leerla:</b><span>cada punto es una lectura; sube = más vistas totales. Toca un punto para ver fecha y cifra.</span>'
      +['Instagram','Facebook','YouTube'].map(function(n){
        return '<span class="evo-legend" style="--nc:'+NET_COLOR[n.toLowerCase()]+'"><i></i>'+n+'</span>';
      }).join('');
    btns.insertAdjacentElement('afterend',guide);
  });
}
function heatForChannel(name){
  var D=window.MISION_DATA;if(!D)return null;
  var key=name;
  if(!D.channelNetHeat[key]){
    var found=Object.keys(D.channelNetHeat).find(function(k){
      return k.toLowerCase().replace(/\s+/g,'')===name.toLowerCase().replace(/\s+/g,'');
    });
    if(found)key=found;
  }
  return {key:key,nets:D.channelNetHeat[key]||null};
}
function hoursForChannel(name){
  var D=window.MISION_DATA,grid=Array.from({length:7},function(){return Array(24).fill(0);}),total=0;
  if(!D||!D.byDay)return{grid:grid,total:0};
  Object.keys(D.byDay).forEach(function(day){
    var rec=D.byDay[day][name];if(!rec)return;
    var d=new Date(day+'T12:00:00'),dow=(d.getDay()+6)%7;
    rec.forEach(function(v){
      var h=parseInt(String(v.time||'').split(':')[0],10);
      if(!isNaN(h)&&h>=0&&h<24){grid[dow][h]++;total++;}
    });
  });
  return{grid:grid,total:total};
}
function renderHeatChannel(){
  var heat=document.querySelector('.heat');if(!heat)return;
  var name=activeChannelName();if(!name)return;
  var data=heatForChannel(name),nets=data&&data.nets;
  var order=['Instagram','Facebook','YouTube','Threads'];
  var vals=order.map(function(n){return nets&&nets[n]!=null?nets[n]:null;});
  var max=Math.max.apply(null,vals.filter(function(v){return v!=null;}).concat([0]));
  var sum=vals.reduce(function(a,v){return a+(v||0);},0);
  var best=order[vals.indexOf(max)];
  var cards=order.map(function(n,i){
    var v=vals[i],share=v!=null&&sum?Math.round(v/sum*100):null;
    var fill=v!=null&&max?Math.round(Math.sqrt(v/max)*100):0;
    return '<article class="heat-net" style="--nc:'+NET_COLOR[n.toLowerCase()]+';--fill:'+fill+'%">'
      +'<div class="heat-net-head">'+LOGOS[n.toLowerCase()]+'<span>'+n+'</span></div>'
      +'<div class="heat-num" data-to="'+(v==null?'':v)+'">'+(v==null?'sin dato':'0')+'</div>'
      +'<div class="heat-share">'+(share==null?'sin dato en esta lectura':share+'% de las vistas registradas del canal')+'</div>'
      +'<div class="heat-bar"><i style="width:'+fill+'%"></i></div></article>';
  }).join('');
  var hours=hoursForChannel(name),days=['Lun','Mar','Mié','Jue','Vie','Sáb','Dom'];
  var hmax=0;hours.grid.forEach(function(r){r.forEach(function(v){if(v>hmax)hmax=v;});});
  var hourRows=hours.grid.map(function(row,d){
    return '<tr><th>'+days[d]+'</th>'+row.map(function(v,h){
      var lvl=v===0?0:v>=4?4:v===3?3:v===2?2:1;
      return '<td class="h'+lvl+'" title="'+days[d]+' '+h+':00 · '+v+' videos registrados de '+esc(name)+'">'+(v||'·')+'</td>';
    }).join('')+'</tr>';
  }).join('');
  var fold=heat.closest('details');if(fold){var sum=fold.querySelector('summary');if(sum)sum.textContent='Ver mapa de calor de '+name;}
  heat.innerHTML='<h2>Mapa de calor — '+esc(name)+'</h2>'
    +'<p class="m-sub">Cambia con la pestaña del canal. Números reales de la última lectura y del registro de publicaciones.</p>'
    +'<div class="heat-explain"><b>Cómo leerlo:</b> cada tarjeta es una red. El número grande son vistas registradas; el porcentaje dice qué parte del canal viene de esa red; la barra y el fondo se llenan más donde hay más vistas. Abajo, cada cuadrito es día + hora y el número dice cuántos videos se registraron ahí.</div>'
    +'<div class="heat-nets">'+cards+'</div>'
    +'<p class="heat-verdict">'+(max?('<b>'+esc(best)+'</b> es la red más fuerte de '+esc(name)+' en esta lectura, con <b>'+max.toLocaleString('es-MX')+'</b> vistas registradas.'):'Sin dato de vistas por red para '+esc(name)+' en esta lectura.')+'</p>'
    +dayHeatHtml(name)+'<div class="heat-hours"><h3>Hora × día de publicación — '+esc(name)+'</h3>'
    +(hours.total?'<table aria-label="Videos registrados por día y hora de '+esc(name)+'"><tr><th></th>'+Array.from({length:24},function(_,h){return '<th>'+(h%3===0?h+'h':'')+'</th>';}).join('')+'</tr>'+hourRows+'</table>'
      :'<p class="cal-empty">Sin registro de horarios para este canal en la fuente disponible.</p>')
    +'</div>';
  heat.querySelectorAll('.heat-num[data-to]').forEach(function(el){
    if(el.dataset.to!=='')animateNumber(el,+el.dataset.to);
  });
}
function initHeatChannel(){
  if(!document.querySelector('.heat'))return;
  renderHeatChannel();
  document.querySelectorAll('.chan-nav .tab,.tab').forEach(function(t){
    t.addEventListener('click',function(){setTimeout(renderHeatChannel,60);});
  });
}

function timelineSlots(labels){
  var months={ene:0,feb:1,mar:2,abr:3,may:4,jun:5,jul:6,ago:7,sep:8,oct:9,nov:10,dic:11};
  var parsed=labels.map(function(l){var m=l.match(/(\d+)\s+(\w+)\s+·\s+(\w+)/);return m?{day:+m[1],month:months[m[2]],part:m[3],label:l}:null;}).filter(Boolean);
  if(!parsed.length)return labels.map(function(l,i){return{label:l,index:i};});
  var first=parsed[0],last=parsed[parsed.length-1];
  var start=new Date(2026,first.month,first.day),end=new Date(2026,last.month,last.day),slots=[];
  var byKey={};labels.forEach(function(l,i){byKey[l]=i;});
  var monthNames=['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic'];
  for(var d=new Date(start);d<=end;d.setDate(d.getDate()+1)){
    ['mañana','tarde'].forEach(function(part){
      var label=d.getDate()+' '+monthNames[d.getMonth()]+' · '+part;
      var alt=part==='mañana'?d.getDate()+' '+monthNames[d.getMonth()]+' · mediodía':d.getDate()+' '+monthNames[d.getMonth()]+' · noche';
      var idx=byKey[label]!=null?byKey[label]:(byKey[alt]!=null?byKey[alt]:null);
      slots.push({label:idx!=null?labels[idx]:label,index:idx,gap:idx==null});
    });
  }
  return slots;
}
function expandedSeries(labels,values){return timelineSlots(labels).map(function(s){return s.index==null?null:(values[s.index]==null?null:values[s.index]);});}
function activeChannelKey(){var p=document.querySelector('.panel.on');return p?p.id.replace('panel-',''):null;}
function dayHeatHtml(name){
  var key=activeChannelKey(),D=window.EVO&&window.EVO[key];if(!D)return '';
  var slots=timelineSlots(D.labels),order=['Instagram','Facebook','YouTube','Threads'];
  var rows=order.map(function(net){
    var vals=expandedSeries(D.labels,D[net]||[]),nums=vals.filter(function(v){return v!=null&&v>0;});
    var min=Math.min.apply(null,nums.concat([0])),max=Math.max.apply(null,nums.concat([0]));
    var cells=slots.map(function(slot,i){
      var v=vals[i];
      if(v==null)return '<i class="day-heat-cell gap" title="'+esc(slot.label)+' · '+net+': sin lectura (hueco honesto)"></i>';
      var t=max>min?(Math.log10(v+1)-Math.log10(min+1))/(Math.log10(max+1)-Math.log10(min+1)):1;
      var prev=null,prevLabel='';
      for(var j=i-1;j>=0;j--){if(vals[j]!=null){prev=vals[j];prevLabel=slots[j].label;break;}}
      var delta=prev==null?'primera lectura':((v-prev>=0?'+':'')+(v-prev).toLocaleString('es-MX')+' vs '+prevLabel);
      return '<i class="day-heat-cell" style="--nc:'+NET_COLOR[net.toLowerCase()]+';--a:'+(0.16+t*0.84).toFixed(2)+'" title="'+esc(slot.label)+' · '+net+': '+v.toLocaleString('es-MX')+' vistas · '+esc(delta)+'"></i>';
    }).join('');
    return '<div class="day-heat-row"><span style="--nc:'+NET_COLOR[net.toLowerCase()]+'">'+LOGOS[net.toLowerCase()]+net+'</span><div class="day-heat-cells">'+cells+'</div></div>';
  }).join('');
  var gaps=slots.filter(function(s){return s.gap;}).length;
  return '<div class="day-heat"><h3>Día a día — mañana y tarde</h3>'
    +'<p class="day-heat-note">Cada cuadrito es una lectura de '+esc(name)+'. Color más fuerte = más vistas en esa red. '
    +(gaps?'Los cuadritos rayados son días sin lectura: hueco honesto, la línea no salta como si nada. ':'')
    +'Toca o pasa el cursor para ver fecha, vistas y cambio.</p>'+rows
    +'<div class="day-heat-axis"><span>'+esc(slots[0].label)+'</span><span>'+esc(slots[slots.length-1].label)+'</span></div></div>';
}
function installEvolution(){
  if(!window.EVO)return;
  window.drawEvo=function(ch,focus){
    var d=window.EVO[ch],cv=document.getElementById('evo-'+ch);if(!d||!cv)return;
    if(!window.Chart){
      var slots0=timelineSlots(d.labels),order0=['Instagram','Facebook','YouTube','Threads'];
      var all=[];order0.forEach(function(n){expandedSeries(d.labels,d[n]||[]).forEach(function(v){if(v>0)all.push(v);});});
      var mn=Math.min.apply(null,all.concat([1])),mx=Math.max.apply(null,all.concat([10]));
      var W=920,H=230,L=58,R=18,T=18,B=34;
      var X=function(i){return L+i*(W-L-R)/Math.max(1,slots0.length-1);};
      var Y=function(v){return T+(1-(Math.log10(v)-Math.log10(mn))/(Math.log10(mx)-Math.log10(mn)||1))*(H-T-B);};
      var paths=order0.map(function(net){
        var vals=expandedSeries(d.labels,d[net]||[]),segs=[],cur=[];
        vals.forEach(function(v,i){if(v>0)cur.push([i,v]);else{if(cur.length)segs.push(cur);cur=[];}});
        if(cur.length)segs.push(cur);
        var lines=segs.map(function(seg){return '<polyline fill="none" stroke="'+NET_COLOR[net.toLowerCase()]+'" stroke-width="'+(!focus||focus===net?3:1.6)+'" stroke-linejoin="round" stroke-linecap="round" points="'+seg.map(function(p){return X(p[0]).toFixed(1)+','+Y(p[1]).toFixed(1);}).join(' ')+'"/>';}).join('');
        var dots=vals.map(function(v,i){if(!(v>0))return '';var prev=null,pl='';for(var j=i-1;j>=0;j--){if(vals[j]>0){prev=vals[j];pl=slots0[j].label;break;}}
          var delta=prev==null?'primera lectura':((v-prev>=0?'+':'')+(v-prev).toLocaleString('es-MX')+' vs '+pl);
          return '<circle cx="'+X(i).toFixed(1)+'" cy="'+Y(v).toFixed(1)+'" r="3.4" fill="'+NET_COLOR[net.toLowerCase()]+'" stroke="#fff" stroke-width="1.3"><title>'+esc(slots0[i].label)+' · '+net+': '+v.toLocaleString('es-MX')+' vistas · '+esc(delta)+'</title></circle>';}).join('');
        return lines+dots;
      }).join('');
      var legend=order0.map(function(net,i){return '<span class="evo-legend" style="--nc:'+NET_COLOR[net.toLowerCase()]+'"><i></i>'+net+'</span>';}).join('');
      cv.outerHTML='<div id="evo-'+ch+'" class="evo-svg" role="img" aria-label="Evolución día a día por red, con huecos donde no hubo lectura"><div class="evo-guide">'+legend+'</div><svg viewBox="0 0 '+W+' '+H+'" preserveAspectRatio="none" aria-hidden="true">'
        +[10,100,1000,10000,100000].filter(function(v){return v>=mn&&v<=mx;}).map(function(v){return '<line x1="'+L+'" x2="'+(W-R)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="rgba(120,135,155,.18)"/><text x="4" y="'+(Y(v)+4)+'" font-size="11" fill="currentColor">'+v.toLocaleString('es-MX')+'</text>';}).join('')
        +paths+'<text x="'+L+'" y="'+(H-8)+'" font-size="11" fill="currentColor">'+esc(slots0[0].label)+'</text><text x="'+(W-R)+'" y="'+(H-8)+'" text-anchor="end" font-size="11" fill="currentColor">'+esc(slots0[slots0.length-1].label)+'</text></svg></div>';
      var note0=document.getElementById('evo-'+ch).closest('.card').querySelector('.note');
      if(note0)note0.textContent='Día a día, mañana y tarde cuando hubo lectura. Si falta un día, la línea se corta: hueco honesto, sin salto escondido. Toca un punto para ver fecha, vistas y cambio.';
      return;
    }
    if(window.evoObjs&&window.evoObjs[ch])window.evoObjs[ch].destroy();
    var slots=timelineSlots(d.labels),labels=slots.map(function(s){return s.label;});
    var order=['Instagram','Facebook','YouTube','Threads'];
    var datasets=order.map(function(net){
      var vals=expandedSeries(d.labels,d[net]||[]).map(function(v){return v!=null&&v>0?v:null;});
      var active=!focus||focus===net;
      return{label:net,data:vals,borderColor:NET_COLOR[net.toLowerCase()],backgroundColor:NET_COLOR[net.toLowerCase()],
        borderWidth:active?3:1.6,pointRadius:active?3.2:2,pointHoverRadius:6,pointBackgroundColor:NET_COLOR[net.toLowerCase()],
        pointBorderColor:'#fff',pointBorderWidth:1.4,tension:.28,spanGaps:false,fill:false,opacity:active?1:.45};
    }).filter(function(x){return x.data.some(function(v){return v!=null;});});
    var dark=document.documentElement.getAttribute('data-theme')==='dark';
    window.evoObjs=window.evoObjs||{};
    window.evoObjs[ch]=new Chart(cv,{type:'line',data:{labels:labels,datasets:datasets},options:{
      responsive:true,maintainAspectRatio:false,interaction:{mode:'nearest',intersect:false},
      animation:{duration:window.matchMedia('(prefers-reduced-motion: reduce)').matches?0:750,easing:'easeOutQuart'},
      plugins:{legend:{position:'top',align:'end',labels:{color:dark?'#e8eff5':'#2b3a4a',usePointStyle:true,pointStyle:'line',boxWidth:26,font:{size:12,weight:'700'}}},
        tooltip:{backgroundColor:'rgba(15,23,42,.94)',titleColor:'#f8fafc',bodyColor:'#e2e8f0',padding:11,cornerRadius:10,displayColors:true,
          callbacks:{title:function(it){return it[0].label;},
            label:function(c){
              var vals=c.dataset.data,v=c.parsed.y,prev=null,prevLabel='';
              for(var j=c.dataIndex-1;j>=0;j--){if(vals[j]!=null){prev=vals[j];prevLabel=labels[j];break;}}
              var delta=prev==null?'primera lectura':((v-prev>=0?'+':'')+(v-prev).toLocaleString('es-MX')+' vs '+prevLabel);
              return ' '+c.dataset.label+': '+v.toLocaleString('es-MX')+' vistas · '+delta;
            },
            afterBody:function(it){var s=slots[it[0].dataIndex];return s&&s.gap?'Sin lectura ese día':'';}}}},
      scales:{y:{type:'logarithmic',title:{display:true,text:'Vistas totales (escala logarítmica)',color:dark?'#a7b8c6':'#6d7f8f',font:{size:11,weight:'700'}},
          grid:{color:dark?'rgba(167,184,196,.13)':'rgba(109,127,143,.13)'},
          ticks:{color:dark?'#cbd5e1':'#475569',callback:function(v){return [10,100,1000,10000,100000,1000000].indexOf(v)>=0?v.toLocaleString('es-MX'):'';}}},
        x:{title:{display:true,text:'Día · mañana / tarde',color:dark?'#a7b8c6':'#6d7f8f',font:{size:11,weight:'700'}},
          grid:{display:false},ticks:{color:dark?'#cbd5e1':'#475569',maxRotation:0,autoSkip:true,maxTicksLimit:8,
            callback:function(v){var l=labels[v]||'';return l.replace(' · mañana','').replace(' · tarde','').replace(' · mediodía','').replace(' · noche','');}}}}}});
    var note=cv.closest('.card')&&cv.closest('.card').querySelector('.note');
    if(note)note.textContent='Día a día, mañana y tarde cuando hubo lectura. Si falta un día, la línea se corta: hueco honesto, sin salto escondido. Toca un punto para ver fecha, vistas y cambio.';
  };
  window.setEvoNet=function(ch,net,btn){
    var p=document.getElementById('panel-'+ch);
    if(p)p.querySelectorAll('.evo-btn').forEach(function(b){b.classList.toggle('on',b===btn);});
    window.drawEvo(ch,net);
  };
  var key=activeChannelKey();if(key)window.drawEvo(key,'Instagram');
}
function parseViews(txt){var m=String(txt||'').replace(/,/g,'').match(/(\d+(?:\.\d+)?)/);return m?parseFloat(m[1]):0;}
function enhanceAnalysis(){
  if(!document.body.classList.contains('analisis'))return;
  document.querySelectorAll('.panel').forEach(function(panel){
    var head=panel.querySelector('.chhead-lg .hd');
    if(head&&!head.dataset.enhanced){
      head.dataset.enhanced='1';
      var m=head.innerHTML.match(/^\s*(?:<span[^>]*>)?\s*(@[\w.]+)\s*·\s*([\s\S]*)$/);
      if(m)head.innerHTML='<span class="chan-handle">'+m[1]+'</span><span class="chan-verdict">'+m[2].replace('</span>','')+'</span>';
    }
    var hora=[].find.call(panel.querySelectorAll('p'),function(p){return p.textContent.indexOf('Hora ideal:')>=0;});
    var topCover=panel.querySelector('.netcard .nsec.top img,.netcard .nsec.top .vthumb-fb,.netcard .nsec.top .vthumb-av-slot');
    if(hora&&!hora.classList.contains('hora-ideal')){
      hora.classList.add('hora-ideal');
      var txt=hora.innerHTML;
      hora.innerHTML=(topCover?'<span class="hora-thumb">'+topCover.outerHTML+'</span>':'')
        +'<span class="hora-copy">'+txt+'<small>Evidencia: el video que más pegó del canal. La hora sale de cuándo rindieron mejor, no es una regla fija.</small></span>';
    }
    if(panel.querySelector('.compare-visual'))return;
    var rows=[];
    panel.querySelectorAll('.netcard').forEach(function(card){
      var net=(card.querySelector('.neth')||{}).textContent||'';
      net=net.trim();
      var top=card.querySelector('.nsec.top'),worst=[].find.call(card.querySelectorAll('.nsec'),function(x){return x.textContent.indexOf('El que menos')>=0;});
      function item(el,kind){
        if(!el)return null;
        var title=(el.querySelector('h4')||{}).textContent||'sin dato';
        var vv=[].map.call(el.querySelectorAll('.vv'),function(x){return x.textContent;}).join(' ');
        var views=parseViews((vv.match(/([\d,]+)\s*vistas/)||[])[1]||'');
        var cover=el.querySelector('img.vthumb,.vthumb-fb,.vthumb-av-slot');
        return{net:net,kind:kind,title:title.trim(),views:views,cover:cover?cover.outerHTML:''};
      }
      var a=item(top,'pegó'),b=item(worst,'no pegó');
      if(a)rows.push(a);if(b)rows.push(b);
    });
    if(!rows.length)return;
    var max=Math.max.apply(null,rows.map(function(r){return r.views;}).concat([1]));
    var html='<section class="compare-visual" aria-label="Comparador visual qué pegó y qué no pegó">'
      +'<div class="compare-head"><h3>Qué pegó vs qué no pegó</h3><p>Portadas y barras en la misma escala logarítmica: se ve la diferencia sin esconder los videos chicos.</p></div>'
      +'<div class="compare-grid">'+rows.map(function(r){
        var pct=r.views?Math.max(4,Math.round(Math.log10(r.views+1)/Math.log10(max+1)*100)):0;
        var good=r.kind==='pegó';
        return '<article class="compare-item '+(good?'good':'bad')+'" style="--nc:'+(NET_COLOR[r.net.toLowerCase()]||'#7d9fd1')+'">'
          +'<div class="compare-cover">'+(r.cover||'<div class="vthumb-fb">▶</div>')+'<span>'+esc(r.net)+'</span></div>'
          +'<div class="compare-body"><b>'+(good?'Sí pegó':'No pegó')+'</b><h4>'+esc(r.title)+'</h4>'
          +'<div class="compare-bar"><i style="width:'+pct+'%"></i></div>'
          +'<small>'+(r.views?r.views.toLocaleString('es-MX')+' vistas':'sin dato de vistas')+'</small></div></article>';
      }).join('')+'</div></section>';
    var anchor=panel.querySelector('.car-wrap');
    if(anchor)anchor.insertAdjacentHTML('beforebegin',html);
  });
}
function init(){
  initNav(); setTimeout(initCoverage,380); initTables(); decorateCalendar(document); decorateProgress(); initEvoGuides(); initHeatChannel(); setTimeout(installEvolution,500); enhanceAnalysis(); initToTop();
  var mo=new MutationObserver(function(muts){
    var cal=false,prog=false;
    muts.forEach(function(m){
      var t=m.target;
      if(t.closest&&t.closest('#mision-host'))cal=true;
      if(t.closest&&t.closest('#radar-current')&&!(t.closest&&t.closest('.radar-progress')))prog=true;
    });
    if(cal)decorateCalendar(document);
    if(prog)decorateProgress();
  });
  mo.observe(document.body,{childList:true,subtree:true});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();

;
/* Marca 2 (13 dic 2026): i18n completo ES/EN (todos los textos visibles),
   órbita de redes alrededor del video en En vivo y resumen de monetización.
   Solo presentación: no toca datos ni handlers existentes. */
(function(){
"use strict";
/* ---------- i18n completo ---------- */
var PHRASES=[
["Qué pegó","What worked"],["Qué no pegó","What didn't work"],["más vistas","more views"],
["Cómo se mejora","How to improve it"],["Mapa de calor","Heat map"],["Mapas de calor","Heat maps"],
["Canal × red","Channel × network"],["Hora × día","Hour × day"],["Fórmula del video perfecto","Perfect video formula"],
["Por red: qué pegó y qué no","By network: what worked and what didn't"],
["El que menos pega","Lowest performer"],["Se replica","Repeat it"],["Qué le faltó","What it lacked"],
["En reposo, todo al día","Resting, all up to date"],["Cloudflare vigilando la cola","Cloudflare watching the queue"],
["Listo para el próximo video","Ready for the next video"],["Checando con la API","Checking with the API"],
["Cloudflare automatizando","Cloudflare automating"],["La API subiendo, poco a poco","The API uploading, little by little"],
["Subiendo con calma, sin saturar la cuenta","Uploading calmly, without saturating the account"],
["Cada red en su órbita","Each network in its orbit"],["¡Ya quedó en esa red!","Done on that network!"],
["Una órbita menos, sigue la siguiente","One orbit down, next one coming"],
["canal elegido: revisa sus metas y horas abajo","selected channel: check its goals and hours below"],
["canal más cerca de cobrar","channel closest to getting paid"],
["horas de YouTube sumando los","YouTube hours across the"],["Resumen rápido","Quick summary"],
["Top videos por red","Top videos by network"],["Por red: más visto, menos visto y promedio","By network: most viewed, least viewed and average"],
["Los que más están creciendo ahorita","Fastest growing right now"],
["Evolución del canal — vistas totales por lectura","Channel evolution — total views per reading"],
["Actualizado el","Updated on"],["El video con más vistas de este canal está en","This channel's most-viewed video is on"],
["Las cifras con + son lo que subió desde la lectura anterior","Figures with + are the gain since the previous reading"],
["Horas de","Hours on"],["en 28 días","in 28 days"],["Metas — cuánto falta para cobrar","Goals — how far from getting paid"],
["Monitor de Canales","Channel Monitor"],["Última lectura","Last reading"],["última lectura","last reading"],
["relectura pendiente","re-read pending"],["YouTube al día","YouTube up to date"],
["En vivo, al instante","Live, in real time"],["Publicando ahora","Publishing now"],["En vivo","Live"],
["Videos subidos hoy","Videos uploaded today"],["Videos por subir","Videos to upload"],
["Listos para publicar","Ready to publish"],["Esperando tu decisión","Waiting for your decision"],
["Historias y Repost","Stories & Reposts"],["Sin videos listos","No videos ready"],
["Nada automatizando ahora mismo","Nothing automating right now"],["Cola vacía por hoy","Queue empty for today"],
["Sin actividad todavía hoy","No activity yet today"],["Conectando","Connecting"],["Actualizado","Updated"],
["solo hoy","today only"],["Solo hoy","Today only"],["hora de Ciudad de México","Mexico City time"],
["Estadísticas","Statistics"],["Análisis de canales","Channel analysis"],["Análisis","Analysis"],
["Monetización","Monetization"],["Portada","Home"],["Resumen","Summary"],["Oscuro","Dark"],["Claro","Light"],
["sin dato","no data"],["Sin dato","No data"],["pendiente","pending"],["Pendiente","Pending"],["pendientes","pending"],
["Listo","Done"],["listo","done"],["Subiendo ahora","Uploading now"],["Subiendo","Uploading"],["subiendo","uploading"],
["En espera","Waiting"],["en cola","in queue"],["en total","in total"],["seguidores","followers"],["Seguidores","Followers"],
["vistas","views"],["Vistas","Views"],["me gusta","likes"],["comentarios","comments"],["guardados","saves"],
["compartidos","shares"],["reacciones","reactions"],["respuestas","replies"],["impresiones","impressions"],
["canales","channels"],["canal","channel"],["Canal","Channel"],["videos","videos"],["video","video"],
["lectura de la mañana","morning reading"],["lectura de la tarde","afternoon reading"],["lectura","reading"],
["mañana","morning"],["tarde","afternoon"],["noche","night"],["hoy","today"],["ayer","yesterday"],
["semana","week"],["días","days"],["día","day"],["horas","hours"],["hora","hour"],["minutos","minutes"],
["en los últimos","in the last"],["últimos","last"],["último","last"],["Último","Last"],["próximo","next"],["Próximo","Next"],
["Siguiente","Next"],["Anterior","Previous"],["ver","show"],["ocultar","hide"],["más","more"],["menos","less"],
["de mayor a menor","from highest to lowest"],["Ordenados","Sorted"],["por vistas totales","by total views"],
["El que más pegó","Top performer"],["El que menos pegó","Lowest performer"],["Por qué pegó","Why it worked"],
["Por qué no pegó","Why it didn't work"],["Tu próximo video","Your next video"],["Hora ideal","Best time"],
["Novedades","What's new"],["Evolución del canal","Channel evolution"],["creciendo","growing"],
["Metas","Goals"],["cuánto falta para cobrar","how far from getting paid"],["faltan","to go"],
["Esta red paga por esto","What each network pays for"],["Simulador","Simulator"],
["¿cuánto pagaría con X vistas?","how much would X views pay?"],["Bloqueos de monetización","Monetization blocks"],
["Tips","Tips"],["Lo que conviene hacer","What to do"],["Toca un tip para leerlo completo","Tap a tip to read it in full"],
["Todo en dólares","All in US dollars"],["el dinero está en llegar a","the money is in reaching"],
["y en los largos de 8+ minutos","and in 8+ minute long videos"],
["Horas vistas en los últimos 28 días","Watch hours in the last 28 days"],
["Es el ritmo actual, no el acumulado de 12 meses que pide YouTube para cobrar (4,000 h)","This is the current pace, not the 12-month total YouTube requires to pay (4,000 h)"],
["Los 5 videos con más vistas en YouTube y lo que pagarían si fueran Shorts","The 5 most-viewed YouTube videos and what they would pay as Shorts"],
["Estimado","Estimate"],["estimado","estimate"],["Video","Video"],["Hecho","Done"],["A mano","Manual"],
["Hazlo desde la app de Instagram","Do it from the Instagram app"],["Sin portada","No cover"],["Portada de","Cover of"],
["empezó hace","started"],["hace menos de 1 min","less than 1 min ago"],["desde","since"],
["Paso","Step"],["de","of"],["en","in"],["y","and"],["con","with"],["sin","without"],["para","for"],["por","per"],
["ene","Jan"],["feb","Feb"],["mar","Mar"],["abr","Apr"],["may","May"],["jun","Jun"],["jul","Jul"],["ago","Aug"],
["sep","Sep"],["oct","Oct"],["nov","Nov"],["dic","Dec"]
];
/* Frases largas primero; las cortas (de/en/y) solo como palabra completa */
PHRASES.sort(function(a,b){return b[0].length-a[0].length;});
function escRe(s){return s.replace(/[.*+?^${}()|[\]\\]/g,"\\$&");}
var RULES=PHRASES.map(function(p){return [new RegExp("(^|[^\\p{L}])("+escRe(p[0])+")(?=$|[^\\p{L}])","gu"),p[1]];});
function translate(s){
  s=s.replace(/(\d{1,2}) (ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic) (\d{4})/g,function(m,d,mo,y){
    var M={ene:"Jan",feb:"Feb",mar:"Mar",abr:"Apr",may:"May",jun:"Jun",jul:"Jul",ago:"Aug",sep:"Sep",oct:"Oct",nov:"Nov",dic:"Dec"};
    return M[mo]+" "+d+", "+y;});
  RULES.forEach(function(r){s=s.replace(r[0],function(m,pre){return pre+r[1];});});
  return s;
}
var ORIG=new WeakMap(), applying=false;
function lang(){try{return localStorage.getItem("siteLang")||"es";}catch(e){return "es";}}
function walk(root){
  var tw=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:function(n){
    if(!n.nodeValue||!n.nodeValue.trim())return NodeFilter.FILTER_REJECT;
    var p=n.parentElement;if(!p)return NodeFilter.FILTER_REJECT;
    if(p.closest("script,style,svg,.lang-toggle"))return NodeFilter.FILTER_REJECT;
    return NodeFilter.FILTER_ACCEPT;}});
  var nodes=[],n;while(n=tw.nextNode())nodes.push(n);
  return nodes;
}
var langApplied=false;
function applyLang(){
  var en=lang()==="en";
  if(!en&&!langApplied)return; /* ES por defecto: no recorrer todo el DOM */
  langApplied=true;
  applying=true;
  walk(document.body).forEach(function(n){
    if(!ORIG.has(n))ORIG.set(n,n.nodeValue);
    var orig=ORIG.get(n);
    /* si el nodo cambió por render dinámico, el original guardado ya no aplica */
    if(!en){if(n.nodeValue!==orig)n.nodeValue=orig;}
    else{var t=translate(orig);if(n.nodeValue!==t)n.nodeValue=t;}
  });
  if(!ORIG.has(document.title)){}
  document.title=en?translate(document.title.replace("Channel Monitor","Monitor de Canales")):document.title;
  applying=false;
}
var debounce=null;
new MutationObserver(function(){
  if(applying||lang()!=="en")return;
  clearTimeout(debounce);debounce=setTimeout(applyLang,120);
}).observe(document.body,{childList:true,subtree:true,characterData:true});
/* Enganchar al toggle existente sin romperlo */
var prevSet=window.siteSetLang;
window.siteSetLang=function(l){if(prevSet)prevSet(l);setTimeout(applyLang,30);};
document.addEventListener("DOMContentLoaded",function(){setTimeout(applyLang,60);});
setTimeout(applyLang,300);

/* ---------- Portadas diferidas por canal (covers-<slug>.js) ---------- */
(function(){
  var imgs=[].slice.call(document.querySelectorAll("img[data-cover]"));
  if(!imgs.length)return;
  function load(img){
    var key=img.getAttribute("data-cover");
    var apply=function(){var u=window.COVERS&&window.COVERS[key];if(u)img.src=u;return !!u;};
    if(apply())return;
    if(!window.__loadCovers)return;
    var panel=img.closest&&img.closest('[id^="panel-"]');
    var slug=panel?panel.id.replace(/^panel-/,""):"comun";
    window.__loadCovers(slug).then(function(){
      /* Respaldo: si la portada no estaba en ese archivo, el comun. */
      if(!apply()&&slug!=="comun")return window.__loadCovers("comun").then(apply);
    }).catch(function(){});
  }
  var io=null;
  function observe(img){
    if(io)io.observe(img);else load(img);
  }
  if("IntersectionObserver" in window){
    io=new IntersectionObserver(function(es){es.forEach(function(e){
      if(e.isIntersecting){load(e.target);io.unobserve(e.target);}});},
      {rootMargin:"250px"});
    imgs.forEach(observe);
  }else imgs.forEach(load);
  /* v4: imagenes data-cover agregadas despues (ux.js clona los avatares
     del selector de Monetizacion a los 220ms, cuando este cargador ya
     corrio: quedaban con src="" para siempre). Observar agregados. */
  if("MutationObserver" in window){
    new MutationObserver(function(muts){
      muts.forEach(function(m){
        m.addedNodes.forEach(function(n){
          if(n.nodeType!==1)return;
          if(n.matches&&n.matches("img[data-cover]")&&!n.getAttribute("src"))observe(n);
          if(n.querySelectorAll)n.querySelectorAll("img[data-cover]").forEach(function(img){
            if(!img.getAttribute("src"))observe(img);});
        });
      });
    }).observe(document.body,{childList:true,subtree:true});
  }
})();

/* ---------- Órbita de redes alrededor del video ---------- */
var orbitSig="";
function buildOrbit(){
  var cur=document.getElementById("radar-current");if(!cur)return;
  var cover=cur.querySelector(".radar-cover-wrap,.radar-cover,.radar-thumb");
  var steps=cur.querySelectorAll(".radar-step");
  if(!cover||!steps.length)return;
  var sig=[].map.call(steps,function(s){return s.className;}).join("|")+"#"+(cover.querySelector("img")?"img":"no");
  if(sig===orbitSig&&cur.querySelector(".m2-node"))return;
  orbitSig=sig;
  var host=cover.parentElement;
  if(!host.classList.contains("m2-orbit"))host.classList.add("m2-orbit");
  host.querySelectorAll(".m2-node,.m2-orbit-ring").forEach(function(e){e.remove();});
  ["","r2"].forEach(function(c){var r=document.createElement("div");r.className="m2-orbit-ring "+c;host.appendChild(r);});
  var pos=[[50,-4],[104,50],[50,104],[-4,50]];
  steps.forEach(function(step,i){
    var logo=step.querySelector(".r-logo svg,.r-logo");if(!logo||i>3)return;
    var node=document.createElement("div");
    var st=step.classList.contains("done")?"done":(step.classList.contains("up")?"up":"pend");
    node.className="m2-node "+st;
    node.style.left=pos[i][0]+"%";node.style.top=pos[i][1]+"%";
    node.style.setProperty("--nc",step.style.getPropertyValue("--nc")||"#f59e0b");
    node.innerHTML=logo.outerHTML+'<span class="m2-badge">✓</span>';
    host.appendChild(node);
  });
}
var _orbitHost=document.getElementById("radar-current");
if(_orbitHost)new MutationObserver(function(){buildOrbit();}).observe(_orbitHost,{childList:true,subtree:true});

/* ---------- Resumen de monetización (datos reales del DOM) ---------- */
function monetSummary(){
  if(!document.body.classList.contains("monet"))return;
  if(document.getElementById("m2-monet"))return;
  var rows=[].slice.call(document.querySelectorAll("table.monet tr"));
  var data=[];
  rows.forEach(function(r){
    var cells=r.querySelectorAll("td");if(cells.length<2)return;
    var m=(cells[1].textContent||"").match(/([\d,.]+)\s*h/);
    if(m)data.push({name:cells[0].textContent.trim(),hours:parseFloat(m[1].replace(",",""))});
  });
  if(!data.length)return;
  data.sort(function(a,b){return b.hours-a.hours;});
  var total=data.reduce(function(s,d){return s+d.hours;},0);
  var lead=data[0];
  var card=document.createElement("div");card.className="card";card.id="m2-monet";
  card.innerHTML="<h2>🧭 Resumen rápido</h2>"+
   '<div class="m2-monet-grid">'+
   '<div class="m2-monet-tile"><b>'+lead.name+"</b><span>canal más cerca de cobrar: "+lead.hours.toFixed(1)+" h de YouTube en 28 días</span></div>"+
   '<div class="m2-monet-tile"><b>'+total.toFixed(1)+' h</b><span>horas de YouTube sumando los '+data.length+" canales (28 días)</span></div>"+
   '<div class="m2-monet-tile"><b>4,000 h</b><span>meta de YouTube (12 meses) o 10 M de vistas de Shorts en 90 días, + 1,000 suscriptores</span></div>'+
   "</div>"+
   '<ul class="m2-req">'+
   "<li><b>YouTube:</b> paga al entrar a YPP (1,000 suscriptores + 4,000 h en 12 meses, o 10 M de vistas de Shorts en 90 días).</li>"+
   "<li><b>Facebook:</b> Content Monetization es por invitación; los Reels pagan por vistas una vez dentro.</li>"+
   "<li><b>Instagram y Threads:</b> no pagan por vistas; ahí el valor son seguidores, ventas y guías.</li>"+
   "</ul>";
  var wrap=document.querySelector(".wrap");
  var nav=wrap?wrap.querySelector(".pagenav"):null;
  if(nav&&nav.nextSibling)wrap.insertBefore(card,nav.nextSibling);
  else if(wrap)wrap.appendChild(card);
  if(lang()==="en")setTimeout(applyLang,30);
}
document.addEventListener("DOMContentLoaded",monetSummary);
setTimeout(monetSummary,400);
})();

;
/* Mejora 13 (13 dic 2026): hora ideal/mapa solo del canal elegido, frases
   En vivo según fase real, nota clara en Estadísticas, selector en
   Monetización. Solo presentación; datos reales del DOM. Sin sondeo:
   En vivo sigue solo por push WebSocket del Worker. */
(function(){
"use strict";
function $(s,r){return (r||document).querySelector(s);}
function $$(s,r){return [].slice.call((r||document).querySelectorAll(s));}
function selectedChannelName(){
  var t=$('.tabs .tab.on span');return t?t.textContent.trim():null;
}
/* --- Análisis: hora ideal + mapa de calor solo del canal seleccionado --- */
function filterByChannel(){
  var name=selectedChannelName();if(!name)return;
  $$('.sec-horas .hours-table tr').forEach(function(tr,i){
    if(i===0)return;
    tr.classList.toggle('m13-hide',tr.textContent.indexOf(name)<0);
  });
  var h=$('.sec-horas h2');
  if(h&&h.textContent!=='🕐 Hora ideal — '+name)h.textContent='🕐 Hora ideal — '+name;
  $$('.heat table').forEach(function(tbl,ti){
    if(ti>0)return; /* canal × red: solo su fila; hora×día es general */
    $$('tr',tbl).forEach(function(tr,i){
      if(i===0)return;
      tr.classList.toggle('m13-hide',tr.textContent.indexOf(name)<0);
    });
  });
  var hh=$('.heat h2');if(hh&&hh.textContent!=='Mapa de calor — '+name)hh.textContent='Mapa de calor — '+name;
}
/* --- Estadísticas: fuera el mapa duplicado (vive en Análisis) --- */
function statsHeat(){
  if(!document.body.classList.contains('stats'))return;
  $$('.heat').forEach(function(el){el.remove();});
}
/* --- Estadísticas: nota clara bajo seguidores/vistas por red --- */
function statsNotes(){
  if(!document.body.classList.contains('stats'))return;
  $$('.panel').forEach(function(p){
    if(p.querySelector('.m13-netnote'))return;
    var card=p.querySelector('.card');if(!card)return;
    var best=null;
    $$('.net',p).forEach(function(n){
      var top=n.querySelector('.top');if(!top)return;
      var m=top.textContent.match(/([\d,]+)\s*$/);
      var v=m?parseInt(m[1].replace(/,/g,''),10):0;
      var net=(n.querySelector('h3')||{}).textContent||'';
      if(!best||v>best.v)best={v:v,net:net.replace('↗','').trim(),top:top.textContent.replace('🏆','').trim()};
    });
    if(!best||!best.v)return;
    var d=document.createElement('div');d.className='m13-netnote';
    d.textContent='Actualizado el 12 dic 2026. El video con más vistas de este canal está en '+best.net+': '+best.top+'. Las cifras con + son lo que subió desde la lectura anterior.';
    card.appendChild(d);
  });
}
/* --- En vivo: frases bonitas según la fase real del radar --- */
var PHRASES={
  idle:['En reposo, todo al día ✨','Cloudflare vigilando la cola ☁️','Listo para el próximo video 🎬'],
  connecting:['Checando con la API… 🔌','Cloudflare automatizando ☁️'],
  uploading:['La API subiendo, poco a poco 🚀','Subiendo con calma, sin saturar la cuenta 🌿','Cloudflare automatizando ☁️','Cada red en su órbita 🪐'],
  done:['¡Ya quedó en esa red! ✅','Una órbita menos, sigue la siguiente 🪐']
};
function livePhrase(){
  if(!document.body.classList.contains('envivo'))return;
  var host=$('#panel-live')||$('.wrap');if(!host)return;
  var el=$('.m13-phrase');
  if(!el){
    el=document.createElement('div');el.className='m13-phrase';el.setAttribute('aria-live','polite');
    var anchor=$('.radar-head')||host.firstElementChild;
    if(anchor&&anchor.parentNode)anchor.parentNode.insertBefore(el,anchor.nextSibling);
    else host.insertBefore(el,host.firstChild);
  }
  var txt=(host.textContent||'');
  var phase='idle';
  if(/conectando|checando|reintentando/i.test(txt))phase='connecting';
  else if(/subiendo ahora|automatizando|publicando/i.test(txt))phase='uploading';
  var list=PHRASES[phase];
  var idx=Math.floor(Date.now()/4200)%list.length;
  var next=list[idx];
  if(el.textContent!==next){
    el.classList.add('fade');
    setTimeout(function(){el.textContent=next;el.classList.remove('fade');},220);
  }
}
/* --- Monetización: selector de canal que actualiza resumen/metas/horas --- */
function monetSelector(){
  if(!document.body.classList.contains('monet'))return;
  var goals=$$('.goal-card[data-chan]');if(!goals.length)return;
  function sync(name){
    goals.forEach(function(g){
      var gn=((g.querySelector('.ghead b')||{}).textContent||'').trim();
      var on=gn===name;
      g.classList.toggle('m13-sel',on);
      if(!on)return;
      $$('table.monet tr').forEach(function(tr){
        tr.classList.toggle('m13-sel',tr.textContent.indexOf(name)>=0);});
      var row=$$('table.monet tr').filter(function(tr){
        return tr.textContent.indexOf(name)>=0;})[0];
      var hm=row?row.textContent.match(/([\d,.]+)\s*h/):null;
      var hours=hm?hm[1]:null;
      var tiles=$$('#m2-monet .m2-monet-tile');
      var t0='<b>'+name+'</b><span>canal elegido'+(hours?' · '+hours+' h de YouTube en 28 días':'')+'</span>';
      if(tiles[0]&&tiles[0].innerHTML!==t0)tiles[0].innerHTML=t0;
      var t1='<b>'+hours+' h</b><span>horas de YouTube de '+name+' en 28 días</span>';
      if(tiles[1]&&hours&&tiles[1].innerHTML!==t1)tiles[1].innerHTML=t1;
    });
  }
  if(!window.__m13MonetWired){window.__m13MonetWired=true;
    document.addEventListener('click',function(e){
      var btn=e.target.closest?e.target.closest('.monet-chan-nav .tab'):null;
      if(btn)setTimeout(function(){sync(btn.textContent.replace(/\s+/g,' ').trim());},40);
    });}
  var active=$('.monet-chan-nav .tab.on');
  sync(active?active.textContent.replace(/\s+/g,' ').trim()
             :((goals[0].querySelector('.ghead b')||{}).textContent||'').trim());
}
function init(){
  statsHeat();statsNotes();filterByChannel();livePhrase();monetSelector();
}
document.addEventListener('DOMContentLoaded',function(){setTimeout(init,80);});
document.addEventListener('click',function(e){
  if(e.target.closest&&e.target.closest('.tabs .tab'))setTimeout(filterByChannel,60);
});
/* Velocidad v3 (17 dic): el observador sin freno se disparaba a si mismo
   (escribir textContent/innerHTML genera mutaciones) y congelaba
   Estadisticas/Analisis/Monetizacion («la pagina no responde»).
   Ahora: debounce + solo la funcion de esta pagina + escrituras guardadas. */
var _m13Timer=null,_m13Busy=false;
new MutationObserver(function(){
  if(_m13Busy)return;
  clearTimeout(_m13Timer);
  _m13Timer=setTimeout(function(){
    _m13Busy=true;
    try{
      if(document.body.classList.contains('stats'))statsHeat();
      else if(document.body.classList.contains('analisis'))filterByChannel();
      else if(document.body.classList.contains('monet'))monetSelector();
      else if(document.body.classList.contains('envivo'))livePhrase();
    }finally{_m13Busy=false;}
  },200);
}).observe(document.body,{childList:true,subtree:true});
setInterval(livePhrase,4200);
})();

/* Fechas vivas: hoy automático (ES/EN), sin hardcodear */
(function(){
  function fmt(){
    var en=false;try{en=localStorage.getItem("siteLang")==="en";}catch(e){}
    return new Intl.DateTimeFormat(en?"en-US":"es-MX",
      {day:"numeric",month:"long",timeZone:"America/Mexico_City"}).format(new Date());
  }
  function apply(){
    var d=fmt();
    document.querySelectorAll("[data-live-date]").forEach(function(el){el.textContent=d;});
    document.querySelectorAll('[data-i18n="sec_uploaded"]').forEach(function(el){
      var base=el.textContent.replace(/\s+—.*$/,"");
      el.textContent=base+" — "+d;
    });
  }
  document.addEventListener("DOMContentLoaded",apply);
  setTimeout(apply,350);
  var prev=window.siteSetLang;
  window.siteSetLang=function(l){if(prev)prev(l);setTimeout(apply,60);};
})();
