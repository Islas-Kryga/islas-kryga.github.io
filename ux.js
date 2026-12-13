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
