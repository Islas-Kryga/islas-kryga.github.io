/* Misión de hoy + calendario + mapas de calor.
   Datos reales de window.MISION_DATA (published.json + endpoint en vivo).
   No inventa cifras: días sin registro se muestran como sin registro. */
(function () {
  'use strict';
  var D = window.MISION_DATA; if (!D) return;
  var GOAL = D.goalPerDay || 5;
  function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
  function todayKey(){ var n=new Date(); return n.getFullYear()+'-'+String(n.getMonth()+1).padStart(2,'0')+'-'+String(n.getDate()).padStart(2,'0'); }
  function landedToday(live){
    var counts={}; D.channels.forEach(function(c){counts[c]=0;});
    var landed=(live&&live.landed)||[];
    landed.forEach(function(x){ if(counts[x.channel]!=null) counts[x.channel]++; });
    return counts;
  }
  function queuePlan(counts, queue){
    var plan=[], day=new Date(); day.setHours(0,0,0,0);
    var remaining={}; D.channels.forEach(function(c){remaining[c]=queue[c]||0;});
    for(var i=0;i<14;i++){
      var slots={}, any=false;
      D.channels.forEach(function(c){
        var cap=i===0?Math.max(0,GOAL-(counts[c]||0)):GOAL;
        var take=Math.min(cap,remaining[c]); remaining[c]-=take;
        if(take>0){slots[c]=take;any=true;}
      });
      if(any) plan.push({date:new Date(day),slots:slots});
      if(D.channels.every(function(c){return remaining[c]<=0;})) break;
      day.setDate(day.getDate()+1);
    }
    return plan;
  }
  function fmtDay(d){return d.toLocaleDateString('es-MX',{weekday:'short',day:'numeric',month:'short'});}
  function renderMission(live){
    var host=document.getElementById('mision-host'); if(!host) return;
    var counts=landedToday(live), queue=(live&&live.queue)||{};
    var total=D.channels.reduce(function(a,c){return a+Math.min(counts[c],GOAL);},0);
    var rows=D.channels.map(function(c){
      var n=counts[c]||0, dots='';
      for(var i=0;i<GOAL;i++) dots+='<span class="m-dot'+(i<n?' on':'')+'"></span>';
      return '<div class="m-chan"><span>'+esc(c)+'</span><span class="m-dots">'+dots+'</span><span class="m-count">'+n+'/'+GOAL+'</span></div>';
    }).join('');
    var plan=queuePlan(counts,queue);
    var planHtml=plan.length?plan.map(function(p){
      var parts=Object.keys(p.slots).map(function(c){return esc(c)+' +'+p.slots[c];}).join(' · ');
      return '<div><b>'+esc(fmtDay(p.date))+'</b>: '+parts+'</div>';
    }).join(''):'<div>Cola vacía: nada que repartir.</div>';
    host.innerHTML='<h2>Misión de hoy</h2><p class="m-sub">Meta: '+GOAL+' videos diarios por canal · '+total+'/'+(GOAL*D.channels.length)+' hoy</p>'
      +'<div class="m-grid"><div>'+rows+'<div class="m-bar"><i style="width:'+Math.round(total/(GOAL*D.channels.length)*100)+'%"></i></div>'
      +'<div class="m-plan"><b>Reparto de la cola</b> (máx. '+GOAL+'/día por canal; el excedente pasa a días siguientes):'+planHtml+'</div></div>'
      +'<div id="cal-host"></div></div>'
      +'<p class="m-note">'+esc(D.sourceNote)+' La cola del endpoint trae conteos, no nombres de video.</p>';
    renderCalendar();
  }
  function renderCalendar(){
    var host=document.getElementById('cal-host'); if(!host) return;
    var now=new Date(), y=now.getFullYear(), m=now.getMonth();
    var first=new Date(y,m,1), start=(first.getDay()+6)%7, days=new Date(y,m+1,0).getDate();
    var monthName=first.toLocaleDateString('es-MX',{month:'long',year:'numeric'});
    var html='<div class="cal-head">'+esc(monthName)+'<span>videos registrados por día</span></div><div class="cal-grid">';
    ['L','M','X','J','V','S','D'].forEach(function(d){html+='<div class="cal-dow">'+d+'</div>';});
    for(var i=0;i<start;i++) html+='<span></span>';
    for(var d=1;d<=days;d++){
      var key=y+'-'+String(m+1).padStart(2,'0')+'-'+String(d).padStart(2,'0');
      var rec=D.byDay[key], total=0;
      if(rec) Object.keys(rec).forEach(function(c){total+=rec[c].length;});
      var future=new Date(y,m,d)>new Date(now.getFullYear(),now.getMonth(),now.getDate());
      html+='<button type="button" class="cal-day'+(total?' has':'')+(key===todayKey()?' today':'')+'" data-day="'+key+'"'+(future?' disabled':'')+'>'+d+(total?'<small>'+total+'</small>':'')+'</button>';
    }
    html+='</div><div class="cal-detail" id="cal-detail"></div>';
    host.innerHTML=html;
    host.querySelectorAll('.cal-day').forEach(function(btn){
      btn.addEventListener('click',function(){
        host.querySelectorAll('.cal-day').forEach(function(b){b.classList.remove('sel');});
        btn.classList.add('sel'); showDay(btn.getAttribute('data-day'));
      });
    });
    showDay(todayKey());
    var t=host.querySelector('[data-day="'+todayKey()+'"]'); if(t)t.classList.add('sel');
  }
  var NETS=[['instagram','Instagram'],['facebook','Facebook'],['threads','Threads'],['youtube','YouTube']];
  var LOGOS={
    instagram:'<svg viewBox="0 0 24 24" aria-hidden="true"><defs><linearGradient id="ig-grad" x1="0" y1="24" x2="24" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#feda75"/><stop offset=".35" stop-color="#fa7e1e"/><stop offset=".62" stop-color="#d62976"/><stop offset=".85" stop-color="#962fbf"/><stop offset="1" stop-color="#4f5bd5"/></linearGradient></defs><rect x="2.5" y="2.5" width="19" height="19" rx="5.5" fill="url(#ig-grad)"/><rect x="5.2" y="5.2" width="13.6" height="13.6" rx="4" fill="none" stroke="#fff" stroke-width="1.7"/><circle cx="12" cy="12" r="3.4" fill="none" stroke="#fff" stroke-width="1.7"/><circle cx="16.7" cy="7.3" r="1.15" fill="#fff"/></svg>',
    facebook:'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="#1877F2"/><path fill="#fff" d="M16.6 21.5v-7.2h2.4l.36-2.8H16.6V9.7c0-.81.23-1.36 1.4-1.36h1.5V5.85c-.26-.03-1.15-.11-2.18-.11-2.16 0-3.64 1.32-3.64 3.74v2.02H11.2v2.8h2.48v7.2a10 10 0 0 0 2.92 0z"/></svg>',
    threads:'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="currentColor"/><path fill="none" stroke="var(--orb-surface-solid,#fff)" stroke-width="1.8" stroke-linecap="round" d="M15.9 8.2c-.7-1.2-2-1.9-3.6-1.9-2.7 0-4.6 2.3-4.6 5.7s1.9 5.7 4.6 5.7c2 0 3.5-1.1 4.2-2.9.5-1.3.2-2.9-.8-3.8-.9-.8-2.3-.8-3.2.1-.8.8-1 2.1-.5 3.2.4 1 1.5 1.5 2.6 1.2 1-.3 1.7-1.3 1.8-2.5"/></svg>',
    youtube:'<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="1.8" y="5" width="20.4" height="14" rx="4" fill="#FF0000"/><path fill="#fff" d="M10 9.3v5.4L14.8 12z"/></svg>'
  };
  function prettyName(v){
    var n=v.replace(/\.mp4$/,'').replace(/-3d$/,'');
    n=n.replace(/^(garra|medicina|psicologia|biblia|estadistica|sirio-code|stickman|gta6mx|instinto|rugido|cuerpo)-?/,'');
    n=n.replace(/-ep(\d+)-/,' ep$1 · ').replace(/-/g,' ');
    return n.charAt(0).toUpperCase()+n.slice(1);
  }
  function netButtons(v){
    return NETS.map(function(n){
      var url=v.links&&v.links[n[0]];
      if(url) return '<a class="net-btn net-'+n[0]+'" href="'+esc(url)+'" target="_blank" rel="noopener" title="Ver en '+n[1]+'" aria-label="Ver en '+n[1]+'">'+LOGOS[n[0]]+'<span>'+n[1]+'</span></a>';
      return '<span class="net-btn off" title="Sin link de '+n[1]+' en el registro" aria-label="Sin link de '+n[1]+' en el registro">'+LOGOS[n[0]]+'<span>'+n[1]+'</span></span>';
    }).join('');
  }
  function showDay(key){
    var el=document.getElementById('cal-detail'); if(!el) return;
    var rec=D.byDay[key];
    var label=new Date(key+'T12:00:00').toLocaleDateString('es-MX',{weekday:'long',day:'numeric',month:'long'});
    if(!rec){ el.innerHTML='<h3>'+esc(label)+'</h3><p class="cal-empty">Sin registro de publicaciones ese día en la fuente disponible.</p>'; return; }
    var total=0; D.channels.forEach(function(c){total+=(rec[c]||[]).length;});
    var html='<h3>'+esc(label)+' <span class="cal-total">'+total+' videos registrados</span></h3>';
    D.channels.forEach(function(c){
      var vids=rec[c]; if(!vids||!vids.length) return;
      html+='<div class="cal-chan"><b>'+esc(c)+' · '+vids.length+'/'+GOAL+'</b><div class="cal-cards">'
        +vids.map(function(v){
          var thumb=v.thumb
            ? '<img class="cal-thumb" src="'+esc(v.thumb)+'" alt="" loading="eager" referrerpolicy="no-referrer">'
            : '<span class="cal-thumb cal-nothumb">sin<br>miniatura</span>';
          return '<article class="cal-card">'+thumb+'<div class="cal-meta"><span class="cal-time">'+esc(v.time)+'</span>'
            +'<span class="cal-name" title="'+esc(v.video)+'">'+esc(prettyName(v.video))+'</span>'
            +'<span class="cal-nets">'+netButtons(v)+'</span></div></article>';
        }).join('')
        +'</div></div>';
    });
    el.innerHTML=html;
  }
  function heatColor(v,max){
    if(v==null) return 'transparent';
    var t=max?Math.sqrt(v/max):0;
    return 'color-mix(in srgb, var(--orb-gold) '+Math.round(8+t*62)+'%, transparent)';
  }
  function renderHeat(){
    if(!document.body.classList.contains('stats')&&!document.body.classList.contains('analisis')) return;
    var wraps=document.querySelectorAll('.wrap'); var wrap=wraps[wraps.length-1]; if(!wrap) return;
    var nets=['Instagram','Facebook','YouTube','Threads'];
    var max=0; D.channels.forEach(function(c){nets.forEach(function(n){var v=(D.channelNetHeat[c]||{})[n]; if(v>max)max=v;});});
    var t1='<table><tr><th>Canal</th>'+nets.map(function(n){return '<th>'+n.slice(0,2).toUpperCase()+'</th>';}).join('')+'</tr>'
      +D.channels.map(function(c){return '<tr><th>'+esc(c)+'</th>'+nets.map(function(n){
        var v=(D.channelNetHeat[c]||{})[n];
        return '<td style="background:'+heatColor(v,max)+'" title="'+esc(c)+' · '+n+': '+(v==null?'sin dato':v.toLocaleString('es-MX'))+'">'+(v==null?'—':(v>=1000?Math.round(v/100)/10+'K':v))+'</td>';
      }).join('')+'</tr>';}).join('')+'</table>';
    var hmax=0; D.hoursHeat.forEach(function(r){r.forEach(function(v){if(v>hmax)hmax=v;});});
    var days=['Lun','Mar','Mié','Jue','Vie','Sáb','Dom'];
    var t2='<table>'+D.hoursHeat.map(function(row,d){
      return '<tr class="hrow"><th>'+days[d]+'</th>'+row.map(function(v,h){
        return '<td class="hcell" style="background:'+heatColor(v,hmax)+'" title="'+days[d]+' '+h+':00 · '+v+' videos"></td>';
      }).join('')+'</tr>';
    }).join('')+'<tr><th></th><th colspan="6">0h</th><th colspan="6">6h</th><th colspan="6">12h</th><th colspan="6">18h</th></tr></table>';
    var sec=document.createElement('section'); sec.className='heat';
    sec.innerHTML='<h2>Mapas de calor</h2><p class="m-sub">Vistas por canal y red (última lectura) · hora y día de publicación registrados</p>'
      +'<div class="heat-grid"><div><h3>Canal × red</h3>'+t1+'</div><div><h3>Hora × día</h3>'+t2+'</div></div>';
    var glos=wrap.querySelector('.sec-glosario');
    var footer=wrap.querySelector('footer');
    if(glos) glos.parentNode.insertBefore(sec,glos);
    else if(footer) wrap.insertBefore(sec,footer); else wrap.appendChild(sec);
  }
  function init(){
    renderHeat();
    if(document.body.classList.contains('envivo')){
      var panel=document.getElementById('panel-live'); var wrap=panel?panel.parentElement:document.querySelectorAll('.wrap')[1];
      var sec=document.createElement('section'); sec.className='mision'; sec.id='mision-host';
      var footer=wrap.querySelector('footer');
      if(footer) wrap.insertBefore(sec,footer); else wrap.appendChild(sec);
      var snap=D.liveSnapshot||{};
      renderMission({landed:snap.landed||[],queue:snap.queue||{}});
      fetch('https://drive.sirioglobal.com/live?lite=1',{cache:'no-store'})
        .then(function(r){return r.ok?r.json():null;})
        .then(function(live){ if(live) renderMission({landed:live.landed||[],queue:Object.fromEntries(Object.entries(live.queue||{}).map(function(e){return[e[0],(e[1]||{}).count||0];}))}); })
        .catch(function(){});
    }
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
