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
    if(items.length)kpiStrip(items);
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
function init(){header();summary();collapse();}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){setTimeout(init,220)});
else setTimeout(init,220);
})();
