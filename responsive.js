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
