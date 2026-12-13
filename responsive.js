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
 facebook:'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="#1877F2"/><path fill="#fff" d="M16.6 21.5v-7.2h2.4l.36-2.8H16.6V9.7c0-.81.23-1.36 1.4-1.36h1.5V5.85c-.26-.03-1.15-.11-2.18-.11-2.16 0-3.64 1.32-3.64 3.74v2.02H11.2v2.8h2.48v7.2a10 10 0 0 0 2.92 0z"/></svg>',
 instagram:'<svg viewBox="0 0 24 24" aria-hidden="true"><defs><linearGradient id="rp-ig" x1="0" y1="24" x2="24" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#feda75"/><stop offset=".35" stop-color="#fa7e1e"/><stop offset=".62" stop-color="#d62976"/><stop offset=".85" stop-color="#962fbf"/><stop offset="1" stop-color="#4f5bd5"/></linearGradient></defs><rect x="2.5" y="2.5" width="19" height="19" rx="5.5" fill="url(#rp-ig)"/><rect x="5.2" y="5.2" width="13.6" height="13.6" rx="4" fill="none" stroke="#fff" stroke-width="1.7"/><circle cx="12" cy="12" r="3.4" fill="none" stroke="#fff" stroke-width="1.7"/><circle cx="16.7" cy="7.3" r="1.15" fill="#fff"/></svg>',
 threads:'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="currentColor"/><path fill="none" stroke="var(--orb-surface-solid,#fff)" stroke-width="1.8" stroke-linecap="round" d="M15.9 8.2c-.7-1.2-2-1.9-3.6-1.9-2.7 0-4.6 2.3-4.6 5.7s1.9 5.7 4.6 5.7c2 0 3.5-1.1 4.2-2.9.5-1.3.2-2.9-.8-3.8-.9-.8-2.3-.8-3.2.1-.8.8-1 2.1-.5 3.2.4 1 1.5 1.5 2.6 1.2 1-.3 1.7-1.3 1.8-2.5"/></svg>',
 youtube:'<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="1.8" y="5" width="20.4" height="14" rx="4" fill="#FF0000"/><path fill="#fff" d="M10 9.3v5.4L14.8 12z"/></svg>'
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
    var belt=host.querySelector('.radar-belt');
    var wrap=document.createElement('div'); wrap.innerHTML=progressHtml(states,false,status,sub);
    var node=wrap.firstChild;
    if(belt)belt.insertAdjacentElement('afterend',node);
    else{var list=host.querySelector('.radar-steps'); if(list)list.insertAdjacentElement('beforebegin',node); else host.appendChild(node);}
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
  pill.textContent='Actualizado: '+(date?date.trim():(page==='envivo.html'?'en vivo, se revisa cada minuto':'última lectura guardada'));
  var chips=document.querySelector('.ux-chips');
  if(chips)chips.insertAdjacentElement('beforebegin',pill);else h1.insertAdjacentElement('afterend',pill);
  var map={IG:'Instagram',FB:'Facebook',Threads:'Threads',YT:'YouTube'};
  var anyZero=false;
  document.querySelectorAll('.ux-chip').forEach(function(chip){
    var m=chip.textContent.trim().match(/^(IG|FB|Threads|YT)\s+(\d+)\/(\d+)$/);
    if(!m)return;
    var n=+m[2],total=+m[3],name=map[m[1]];
    chip.textContent=n===0?name+': sin lectura nueva (0 de '+total+' canales)':name+': leídos '+n+' de '+total+' canales';
    chip.title='Cobertura de lectura: cuántos canales se pudieron leer en '+name+' en esta actualización.';
    if(n===0)anyZero=true;
  });
  if(anyZero&&!document.querySelector('.coverage-note')){
    var note=document.createElement('p');note.className='coverage-note';
    note.innerHTML='<b>Cómo leer la cobertura:</b> “0 de 8 canales” no significa cero vistas ni cero seguidores. Significa que esa red no se pudo leer de nuevo en esta actualización, así que la página conserva la última lectura guardada y lo dice sin inventar cifras.';
    (chips||pill).insertAdjacentElement('afterend',note);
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
    +'<div class="heat-hours"><h3>Hora × día de publicación — '+esc(name)+'</h3>'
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

function init(){
  initNav(); setTimeout(initCoverage,380); initTables(); decorateCalendar(document); decorateProgress(); initEvoGuides(); initHeatChannel(); initToTop();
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
